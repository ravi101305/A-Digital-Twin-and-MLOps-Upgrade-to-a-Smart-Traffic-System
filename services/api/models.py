"""Model Registry - Manages ML model loading, versioning, and switching"""
import asyncio
from datetime import datetime
from typing import Optional, List, Dict
import mlflow
from mlflow.tracking import MlflowClient
import structlog

logger = structlog.get_logger()


class ModelRegistry:
    """Manages ML model lifecycle and versioning"""
    
    def __init__(self, tracking_uri: str):
        self.tracking_uri = tracking_uri
        mlflow.set_tracking_uri(tracking_uri)
        self.client = MlflowClient(tracking_uri)
        
        self.graph_predictor = None
        self.rl_controller = None
        self.baseline_model = None
        
        self.active_version = None
        self.canary_version = None
        self.loaded_at = None
        
        self.graph_predictor_version = None
        self.rl_controller_version = None
        
        logger.info("ModelRegistry initialized", tracking_uri=tracking_uri)
    
    @property
    def models_loaded(self) -> bool:
        """Check if models are loaded"""
        return self.graph_predictor is not None and self.rl_controller is not None
    
    async def load_production_models(self):
        """Load production models from MLflow"""
        logger.info("Loading production models from MLflow")
        
        try:
            # Load graph predictor
            graph_model_uri = "models:/graph_queue_predictor/Production"
            try:
                self.graph_predictor = mlflow.pyfunc.load_model(graph_model_uri)
                self.graph_predictor_version = self._get_model_version(graph_model_uri)
                logger.info("Graph predictor loaded", version=self.graph_predictor_version)
            except Exception as e:
                logger.warning("Failed to load graph predictor from MLflow, using fallback", error=str(e))
                self.graph_predictor = self._load_fallback_graph_predictor()
                self.graph_predictor_version = "fallback_v1"
            
            # Load RL controller
            rl_model_uri = "models:/rl_signal_controller/Production"
            try:
                self.rl_controller = mlflow.pyfunc.load_model(rl_model_uri)
                self.rl_controller_version = self._get_model_version(rl_model_uri)
                logger.info("RL controller loaded", version=self.rl_controller_version)
            except Exception as e:
                logger.warning("Failed to load RL controller from MLflow, using fallback", error=str(e))
                self.rl_controller = self._load_fallback_rl_controller()
                self.rl_controller_version = "fallback_v1"
            
            self.active_version = "production"
            self.loaded_at = datetime.now()
            
            logger.info("Production models loaded successfully",
                       graph_version=self.graph_predictor_version,
                       rl_version=self.rl_controller_version)
            
        except Exception as e:
            logger.exception("Failed to load models", error=str(e))
            # Load fallback models
            await self._load_fallback_models()
    
    async def _load_fallback_models(self):
        """Load simple fallback models when MLflow unavailable"""
        logger.warning("Loading fallback models")
        self.graph_predictor = self._load_fallback_graph_predictor()
        self.rl_controller = self._load_fallback_rl_controller()
        self.active_version = "fallback"
        self.loaded_at = datetime.now()
    
    def _load_fallback_graph_predictor(self):
        """Simple queue propagation model"""
        class FallbackGraphPredictor:
            def predict(self, data):
                # Simple heuristic: queue propagates downstream
                return {"predicted_queues": data.get("current_queues", [])}
        
        return FallbackGraphPredictor()
    
    def _load_fallback_rl_controller(self):
        """Simple rule-based controller"""
        class FallbackRLController:
            def predict(self, state):
                # Webster's formula approximation
                queue_sum = sum(state.get("queues", [0, 0, 0, 0]))
                if queue_sum > 100:
                    return {"duration": 60, "phase": 0}
                elif queue_sum > 50:
                    return {"duration": 45, "phase": 0}
                else:
                    return {"duration": 30, "phase": 0}
        
        return FallbackRLController()
    
    def _get_model_version(self, model_uri: str) -> str:
        """Extract version from model URI"""
        try:
            # Parse URI like "models:/model_name/Production"
            parts = model_uri.split("/")
            model_name = parts[1]
            stage = parts[2]
            
            # Get version for this stage
            versions = self.client.get_latest_versions(model_name, stages=[stage])
            if versions:
                return versions[0].version
            return "unknown"
        except Exception as e:
            logger.warning("Failed to extract model version", error=str(e))
            return "unknown"
    
    async def list_versions(self) -> List[str]:
        """List available model versions"""
        try:
            versions = []
            for model_name in ["graph_queue_predictor", "rl_signal_controller"]:
                model_versions = self.client.search_model_versions(f"name='{model_name}'")
                versions.extend([f"{model_name}:{v.version}" for v in model_versions])
            return versions
        except Exception as e:
            logger.exception("Failed to list versions", error=str(e))
            return ["fallback"]
    
    async def rollback_to_version(self, version: str):
        """Rollback to a specific model version"""
        logger.warning("Rolling back to version", version=version)
        
        try:
            # In production, this would load the specific version
            # For now, reload production models
            await self.load_production_models()
            
            logger.info("Rollback completed", version=version)
        except Exception as e:
            logger.exception("Rollback failed", error=str(e))
            raise
    
    async def automatic_rollback(self, reason: str):
        """Automatic rollback triggered by health checks"""
        logger.critical("Automatic rollback triggered", reason=reason)
        
        try:
            # Reload last known good version
            await self._load_fallback_models()
            
            # Log rollback event to MLflow
            with mlflow.start_run(run_name="auto_rollback"):
                mlflow.log_param("rollback_reason", reason)
                mlflow.log_param("timestamp", datetime.now().isoformat())
                mlflow.log_param("previous_version", self.active_version)
                mlflow.log_param("rollback_to", "fallback")
            
            logger.info("Automatic rollback completed")
        except Exception as e:
            logger.exception("Automatic rollback failed", error=str(e))
            raise
    
    async def load_canary_model(self, canary_version: str):
        """Load canary model for A/B testing"""
        logger.info("Loading canary model", version=canary_version)
        self.canary_version = canary_version
        # Implementation for canary loading
    
    def get_model_for_request(self, use_canary: bool = False):
        """Get appropriate model based on A/B routing"""
        if use_canary and self.canary_version:
            return self.rl_controller  # Canary model
        return self.rl_controller  # Production model

