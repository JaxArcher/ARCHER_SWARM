"""
Response Handler Module
Connects GUI input to ARCHER backend and returns responses
"""

import logging
import os
from src.events.bus import bus
from src.llm.router import LLMRouter

logger = logging.getLogger(__name__)

# Optional vision import (only if enabled)
vision_enabled = os.getenv("ENABLE_VISION", "false").lower() == "true"
if vision_enabled:
    try:
        from src.vision.observer import Observer
        logger.info("Vision system enabled")
    except ImportError as e:
        logger.warning(f"Vision system disabled due to import error: {e}")
        vision_enabled = False
else:
    Observer = None
    logger.info("Vision system disabled by configuration")


class ResponseHandler:
    """Handles user input and generates responses"""

    def __init__(self):
        self.llm = LLMRouter()
        # Vision system is optional - only initialize if available and enabled
        self.observer = Observer if vision_enabled and Observer else None
        self._setup_event_handlers()
        
        # LLM Configuration
        self.llm_timeout = 30  # seconds
        self.max_retries = 3
        self.fallback_enabled = True
        
        logger.info("Response handler initialized with LLM integration")
        if self.observer:
            logger.info("Vision observer available")
        else:
            logger.info("Vision observer disabled")

    def _setup_event_handlers(self):
        """Subscribe to events and set up handlers"""
        # Use async subscribe for user.input since we're using async LLM calls
        bus.subscribe_async("user.input", self._handle_user_input)
        bus.subscribe(
            "therapist.proactive_intervention", self._handle_proactive_intervention
        )
        logger.info("Subscribed to user.input (async) and therapist events")

    async def _handle_user_input(self, event):
        """Handle user input and generate response"""
        try:
            user_input = event.get("text", "")
            if not user_input.strip():
                return

            logger.info(f"Processing input: {user_input}")
            
            # Set orb to thinking state
            bus.publish("gui.orb_state", {"state": "thinking"})

            # Check for vision commands
            if self._is_vision_command(user_input):
                response = self._handle_vision_command(user_input)
                # Emit response event
                bus.emit("assistant.response", {"text": response})
                logger.info(f"Response generated: {response}")
            else:
                # For longer queries, use streaming response
                if len(user_input.split()) > 10:  # More than 10 words
                    logger.info("Using streaming response for longer query")
                    await self._generate_streaming_response(user_input)
                else:
                    # Generate response using LLM
                    response = await self._generate_response(user_input)
                    
                    # Emit response event
                    bus.emit("assistant.response", {"text": response})
                    logger.info(f"Response generated: {response}")
                    
                    # Set orb to speaking state
                    bus.publish("gui.orb_state", {"state": "speaking"})

        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            bus.emit(
                "assistant.response",
                {"text": "Sorry, I encountered an error processing your request."},
            )
            # Set orb to error state on failure
            bus.publish("gui.orb_state", {"state": "error"})

    def _is_vision_command(self, user_input):
        """Check if input is a vision-related command"""
        vision_keywords = [
            "analyze",
            "observe",
            "look",
            "see",
            "scan",
            "detect",
            "what do you see",
            "what's around",
            "describe the scene",
            "check for objects",
            "identify objects",
        ]
        return any(keyword in user_input.lower() for keyword in vision_keywords)

    def _handle_vision_command(self, user_input):
        """Handle vision-related commands"""
        if not self.observer:
            return "Vision system is not available."

        try:
            # Determine analysis type
            user_input_lower = user_input.lower()
            if "object" in user_input_lower or "detect" in user_input_lower:
                analysis_type = "objects"
            elif "detailed" in user_input_lower or "full" in user_input_lower:
                analysis_type = "full"
            else:
                analysis_type = "detailed"

            # Trigger active observation
            results = self.observer.trigger_active_observation(analysis_type)

            if "error" in results:
                return f"Sorry, I couldn't analyze the scene: {results['error']}"

            # Format response
            response_parts = []

            if "emotion" in results:
                emotion = results["emotion"]
                confidence = results.get("emotion_confidence", 0)
                if emotion != "UNKNOWN":
                    response_parts.append(
                        f"I detect that you're feeling {emotion.lower()} (confidence: {confidence:.1%})"
                    )

            if "posture" in results:
                posture = results["posture"]
                if posture == "SLOUCHING":
                    response_parts.append(
                        "I notice you're slouching - try sitting up straight!"
                    )
                elif posture == "UPRIGHT":
                    response_parts.append("Your posture looks good!")

            if "objects" in results and results["objects"]:
                objects = results["objects"][:5]  # Limit to top 5
                object_descriptions = []
                for obj in objects:
                    obj_class = obj["class"]
                    confidence = obj.get("confidence", 0)
                    object_descriptions.append(f"{obj_class} ({confidence:.1%})")

                if object_descriptions:
                    response_parts.append(
                        f"I can see: {', '.join(object_descriptions)}"
                    )

            if not response_parts:
                response_parts.append(
                    "I don't see anything notable in the current scene."
                )

            return " ".join(response_parts)

        except Exception as e:
            logger.error(f"Vision command failed: {e}")
            return "Sorry, I had trouble analyzing the scene."

    def _handle_proactive_intervention(self, event):
        """Handle proactive therapist interventions by converting to assistant responses."""
        try:
            message = event.get("message", "")
            reason = event.get("reason", "general")
            context_score = event.get("context_score", 0.0)

            if not message:
                return

            logger.info(f"Converting therapist intervention to response: {message}")

            # Add context about the intervention being proactive
            contextual_message = f"{message} (I'm checking in because I noticed you seemed {reason.lower()})"

            # Emit as assistant response
            bus.emit("assistant.response", {"text": contextual_message})
            logger.info(f"Proactive intervention delivered: {contextual_message}")

        except Exception as e:
            logger.error(f"Failed to handle proactive intervention: {e}")

    async def _generate_response(self, user_input):
        """Generate response using LLM router with retry logic"""
        for attempt in range(self.max_retries):
            try:
                # Use assistant role for general queries
                result = await self.llm.assistant(user_input)
                return result.get("response", "I couldn't generate a response.")
                
            except Exception as e:
                logger.error(f"LLM attempt {attempt + 1} failed: {e}")
                if attempt < self.max_retries - 1:
                    import asyncio
                    await asyncio.sleep(1)  # Exponential backoff could be added
                else:
                    if self.fallback_enabled:
                        return "I'm experiencing technical difficulties. Please try again later."
                    else:
                        raise
    
    async def _generate_streaming_response(self, user_input):
        """Generate streaming response using LLM router"""
        try:
            # Set orb to speaking state for streaming
            bus.publish("gui.orb_state", {"state": "speaking"})
            
            # Use streaming assistant
            async for token in await self.llm.assistant_stream(user_input):
                # Emit each token as it arrives
                bus.publish("assistant.response_token", {"token": token})
                
        except Exception as e:
            logger.error(f"Streaming LLM generation failed: {e}")
            bus.publish("assistant.response", {
                "text": "Sorry, I'm having trouble processing your request right now."
            })
            # Set orb to error state on failure
            bus.publish("gui.orb_state", {"state": "error"})
    
    async def check_llm_health(self):
        """Check LLM health status"""
        try:
            health = await self.llm.health_check()
            logger.info(f"LLM Health Check: {health}")
            return health.get("overall") == "healthy"
        except Exception as e:
            logger.error(f"LLM health check failed: {e}")
            return False


# Global response handler instance
response_handler_instance = None

# NOTE: Response handler is NOT automatically initialized on import
# to avoid event loop issues. Must be explicitly created.
# Initialize with: response_handler_instance = ResponseHandler()
