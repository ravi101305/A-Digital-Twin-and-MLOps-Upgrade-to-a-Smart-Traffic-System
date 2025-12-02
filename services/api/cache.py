"""Cache Manager - Redis caching for features and predictions"""
import redis.asyncio as aioredis
from typing import Optional
import json
import structlog
from datetime import datetime, timedelta

logger = structlog.get_logger()


class CacheManager:
    """Manages Redis cache operations"""
    
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self.client: Optional[aioredis.Redis] = None
        logger.info("CacheManager initialized")
    
    async def connect(self):
        """Connect to Redis"""
        try:
            self.client = await aioredis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            logger.info("Redis connection established")
        except Exception as e:
            logger.exception("Failed to connect to Redis", error=str(e))
            raise
    
    async def disconnect(self):
        """Close Redis connection"""
        if self.client:
            await self.client.close()
            logger.info("Redis connection closed")
    
    async def health_check(self) -> bool:
        """Check Redis connectivity"""
        if not self.client:
            return False
        
        try:
            await self.client.ping()
            return True
        except Exception as e:
            logger.error("Redis health check failed", error=str(e))
            return False
    
    async def get_prediction(self, intersection_id: str, timestamp: datetime) -> Optional[dict]:
        """Get cached prediction"""
        try:
            # Cache key includes intersection and time bucket (minute precision)
            time_bucket = timestamp.replace(second=0, microsecond=0)
            key = f"prediction:{intersection_id}:{time_bucket.isoformat()}"
            
            cached = await self.client.get(key)
            if cached:
                logger.debug("Cache hit", key=key)
                return json.loads(cached)
            
            return None
        except Exception as e:
            logger.warning("Cache get failed", error=str(e))
            return None
    
    async def set_prediction(self, intersection_id: str, timing, ttl_seconds: int = 60):
        """Cache prediction"""
        try:
            time_bucket = datetime.now().replace(second=0, microsecond=0)
            key = f"prediction:{intersection_id}:{time_bucket.isoformat()}"
            
            value = {
                'intersection_id': timing.intersection_id,
                'phase': timing.phase,
                'duration': timing.duration,
                'cycle_length': timing.cycle_length,
                'pedestrian_time': timing.pedestrian_time,
                'confidence': timing.confidence,
                'reasoning': timing.reasoning
            }
            
            await self.client.setex(key, ttl_seconds, json.dumps(value))
            logger.debug("Prediction cached", key=key)
            
        except Exception as e:
            logger.warning("Cache set failed", error=str(e))
    
    async def get_features(self, intersection_id: str) -> Optional[dict]:
        """Get cached feature vector"""
        try:
            key = f"features:{intersection_id}"
            cached = await self.client.get(key)
            if cached:
                return json.loads(cached)
            return None
        except Exception as e:
            logger.warning("Feature cache get failed", error=str(e))
            return None
    
    async def set_features(self, intersection_id: str, features: dict, ttl_seconds: int = 30):
        """Cache feature vector"""
        try:
            key = f"features:{intersection_id}"
            await self.client.setex(key, ttl_seconds, json.dumps(features))
        except Exception as e:
            logger.warning("Feature cache set failed", error=str(e))
    
    async def increment_counter(self, key: str, ttl_seconds: int = 3600) -> int:
        """Increment a counter (for rate limiting, metrics, etc.)"""
        try:
            count = await self.client.incr(key)
            if count == 1:
                await self.client.expire(key, ttl_seconds)
            return count
        except Exception as e:
            logger.warning("Counter increment failed", error=str(e))
            return 0
    
    async def clear_cache(self, pattern: str = "*"):
        """Clear cache matching pattern"""
        try:
            keys = await self.client.keys(pattern)
            if keys:
                await self.client.delete(*keys)
                logger.info("Cache cleared", pattern=pattern, count=len(keys))
        except Exception as e:
            logger.exception("Cache clear failed", error=str(e))

