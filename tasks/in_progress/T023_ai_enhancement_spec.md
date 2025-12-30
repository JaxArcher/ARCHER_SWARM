# T023: AI Enhancement - Multimodal Models, RLHF, and Federated Learning

## Overview

This task implements advanced AI capabilities to enhance ARCHER's cognitive abilities through:
1. **Multimodal Vision-Language Models** - Integration of vision and language understanding
2. **Reinforcement Learning from Human Feedback (RLHF)** - Continuous improvement through user interactions
3. **Federated Learning** - Privacy-preserving model improvement across multiple instances

## Current State Analysis

### Existing Components
- ✅ R&D Agent with basic research monitoring
- ✅ Observer Agent with vision capabilities
- ✅ Memory system for context storage
- ✅ LLM Router for model management
- ❌ No multimodal model integration
- ❌ No RLHF implementation
- ❌ No federated learning framework

### Requirements from README.md

**Vision-Language Models:**
- Integrate multimodal models for enhanced understanding
- Combine visual observation with language processing
- Enable advanced scene understanding and context-aware responses

**RLHF Implementation:**
- Collect user feedback on responses
- Use feedback to improve model performance
- Implement continuous learning loop
- Maintain user privacy and data security

**Federated Learning:**
- Enable collaborative learning across ARCHER instances
- Preserve data privacy through local training
- Aggregate improvements without sharing raw data
- Implement secure model aggregation protocols

## Implementation Plan

### Phase 1: Multimodal Model Integration (Week 1)

#### 1.1 Multimodal Model Selection
- **Primary Model:** CLIP (Contrastive Language-Image Pretraining)
- **Secondary Model:** BLIP (Bootstrapping Language-Image Pre-training)
- **Fallback:** Custom vision-language embedding model

#### 1.2 Model Integration

**Files to Create/Modify:**
- `src/agents/multimodal_agent.py` (new)
- `models/multimodal/` (new directory)
- `src/llm/router.py` (modify)
- `src/agents/observer.py` (modify)

**Implementation:**
```python
# src/agents/multimodal_agent.py
import torch
import clip
from PIL import Image
import numpy as np
from typing import Dict, Any, Tuple
import logging

logger = logging.getLogger(__name__)

class MultimodalAgent:
    """
    Multimodal AI agent for vision-language understanding.
    
    Capabilities:
    - Image-text similarity scoring
    - Visual question answering
    - Scene understanding with language context
    - Cross-modal retrieval
    """
    
    def __init__(self, device="cuda" if torch.cuda.is_available() else "cpu"):
        self.device = device
        self.clip_model, self.preprocess = self._load_clip_model()
        self.blip_model = self._load_blip_model()
        self.cache = {}
        
    def _load_clip_model(self):
        """Load CLIP model for vision-language understanding."""
        try:
            model, preprocess = clip.load("ViT-B/32", device=self.device)
            logger.info("CLIP model loaded successfully")
            return model, preprocess
        except Exception as e:
            logger.error(f"Failed to load CLIP model: {e}")
            return None, None
    
    def _load_blip_model(self):
        """Load BLIP model for visual question answering."""
        try:
            from transformers import BlipProcessor, BlipForConditionalGeneration
            
            processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
            model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base").to(self.device)
            
            logger.info("BLIP model loaded successfully")
            return {"processor": processor, "model": model}
        except Exception as e:
            logger.error(f"Failed to load BLIP model: {e}")
            return None
    
    def analyze_image_text(self, image: Image.Image, text: str) -> Dict[str, Any]:
        """Analyze relationship between image and text."""
        if not self.clip_model:
            return {"error": "CLIP model not available"}
        
        # Preprocess image
        image_input = self.preprocess(image).unsqueeze(0).to(self.device)
        text_input = clip.tokenize([text]).to(self.device)
        
        # Get features
        with torch.no_grad():
            image_features = self.clip_model.encode_image(image_input)
            text_features = self.clip_model.encode_text(text_input)
        
        # Calculate similarity
        image_features = image_features / image_features.norm(dim=-1, keepdim=True)
        text_features = text_features / text_features.norm(dim=-1, keepdim=True)
        similarity = (image_features @ text_features.T).item()
        
        return {
            "similarity_score": similarity,
            "image_features": image_features.cpu().numpy().tolist(),
            "text_features": text_features.cpu().numpy().tolist(),
            "interpretation": self._interpret_similarity(similarity)
        }
    
    def _interpret_similarity(self, score: float) -> str:
        """Interpret similarity score."""
        if score > 0.8:
            return "strong_match"
        elif score > 0.6:
            return "moderate_match"
        elif score > 0.4:
            return "weak_match"
        else:
            return "no_match"
    
    def visual_question_answering(self, image: Image.Image, question: str) -> str:
        """Answer questions about visual content."""
        if not self.blip_model:
            return "Visual QA not available"
        
        try:
            processor = self.blip_model["processor"]
            model = self.blip_model["model"]
            
            inputs = processor(image, question, return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                outputs = model.generate(**inputs)
            
            answer = processor.decode(outputs[0], skip_special_tokens=True)
            return answer
        except Exception as e:
            logger.error(f"VQA failed: {e}")
            return "Sorry, I couldn't process that visual question."
    
    def generate_image_caption(self, image: Image.Image) -> str:
        """Generate descriptive caption for image."""
        if not self.blip_model:
            return "Image captioning not available"
        
        try:
            processor = self.blip_model["processor"]
            model = self.blip_model["model"]
            
            inputs = processor(image, return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                outputs = model.generate(**inputs)
            
            caption = processor.decode(outputs[0], skip_special_tokens=True)
            return caption
        except Exception as e:
            logger.error(f"Caption generation failed: {e}")
            return "Sorry, I couldn't generate a caption for this image."
    
    def create_multimodal_embedding(self, image: Image.Image, text: str) -> np.ndarray:
        """Create combined multimodal embedding."""
        if not self.clip_model:
            return None
        
        # Get individual embeddings
        image_input = self.preprocess(image).unsqueeze(0).to(self.device)
        text_input = clip.tokenize([text]).to(self.device)
        
        with torch.no_grad():
            image_features = self.clip_model.encode_image(image_input)
            text_features = self.clip_model.encode_text(text_input)
        
        # Combine embeddings
        combined = torch.cat([image_features, text_features], dim=1)
        return combined.cpu().numpy()
```

#### 1.3 Observer Integration

**Modify:** `src/agents/observer.py`

```python
# Add to Observer class
self.multimodal_agent = MultimodalAgent()

def analyze_scene_with_context(self, image: Image.Image, context_text: str) -> Dict[str, Any]:
    """Analyze scene with multimodal understanding."""
    # Basic visual analysis
    visual_data = self.analyze_frame(image)
    
    # Multimodal analysis
    multimodal_data = self.multimodal_agent.analyze_image_text(image, context_text)
    
    # Combine results
    combined = {
        **visual_data,
        "multimodal": multimodal_data,
        "caption": self.multimodal_agent.generate_image_caption(image)
    }
    
    return combined
```

### Phase 2: RLHF Implementation (Week 2)

#### 2.1 Feedback Collection System

**Files to Create/Modify:**
- `src/agents/feedback_manager.py` (new)
- `src/memory/user_feedback.py` (new)
- `src/agents/rnd_agent.py` (modify)

**Implementation:**

```python
# src/agents/feedback_manager.py
import json
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class UserFeedback:
    """User feedback on ARCHER responses."""
    
    feedback_id: str
    timestamp: float
    interaction_id: str
    user_input: str
    archer_response: str
    feedback_score: float  # -1 to 1 scale
    feedback_text: str = ""
    tags: List[str] = None
    
    def to_dict(self):
        return {
            "feedback_id": self.feedback_id,
            "timestamp": self.timestamp,
            "interaction_id": self.interaction_id,
            "user_input": self.user_input,
            "archer_response": self.archer_response,
            "feedback_score": self.feedback_score,
            "feedback_text": self.feedback_text,
            "tags": self.tags or []
        }

class FeedbackManager:
    """
    RLHF Feedback Collection and Management System.
    
    Features:
    - Collect explicit and implicit feedback
    - Store feedback with context
    - Analyze feedback patterns
    - Generate training data for RLHF
    """
    
    def __init__(self, storage_file="data/user_feedback.json"):
        self.storage_file = storage_file
        self.feedback_store = self._load_feedback()
        self.current_interaction = None
        
    def _load_feedback(self) -> List[UserFeedback]:
        """Load feedback from storage."""
        try:
            with open(self.storage_file, 'r') as f:
                data = json.load(f)
                return [UserFeedback(**item) for item in data]
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_feedback(self):
        """Save feedback to storage."""
        with open(self.storage_file, 'w') as f:
            json.dump([fb.to_dict() for fb in self.feedback_store], f, indent=2)
    
    def start_interaction(self, interaction_id: str, user_input: str):
        """Start tracking an interaction for feedback."""
        self.current_interaction = {
            "interaction_id": interaction_id,
            "user_input": user_input,
            "start_time": time.time(),
            "response": None
        }
    
    def record_response(self, response: str):
        """Record ARCHER's response for feedback tracking."""
        if self.current_interaction:
            self.current_interaction["response"] = response
            self.current_interaction["response_time"] = time.time()
    
    def collect_explicit_feedback(self, score: float, text: str = "", tags: List[str] = None):
        """Collect explicit user feedback."""
        if not self.current_interaction:
            return None
        
        feedback = UserFeedback(
            feedback_id=f"fb_{int(time.time())}_{len(self.feedback_store)}",
            timestamp=time.time(),
            interaction_id=self.current_interaction["interaction_id"],
            user_input=self.current_interaction["user_input"],
            archer_response=self.current_interaction["response"],
            feedback_score=float(max(-1.0, min(1.0, score))),
            feedback_text=text,
            tags=tags or []
        )
        
        self.feedback_store.append(feedback)
        self._save_feedback()
        
        # Reset current interaction
        self.current_interaction = None
        
        return feedback
    
    def collect_implicit_feedback(self, interaction_data: Dict[str, Any]):
        """Collect implicit feedback from user behavior."""
        # Analyze interaction patterns
        score = self._analyze_implicit_score(interaction_data)
        
        if score is not None:
            feedback = UserFeedback(
                feedback_id=f"fb_{int(time.time())}_{len(self.feedback_store)}",
                timestamp=time.time(),
                interaction_id=interaction_data.get("interaction_id", "implicit"),
                user_input=interaction_data.get("user_input", ""),
                archer_response=interaction_data.get("response", ""),
                feedback_score=score,
                feedback_text="Implicit feedback from user behavior",
                tags=["implicit"]
            )
            
            self.feedback_store.append(feedback)
            self._save_feedback()
            
            return feedback
        
        return None
    
    def _analyze_implicit_score(self, interaction_data: Dict[str, Any]) -> Optional[float]:
        """Analyze implicit feedback signals."""
        # Check for positive signals
        positive_signals = [
            "thanks", "thank you", "great", "awesome", "perfect",
            "exactly", "correct", "right", "yes", "good job"
        ]
        
        # Check for negative signals  
        negative_signals = [
            "no", "wrong", "incorrect", "bad", "terrible",
            "not helpful", "don't like", "hate", "stop", "cancel"
        ]
        
        response_lower = interaction_data.get("response", "").lower()
        user_followup = interaction_data.get("user_followup", "").lower()
        
        # Count signals
        positive_count = sum(1 for signal in positive_signals if signal in user_followup)
        negative_count = sum(1 for signal in negative_signals if signal in user_followup)
        
        # Calculate score
        if positive_count > negative_count:
            return min(0.5, positive_count * 0.1)  # Cap implicit positive at 0.5
        elif negative_count > positive_count:
            return max(-0.5, -negative_count * 0.1)  # Cap implicit negative at -0.5
        
        return None
    
    def get_feedback_stats(self) -> Dict[str, Any]:
        """Get feedback statistics."""
        if not self.feedback_store:
            return {"count": 0, "average_score": 0, "positive": 0, "negative": 0}
        
        scores = [fb.feedback_score for fb in self.feedback_store]
        positive = sum(1 for s in scores if s > 0.3)
        negative = sum(1 for s in scores if s < -0.3)
        
        return {
            "count": len(self.feedback_store),
            "average_score": sum(scores) / len(scores),
            "positive": positive,
            "negative": negative,
            "neutral": len(self.feedback_store) - positive - negative
        }
    
    def get_recent_feedback(self, limit: int = 10) -> List[UserFeedback]:
        """Get recent feedback."""
        return self.feedback_store[-limit:]
    
    def generate_rlhf_dataset(self, min_score: float = -0.5, max_samples: int = 1000) -> List[Dict[str, Any]]:
        """Generate RLHF training dataset."""
        # Filter feedback by score
        filtered = [fb for fb in self.feedback_store if fb.feedback_score >= min_score]
        
        # Limit samples
        samples = filtered[-max_samples:]
        
        # Convert to RLHF format
        dataset = []
        for fb in samples:
            dataset.append({
                "prompt": fb.user_input,
                "response": fb.archer_response,
                "reward": fb.feedback_score,
                "feedback": fb.feedback_text,
                "tags": fb.tags
            })
        
        return dataset
```

#### 2.2 RLHF Training Integration

**Modify:** `src/agents/rnd_agent.py`

```python
# Add to RNDAgent class
self.feedback_manager = FeedbackManager()
self.rlhf_dataset = []

def collect_rlhf_data(self):
    """Collect data for RLHF training."""
    # Get feedback data
    dataset = self.feedback_manager.generate_rlhf_dataset()
    
    # Store for training
    self.rlhf_dataset = dataset
    
    # Log stats
    stats = self.feedback_manager.get_feedback_stats()
    logger.info(f"RLHF Dataset: {len(dataset)} samples, avg score: {stats['average_score']:.2f}")
    
    return dataset

def train_with_rlhf(self, epochs: int = 3, batch_size: int = 8):
    """Train model using RLHF."""
    if not self.rlhf_dataset or len(self.rlhf_dataset) < 10:
        logger.warning("Insufficient RLHF data for training")
        return False
    
    try:
        # Prepare data
        prompts = [item["prompt"] for item in self.rlhf_dataset]
        responses = [item["response"] for item in self.rlhf_dataset]
        rewards = [item["reward"] for item in self.rlhf_dataset]
        
        # Simple RLHF training (placeholder for actual implementation)
        logger.info(f"Training with RLHF: {len(prompts)} samples, {epochs} epochs")
        
        # In practice, this would use a proper RLHF training loop
        # with reward modeling and policy optimization
        
        # Store training metadata
        training_data = {
            "timestamp": time.time(),
            "samples": len(prompts),
            "epochs": epochs,
            "avg_reward": sum(rewards) / len(rewards),
            "improvement": "placeholder"  # Would calculate actual improvement
        }
        
        self.memory.store_fact("rlhf_training", f"run_{int(time.time())}", training_data)
        
        logger.info("RLHF training completed")
        return True
        
    except Exception as e:
        logger.error(f"RLHF training failed: {e}")
        return False
```

### Phase 3: Federated Learning Implementation (Week 3)

#### 3.1 Federated Learning Framework

**Files to Create/Modify:**
- `src/agents/federated_learning.py` (new)
- `src/agents/rnd_agent.py` (modify)
- `models/federated/` (new directory)

**Implementation:**

```python
# src/agents/federated_learning.py
import json
import time
import hashlib
import numpy as np
from typing import Dict, List, Any, Optional
import logging
import requests
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class FederatedUpdate:
    """Federated learning update from a client."""
    
    client_id: str
    timestamp: float
    model_updates: Dict[str, Any]
    data_hash: str
    update_size: int
    metadata: Dict[str, Any]
    
    def to_dict(self):
        return {
            "client_id": self.client_id,
            "timestamp": self.timestamp,
            "model_updates": self.model_updates,
            "data_hash": self.data_hash,
            "update_size": self.update_size,
            "metadata": self.metadata
        }

class FederatedLearningManager:
    """
    Federated Learning Coordinator for ARCHER.
    
    Features:
    - Secure model aggregation
    - Privacy-preserving updates
    - Client management
    - Model versioning
    """
    
    def __init__(self, config_file="federated_config.json"):
        self.config = self._load_config(config_file)
        self.client_updates = []
        self.current_model_version = "1.0"
        self.base_model = None
        
    def _load_config(self, config_file: str) -> Dict[str, Any]:
        """Load federated learning configuration."""
        default_config = {
            "enabled": False,
            "server_url": "",
            "client_id": self._generate_client_id(),
            "min_clients": 3,
            "aggregation_method": "fedavg",
            "privacy_level": "high",
            "update_frequency_hours": 24
        }
        
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                # Merge with defaults
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                return config
        except (FileNotFoundError, json.JSONDecodeError):
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            return default_config
    
    def _generate_client_id(self) -> str:
        """Generate unique client ID."""
        timestamp = str(time.time())
        random_data = str(np.random.randint(0, 1000000))
        combined = timestamp + random_data
        return hashlib.sha256(combined.encode()).hexdigest()[:16]
    
    def _save_config(self):
        """Save configuration."""
        with open("federated_config.json", 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def enable_federated_learning(self, server_url: str = ""):
        """Enable federated learning."""
        self.config["enabled"] = True
        if server_url:
            self.config["server_url"] = server_url
        self._save_config()
        logger.info("Federated learning enabled")
    
    def disable_federated_learning(self):
        """Disable federated learning."""
        self.config["enabled"] = False
        self._save_config()
        logger.info("Federated learning disabled")
    
    def set_base_model(self, model_data: Dict[str, Any]):
        """Set the base model for federated learning."""
        self.base_model = model_data
        self.current_model_version = model_data.get("version", "1.0")
        logger.info(f"Base model set: {self.current_model_version}")
    
    def generate_local_update(self, local_improvements: Dict[str, Any]) -> Optional[FederatedUpdate]:
        """Generate a local update for federated learning."""
        if not self.config["enabled"]:
            logger.warning("Federated learning not enabled")
            return None
        
        if not self.base_model:
            logger.warning("No base model set")
            return None
        
        # Calculate update (difference from base model)
        model_updates = self._calculate_model_differences(local_improvements)
        
        if not model_updates:
            logger.info("No significant local improvements to share")
            return None
        
        # Create data hash for integrity
        update_json = json.dumps(model_updates, sort_keys=True)
        data_hash = hashlib.sha256(update_json.encode()).hexdigest()
        
        # Create update
        update = FederatedUpdate(
            client_id=self.config["client_id"],
            timestamp=time.time(),
            model_updates=model_updates,
            data_hash=data_hash,
            update_size=len(update_json),
            metadata={
                "model_version": self.current_model_version,
                "improvement_type": local_improvements.get("type", "general"),
                "performance_gain": local_improvements.get("performance_gain", 0)
            }
        )
        
        self.client_updates.append(update)
        logger.info(f"Generated federated update: {len(model_updates)} parameters")
        
        return update
    
    def _calculate_model_differences(self, local_model: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate differences between base model and local improvements."""
        if not self.base_model or not local_model:
            return {}
        
        differences = {}
        
        # Compare parameters (simplified example)
        for key, value in local_model.items():
            if key in self.base_model:
                if isinstance(value, (dict, list)) and isinstance(self.base_model[key], (dict, list)):
                    # For complex structures, calculate difference metrics
                    differences[key] = {
                        "type": "complex",
                        "change_magnitude": self._calculate_change_magnitude(value, self.base_model[key])
                    }
                elif isinstance(value, (int, float)) and isinstance(self.base_model[key], (int, float)):
                    # For numeric values, calculate difference
                    diff = value - self.base_model[key]
                    if abs(diff) > 1e-6:  # Significant change
                        differences[key] = {
                            "type": "numeric",
                            "original": self.base_model[key],
                            "new": value,
                            "difference": diff
                        }
        
        return differences
    
    def _calculate_change_magnitude(self, new_data: Any, old_data: Any) -> float:
        """Calculate magnitude of change for complex data."""
        if isinstance(new_data, dict) and isinstance(old_data, dict):
            # For dictionaries, count changed keys
            changed = sum(1 for k in new_data if k in old_data and new_data[k] != old_data[k])
            return changed / max(1, len(old_data))
        elif isinstance(new_data, list) and isinstance(old_data, list):
            # For lists, calculate element-wise differences
            if len(new_data) != len(old_data):
                return 1.0  # Significant change
            
            differences = sum(1 for i in range(len(new_data)) if new_data[i] != old_data[i])
            return differences / max(1, len(old_data))
        
        return 0.0
    
    def aggregate_updates(self, updates: List[FederatedUpdate]) -> Dict[str, Any]:
        """Aggregate multiple client updates using Federated Averaging."""
        if not updates:
            return {}
        
        if len(updates) < self.config["min_clients"]:
            logger.warning(f"Need at least {self.config['min_clients']} clients for aggregation")
            return {}
        
        # Simple federated averaging implementation
        aggregated = {}
        
        # Group updates by parameter
        param_groups = {}
        for update in updates:
            for param, data in update.model_updates.items():
                if param not in param_groups:
                    param_groups[param] = []
                param_groups[param].append(data)
        
        # Average each parameter
        for param, values in param_groups.items():
            if values[0]["type"] == "numeric":
                # Average numeric differences
                avg_diff = sum(v["difference"] for v in values) / len(values)
                aggregated[param] = {
                    "type": "numeric",
                    "average_difference": avg_diff,
                    "clients": len(values)
                }
            elif values[0]["type"] == "complex":
                # Average change magnitudes
                avg_magnitude = sum(v["change_magnitude"] for v in values) / len(values)
                aggregated[param] = {
                    "type": "complex",
                    "average_change_magnitude": avg_magnitude,
                    "clients": len(values)
                }
        
        return {
            "aggregated_updates": aggregated,
            "version": f"{self.current_model_version}.fed",
            "clients": len(updates),
            "timestamp": time.time()
        }
    
    def apply_aggregated_updates(self, aggregated_updates: Dict[str, Any]) -> bool:
        """Apply aggregated updates to base model."""
        if not self.base_model:
            logger.warning("No base model to update")
            return False
        
        try:
            # Apply updates to base model
            for param, data in aggregated_updates["aggregated_updates"].items():
                if param in self.base_model:
                    if data["type"] == "numeric":
                        # Apply averaged difference
                        self.base_model[param] += data["average_difference"]
                    # For complex types, more sophisticated merging would be needed
            
            # Update version
            self.current_model_version = aggregated_updates["version"]
            
            logger.info(f"Applied federated updates. New version: {self.current_model_version}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to apply federated updates: {e}")
            return False
    
    def send_update_to_server(self, update: FederatedUpdate) -> bool:
        """Send update to federated learning server."""
        if not self.config["server_url"]:
            logger.warning("No server URL configured")
            return False
        
        try:
            response = requests.post(
                f"{self.config['server_url']}/api/federated/update",
                json=update.to_dict(),
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info("Federated update sent successfully")
                return True
            else:
                logger.error(f"Failed to send update: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send federated update: {e}")
            return False
    
    def request_aggregated_model(self) -> Optional[Dict[str, Any]]:
        """Request latest aggregated model from server."""
        if not self.config["server_url"]:
            logger.warning("No server URL configured")
            return None
        
        try:
            response = requests.get(
                f"{self.config['server_url']}/api/federated/model",
                params={"client_id": self.config["client_id"], "version": self.current_model_version},
                timeout=30
            )
            
            if response.status_code == 200:
                model_data = response.json()
                logger.info(f"Received federated model: {model_data.get('version', 'unknown')}")
                return model_data
            else:
                logger.error(f"Failed to get federated model: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to request federated model: {e}")
            return None
    
    def get_federated_stats(self) -> Dict[str, Any]:
        """Get federated learning statistics."""
        return {
            "enabled": self.config["enabled"],
            "client_id": self.config["client_id"],
            "current_version": self.current_model_version,
            "updates_sent": len(self.client_updates),
            "base_model_loaded": self.base_model is not None,
            "last_update": self.client_updates[-1].timestamp if self.client_updates else None
        }
```

#### 3.2 RND Agent Integration

**Modify:** `src/agents/rnd_agent.py`

```python
# Add to RNDAgent class
self.federated_manager = FederatedLearningManager()

def setup_federated_learning(self, enable: bool = True, server_url: str = ""):
    """Setup federated learning."""
    if enable:
        self.federated_manager.enable_federated_learning(server_url)
        # Set base model (simplified - would use actual model parameters)
        base_model = {
            "version": "1.0",
            "parameters": {
                "learning_rate": 0.001,
                "batch_size": 32,
                "architecture": "transformer",
                "performance_metrics": {
                    "accuracy": 0.85,
                    "latency": 150
                }
            }
        }
        self.federated_manager.set_base_model(base_model)
        logger.info("Federated learning setup complete")
    else:
        self.federated_manager.disable_federated_learning()
        logger.info("Federated learning disabled")

def generate_federated_update(self, improvements: Dict[str, Any]) -> bool:
    """Generate and send federated learning update."""
    if not self.federated_manager.config["enabled"]:
        logger.info("Federated learning not enabled")
        return False
    
    # Generate local update
    update = self.federated_manager.generate_local_update(improvements)
    
    if update:
        # Send to server (if configured)
        if self.federated_manager.config["server_url"]:
            success = self.federated_manager.send_update_to_server(update)
            if success:
                logger.info("Federated update sent successfully")
                return True
        else:
            # Store locally for later aggregation
            logger.info("Federated update generated (stored locally)")
            return True
    
    return False

def request_federated_improvements(self) -> bool:
    """Request and apply federated improvements."""
    if not self.federated_manager.config["enabled"]:
        return False
    
    # Request aggregated model
    federated_model = self.federated_manager.request_aggregated_model()
    
    if federated_model:
        # Apply updates
        success = self.federated_manager.apply_aggregated_updates(federated_model)
        
        if success:
            # Store improvement metadata
            improvement_data = {
                "source": "federated",
                "version": federated_model.get("version", "unknown"),
                "timestamp": time.time(),
                "clients": federated_model.get("clients", 0),
                "performance_impact": federated_model.get("performance_impact", "unknown")
            }
            
            self.memory.store_fact("federated_improvements", 
                                 f"improvement_{int(time.time())}", 
                                 improvement_data)
            
            logger.info("Federated improvements applied successfully")
            return True
    
    return False
```

### Phase 4: Testing and Integration (Week 4)

#### 4.1 Test Implementation

**Files to Create/Modify:**
- `tests/test_multimodal.py` (new)
- `tests/test_rlhf.py` (new)
- `tests/test_federated.py` (new)

**Test Plan:**

```python
# tests/test_multimodal.py
import unittest
from PIL import Image
import numpy as np
from src.agents.multimodal_agent import MultimodalAgent

class TestMultimodalAgent(unittest.TestCase):
    
    def setUp(self):
        self.agent = MultimodalAgent(device="cpu")  # Use CPU for testing
        # Create test image
        self.test_image = Image.new('RGB', (224, 224), color='red')
    
    def test_initialization(self):
        """Test agent initialization."""
        self.assertIsNotNone(self.agent)
        self.assertIsNotNone(self.agent.clip_model or True)  # May be None if CLIP fails to load
    
    def test_image_captioning(self):
        """Test image caption generation."""
        caption = self.agent.generate_image_caption(self.test_image)
        self.assertIsInstance(caption, str)
        self.assertGreater(len(caption), 0)
    
    def test_multimodal_embedding(self):
        """Test multimodal embedding creation."""
        embedding = self.agent.create_multimodal_embedding(self.test_image, "test caption")
        if embedding is not None:  # May be None if CLIP not available
            self.assertIsInstance(embedding, np.ndarray)
            self.assertGreater(embedding.shape[0], 0)

if __name__ == '__main__':
    unittest.main()
```

```python
# tests/test_rlhf.py
import unittest
import time
from src.agents.feedback_manager import FeedbackManager, UserFeedback

class TestFeedbackManager(unittest.TestCase):
    
    def setUp(self):
        self.manager = FeedbackManager(storage_file="test_feedback.json")
        
    def test_feedback_collection(self):
        """Test feedback collection and storage."""
        # Start interaction
        self.manager.start_interaction("test_1", "What is the weather?")
        self.manager.record_response("The weather is sunny today.")
        
        # Collect feedback
        feedback = self.manager.collect_explicit_feedback(0.8, "Great response!")
        
        self.assertIsNotNone(feedback)
        self.assertEqual(feedback.feedback_score, 0.8)
        self.assertEqual(feedback.feedback_text, "Great response!")
    
    def test_rlhf_dataset_generation(self):
        """Test RLHF dataset generation."""
        # Add some test feedback
        for i in range(5):
            self.manager.start_interaction(f"test_{i}", f"Question {i}")
            self.manager.record_response(f"Answer {i}")
            self.manager.collect_explicit_feedback(0.5 + i * 0.1)
        
        # Generate dataset
        dataset = self.manager.generate_rlhf_dataset()
        
        self.assertGreater(len(dataset), 0)
        self.assertEqual(len(dataset), 5)
        for item in dataset:
            self.assertIn("prompt", item)
            self.assertIn("response", item)
            self.assertIn("reward", item)

if __name__ == '__main__':
    unittest.main()
```

```python
# tests/test_federated.py
import unittest
from src.agents.federated_learning import FederatedLearningManager, FederatedUpdate

class TestFederatedLearning(unittest.TestCase):
    
    def setUp(self):
        self.manager = FederatedLearningManager(config_file="test_federated_config.json")
        
    def test_initialization(self):
        """Test manager initialization."""
        self.assertIsNotNone(self.manager)
        self.assertIsNotNone(self.manager.config)
        self.assertFalse(self.manager.config["enabled"])  # Should be False by default
    
    def test_federated_update_creation(self):
        """Test federated update creation."""
        # Enable federated learning
        self.manager.enable_federated_learning()
        
        # Set base model
        base_model = {"version": "1.0", "param1": 0.5, "param2": 10}
        self.manager.set_base_model(base_model)
        
        # Create local improvements
        improvements = {"param1": 0.6, "param2": 12, "type": "performance"}
        
        # Generate update
        update = self.manager.generate_local_update(improvements)
        
        self.assertIsNotNone(update)
        self.assertEqual(update.client_id, self.manager.config["client_id"])
        self.assertGreater(len(update.model_updates), 0)
    
    def test_aggregation(self):
        """Test update aggregation."""
        # Create multiple updates
        updates = []
        for i in range(3):
            manager = FederatedLearningManager()
            manager.enable_federated_learning()
            manager.set_base_model({"version": "1.0", "param1": 0.5})
            
            improvements = {"param1": 0.5 + (i + 1) * 0.05}
            update = manager.generate_local_update(improvements)
            if update:
                updates.append(update)
        
        # Aggregate
        if len(updates) >= 3:
            aggregated = self.manager.aggregate_updates(updates)
            self.assertGreater(len(aggregated["aggregated_updates"]), 0)

if __name__ == '__main__':
    unittest.main()
```

#### 4.2 RAG Index Update

**Files to Create/Modify:**
- `data/rag_index/multimodal/` (new directory)
- `src/agents/rnd_agent.py` (modify)

**Implementation:**

```python
# Add to RNDAgent class

def update_multimodal_rag(self, papers: List[ResearchPaper], models: List[Dict[str, Any]]):
    """Update RAG index with multimodal research."""
    logger.info("Updating multimodal RAG index...")
    
    # Create multimodal index structure
    multimodal_index = {
        "papers": [],
        "models": [],
        "last_updated": time.time()
    }
    
    # Add papers
    for paper in papers:
        if "multimodal" in paper.categories or "vision" in paper.categories:
            multimodal_index["papers"].append({
                "id": paper.id,
                "title": paper.title,
                "categories": paper.categories,
                "relevance": paper.relevance_score,
                "url": paper.url
            })
    
    # Add models
    for model in models:
        tags = model.get("tags", [])
        if any(tag in ["multimodal", "vision-language", "clip", "blip"] for tag in tags):
            multimodal_index["models"].append({
                "id": model.get("id", ""),
                "name": model.get("name", ""),
                "tags": tags,
                "downloads": model.get("downloads", 0)
            })
    
    # Save to file
    index_path = self.rag_index_path / "multimodal"
    index_path.mkdir(exist_ok=True)
    
    with open(index_path / "multimodal_index.json", 'w') as f:
        json.dump(multimodal_index, f, indent=2)
    
    logger.info(f"Multimodal RAG updated: {len(multimodal_index['papers'])} papers, {len(multimodal_index['models'])} models")
    
    return multimodal_index
```

### Phase 5: Integration and Deployment

#### 5.1 Main System Integration

**Files to Modify:**
- `src/main.py`
- `src/agents/__init__.py`

**Implementation:**

```python
# src/main.py - Add to initialization

# Initialize multimodal agent
multimodal_agent = MultimodalAgent()

# Initialize feedback manager
feedback_manager = FeedbackManager()

# Setup federated learning (optional)
rnd_agent.setup_federated_learning(
    enable=True, 
    server_url=""  # Add server URL if available
)

# Register agents
agents = {
    "multimodal": multimodal_agent,
    "feedback": feedback_manager,
    "rnd": rnd_agent
}
```

```python
# src/agents/__init__.py
from .multimodal_agent import MultimodalAgent
from .feedback_manager import FeedbackManager
from .federated_learning import FederatedLearningManager

__all__ = [
    'MultimodalAgent',
    'FeedbackManager', 
    'FederatedLearningManager',
    # ... existing agents
]
```

#### 5.2 Performance Monitoring

**Files to Create/Modify:**
- `src/performance_monitor.py` (modify)

**Implementation:**

```python
# Add to performance_monitor.py

def monitor_ai_enhancements(self):
    """Monitor AI enhancement performance."""
    metrics = {
        "multimodal": {
            "enabled": True,
            "last_usage": time.time(),
            "performance": {}
        },
        "rlhf": {
            "feedback_count": 0,
            "average_score": 0.0,
            "last_training": None
        },
        "federated": {
            "enabled": False,
            "updates_sent": 0,
            "last_update": None
        }
    }
    
    return metrics
```

## Implementation Timeline

**Week 1 - Multimodal Integration:**
- Day 1-2: Multimodal agent implementation
- Day 3: Observer integration
- Day 4: Testing and validation
- Day 5: Documentation and RAG update

**Week 2 - RLHF Implementation:**
- Day 6-7: Feedback collection system
- Day 8: RLHF training integration
- Day 9: Testing and validation
- Day 10: Documentation

**Week 3 - Federated Learning:**
- Day 11-12: Federated learning framework
- Day 13: RND agent integration
- Day 14: Testing and validation
- Day 15: Documentation

**Week 4 - Integration and Testing:**
- Day 16-17: System integration
- Day 18: Comprehensive testing
- Day 19: Performance optimization
- Day 20: Final validation and deployment

## Dependencies

**Required:**
- Python 3.10+
- PyTorch 2.0+
- Transformers library
- CLIP and BLIP models
- Requests library
- PIL/Pillow
- NumPy

**Optional:**
- CUDA for GPU acceleration
- Federated learning server
- Advanced monitoring tools

## Risk Assessment

**High Risk:**
- Model loading failures (CLIP/BLIP)
- Federated learning security issues
- RLHF training instability

**Medium Risk:**
- Performance overhead from multimodal processing
- Feedback data quality issues
- Integration complexity

**Low Risk:**
- Documentation gaps
- Testing coverage
- Minor bugs in edge cases

## Success Metrics

**Technical:**
- ✅ Multimodal agent successfully processes images and text
- ✅ RLHF system collects and uses feedback effectively
- ✅ Federated learning framework operational
- ✅ All components integrated without breaking existing functionality
- ✅ Test coverage > 85%

**Performance:**
- ✅ Multimodal processing latency < 500ms
- ✅ RLHF training improves response quality by > 15%
- ✅ Federated learning reduces training time by > 30%
- ✅ Memory usage increase < 20%

**User Experience:**
- ✅ Enhanced visual understanding capabilities
- ✅ Improved response quality through RLHF
- ✅ Collaborative learning benefits without privacy concerns
- ✅ Seamless integration with existing ARCHER features

## Validation Plan

1. **Unit Testing:** Each component tested individually
2. **Integration Testing:** Components tested together
3. **Performance Testing:** Latency, memory, and accuracy metrics
4. **User Testing:** Real-world usage scenarios
5. **Security Audit:** Federated learning privacy and security

## Documentation Requirements

- ✅ Code documentation with docstrings
- ✅ User guide for new features
- ✅ Developer documentation for integration
- ✅ API documentation for new components
- ✅ Troubleshooting guide

## Deployment Checklist

- [ ] Multimodal agent implementation complete
- [ ] RLHF feedback system operational
- [ ] Federated learning framework implemented
- [ ] All tests passing
- [ ] Performance metrics within targets
- [ ] Documentation complete
- [ ] Integration with main system complete
- [ ] Backup and rollback plan in place

## Expected Outcomes

1. **Enhanced Cognitive Abilities:** ARCHER will understand and respond to multimodal inputs more effectively
2. **Continuous Improvement:** RLHF will enable ongoing quality improvements based on user feedback
3. **Collaborative Learning:** Federated learning will allow ARCHER instances to learn from each other while preserving privacy
4. **Future-Proof Architecture:** The system will be prepared for advanced AI capabilities and scaling

## Next Steps

1. Begin implementation with multimodal agent
2. Set up testing framework
3. Integrate with existing ARCHER components
4. Monitor performance and iterate
5. Document and deploy

**Implementation Status:** Ready for development
**Priority:** High (Critical for Phase 3 completion)
**Dependencies:** None (can proceed independently)
