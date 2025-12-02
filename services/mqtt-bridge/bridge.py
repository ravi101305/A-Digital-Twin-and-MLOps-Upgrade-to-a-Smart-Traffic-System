"""
MQTT to Kafka Bridge
Receives sensor data from edge devices via MQTT and publishes to Kafka
"""
import os
import json
import signal
import sys
from datetime import datetime
from typing import Dict, Optional
import structlog

import paho.mqtt.client as mqtt
from kafka import KafkaProducer
from kafka.errors import KafkaError


# Configure logging
structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    logger_factory=structlog.stdlib.LoggerFactory(),
)

logger = structlog.get_logger()


class MQTTKafkaBridge:
    """
    Bridge between MQTT (edge sensors) and Kafka (backend processing)
    """
    
    def __init__(
        self,
        mqtt_broker: str,
        mqtt_port: int = 1883,
        mqtt_username: Optional[str] = None,
        mqtt_password: Optional[str] = None,
        kafka_bootstrap_servers: str = 'localhost:9092',
        kafka_topic: str = 'sensor-events'
    ):
        self.mqtt_broker = mqtt_broker
        self.mqtt_port = mqtt_port
        self.mqtt_username = mqtt_username
        self.mqtt_password = mqtt_password
        self.kafka_bootstrap_servers = kafka_bootstrap_servers
        self.kafka_topic = kafka_topic
        
        # MQTT client
        self.mqtt_client = mqtt.Client(client_id="traffic-mqtt-bridge")
        self.mqtt_client.on_connect = self.on_mqtt_connect
        self.mqtt_client.on_message = self.on_mqtt_message
        self.mqtt_client.on_disconnect = self.on_mqtt_disconnect
        
        if mqtt_username and mqtt_password:
            self.mqtt_client.username_pw_set(mqtt_username, mqtt_password)
        
        # Kafka producer
        self.kafka_producer = None
        
        # Stats
        self.messages_received = 0
        self.messages_published = 0
        self.errors = 0
        
        logger.info("MQTTKafkaBridge initialized",
                   mqtt_broker=mqtt_broker,
                   kafka_servers=kafka_bootstrap_servers)
    
    def start(self):
        """Start the bridge"""
        logger.info("Starting MQTT-Kafka bridge")
        
        # Connect to Kafka
        try:
            self.kafka_producer = KafkaProducer(
                bootstrap_servers=self.kafka_bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',
                retries=3,
                max_in_flight_requests_per_connection=1
            )
            logger.info("Connected to Kafka", servers=self.kafka_bootstrap_servers)
        except Exception as e:
            logger.exception("Failed to connect to Kafka", error=str(e))
            raise
        
        # Connect to MQTT
        try:
            self.mqtt_client.connect(self.mqtt_broker, self.mqtt_port, keepalive=60)
            logger.info("Connected to MQTT broker", broker=self.mqtt_broker)
        except Exception as e:
            logger.exception("Failed to connect to MQTT", error=str(e))
            raise
        
        # Start MQTT loop
        self.mqtt_client.loop_forever()
    
    def stop(self):
        """Stop the bridge"""
        logger.info("Stopping MQTT-Kafka bridge",
                   messages_received=self.messages_received,
                   messages_published=self.messages_published,
                   errors=self.errors)
        
        if self.mqtt_client:
            self.mqtt_client.disconnect()
            self.mqtt_client.loop_stop()
        
        if self.kafka_producer:
            self.kafka_producer.flush()
            self.kafka_producer.close()
    
    def on_mqtt_connect(self, client, userdata, flags, rc):
        """Callback when MQTT connection established"""
        if rc == 0:
            logger.info("MQTT connected successfully")
            
            # Subscribe to traffic sensor topics
            topics = [
                ("traffic/sensors/+/data", 0),
                ("traffic/emergency/+/alert", 1),  # QoS 1 for emergency
                ("traffic/control/+/status", 0)
            ]
            
            for topic, qos in topics:
                client.subscribe(topic, qos=qos)
                logger.info("Subscribed to topic", topic=topic, qos=qos)
        else:
            logger.error("MQTT connection failed", return_code=rc)
    
    def on_mqtt_disconnect(self, client, userdata, rc):
        """Callback when MQTT disconnected"""
        if rc != 0:
            logger.warning("Unexpected MQTT disconnection", return_code=rc)
    
    def on_mqtt_message(self, client, userdata, msg):
        """Callback when MQTT message received"""
        self.messages_received += 1
        
        try:
            # Parse topic
            topic_parts = msg.topic.split('/')
            
            # Decode payload
            try:
                payload = json.loads(msg.payload.decode('utf-8'))
            except json.JSONDecodeError:
                logger.error("Invalid JSON payload", topic=msg.topic)
                self.errors += 1
                return
            
            # Enrich message
            enriched_message = {
                'mqtt_topic': msg.topic,
                'timestamp': datetime.now().isoformat(),
                'payload': payload,
                'qos': msg.qos
            }
            
            # Determine message type and routing
            if 'sensors' in msg.topic:
                enriched_message['message_type'] = 'sensor_data'
                enriched_message['sensor_id'] = topic_parts[2] if len(topic_parts) > 2 else 'unknown'
                kafka_key = enriched_message['sensor_id']
            
            elif 'emergency' in msg.topic:
                enriched_message['message_type'] = 'emergency_alert'
                enriched_message['intersection_id'] = topic_parts[2] if len(topic_parts) > 2 else 'unknown'
                kafka_key = f"emergency_{enriched_message['intersection_id']}"
                logger.warning("Emergency alert received",
                             intersection=enriched_message['intersection_id'],
                             payload=payload)
            
            elif 'control' in msg.topic:
                enriched_message['message_type'] = 'control_status'
                enriched_message['controller_id'] = topic_parts[2] if len(topic_parts) > 2 else 'unknown'
                kafka_key = enriched_message['controller_id']
            
            else:
                enriched_message['message_type'] = 'unknown'
                kafka_key = None
            
            # Publish to Kafka
            self.publish_to_kafka(enriched_message, key=kafka_key)
            
            # Log periodically
            if self.messages_received % 100 == 0:
                logger.info("Bridge statistics",
                           received=self.messages_received,
                           published=self.messages_published,
                           errors=self.errors)
        
        except Exception as e:
            logger.exception("Error processing MQTT message", error=str(e), topic=msg.topic)
            self.errors += 1
    
    def publish_to_kafka(self, message: Dict, key: Optional[str] = None):
        """Publish message to Kafka"""
        try:
            future = self.kafka_producer.send(
                self.kafka_topic,
                key=key,
                value=message
            )
            
            # Add callback
            future.add_callback(self.on_kafka_success)
            future.add_errback(self.on_kafka_error)
            
        except Exception as e:
            logger.exception("Failed to publish to Kafka", error=str(e))
            self.errors += 1
    
    def on_kafka_success(self, metadata):
        """Callback on successful Kafka publish"""
        self.messages_published += 1
        logger.debug("Message published to Kafka",
                    topic=metadata.topic,
                    partition=metadata.partition,
                    offset=metadata.offset)
    
    def on_kafka_error(self, exc):
        """Callback on Kafka publish error"""
        logger.error("Kafka publish error", error=str(exc))
        self.errors += 1


def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info("Shutdown signal received", signal=signum)
    if 'bridge' in globals():
        bridge.stop()
    sys.exit(0)


if __name__ == "__main__":
    # Configuration from environment
    MQTT_BROKER = os.getenv('MQTT_BROKER_HOST', 'localhost')
    MQTT_PORT = int(os.getenv('MQTT_BROKER_PORT', '1883'))
    MQTT_USERNAME = os.getenv('MQTT_USERNAME')
    MQTT_PASSWORD = os.getenv('MQTT_PASSWORD')
    
    KAFKA_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    KAFKA_TOPIC = os.getenv('KAFKA_TOPIC_SENSOR_EVENTS', 'sensor-events')
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create and start bridge
    bridge = MQTTKafkaBridge(
        mqtt_broker=MQTT_BROKER,
        mqtt_port=MQTT_PORT,
        mqtt_username=MQTT_USERNAME,
        mqtt_password=MQTT_PASSWORD,
        kafka_bootstrap_servers=KAFKA_SERVERS,
        kafka_topic=KAFKA_TOPIC
    )
    
    try:
        bridge.start()
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
        bridge.stop()
    except Exception as e:
        logger.exception("Bridge failed", error=str(e))
        bridge.stop()
        sys.exit(1)

