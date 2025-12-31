"""
Image Generation Tools for ARCHER SWARM 2.0

Provides specialized image generation, manipulation, and analysis capabilities.
"""

import logging
import os
from typing import Optional, Dict, Any, List
from enum import Enum

logger = logging.getLogger(__name__)


class ImageStyle(Enum):
    """Enumeration of image styles."""
    REALISTIC = "realistic"
    CARTOON = "cartoon"
    ANIME = "anime"
    WATERCOLOR = "watercolor"
    OIL_PAINTING = "oil_painting"
    SKETCH = "sketch"
    CYBERPUNK = "cyberpunk"
    FANTASY = "fantasy"
    SCI_FI = "sci_fi"
    MINIMALIST = "minimalist"


class ImageGenerationTools:
    """
    Image Generation Tools for ARCHER SWARM.
    
    Provides specialized capabilities for:
    - Text-to-image generation
    - Image manipulation and editing
    - Style transfer
    - Image analysis and description
    - Visual content creation
    """
    
    def __init__(self, connector=None):
        """Initialize the Image Generation Tools."""
        self.connector = connector
        self.generation_history = []
        self.supported_styles = [style.value for style in ImageStyle]
        
        # Create output directory if it doesn't exist
        self.output_dir = "image_output"
        os.makedirs(self.output_dir, exist_ok=True)
        
        logger.info("Image Generation Tools initialized")
        logger.info(f"Supported styles: {', '.join(self.supported_styles)}")

    def generate_image(
        self,
        prompt: str,
        style: Optional[str] = None,
        resolution: str = "512x512",
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate an image from a text prompt.
        
        Args:
            prompt: Description of the image to generate
            style: Artistic style for the image
            resolution: Resolution of the generated image
            context: Additional context
            
        Returns:
            Dictionary with generated image information
        """
        if not self.connector:
            logger.warning("No image generation connector available")
            return self._basic_image_generation(prompt, style, resolution)
        
        try:
            # Use the specialized model for image generation
            result = self.connector.generate_image(prompt, style=style, resolution=resolution, context=context)
            
            # Store in history
            self._store_generation_history(prompt, result, style, resolution)
            
            return {
                **result,
                "generation_method": "specialized_model",
                "style": style or "default",
                "resolution": resolution
            }
            
        except Exception as e:
            logger.error(f"Specialized image generation failed: {e}")
            return self._basic_image_generation(prompt, style, resolution)

    def _basic_image_generation(
        self,
        prompt: str,
        style: Optional[str] = None,
        resolution: str = "512x512"
    ) -> Dict[str, Any]:
        """
        Basic image generation fallback when specialized models are unavailable.
        
        Args:
            prompt: Description of the image to generate
            style: Artistic style
            resolution: Image resolution
            
        Returns:
            Dictionary with basic image generation information
        """
        # Generate a descriptive response instead of an actual image
        style_desc = f" in {style} style" if style else ""
        
        description = f"Image generation request received: {prompt}{style_desc} at {resolution} resolution."
        
        # Provide a textual description of what the image would look like
        image_description = self._generate_textual_image_description(prompt, style)
        
        return {
            "image_description": image_description,
            "prompt": prompt,
            "style": style or "default",
            "resolution": resolution,
            "generation_method": "textual_description",
            "status": "unavailable",
            "message": "Image generation models are not available. Here's a description of what the image would look like.",
            "suggested_filename": self._generate_filename(prompt, style, resolution)
        }

    def _generate_textual_image_description(self, prompt: str, style: Optional[str] = None) -> str:
        """Generate a textual description of what the image would look like."""
        style_desc = ""
        if style:
            style_mapping = {
                "realistic": "with photorealistic detail and accurate lighting",
                "cartoon": "in a vibrant, animated style with bold outlines",
                "anime": "in Japanese anime style with expressive characters",
                "watercolor": "with soft, flowing watercolor textures",
                "oil_painting": "with rich, textured brush strokes",
                "sketch": "as a detailed pencil sketch with visible lines",
                "cyberpunk": "in futuristic cyberpunk style with neon lights",
                "fantasy": "in magical fantasy style with mystical elements",
                "sci_fi": "in science fiction style with advanced technology",
                "minimalist": "with clean lines and simple composition"
            }
            style_desc = style_mapping.get(style, f"in {style} style")
        
        return f"This image would depict {prompt} {style_desc}. The composition would be balanced with appropriate lighting and color palette for the subject matter."

    def _generate_filename(self, prompt: str, style: Optional[str] = None, resolution: str = "512x512") -> str:
        """Generate a filename for the image."""
        import time
        from datetime import datetime
        
        # Clean prompt for filename
        clean_prompt = "".join(c if c.isalnum() or c in ["_", "-"] else "_" for c in prompt.lower())
        clean_prompt = clean_prompt[:50]  # Limit length
        
        style_part = f"_{style}" if style else ""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        return f"archer_gen_{timestamp}_{clean_prompt}{style_part}_{resolution}.png"

    def _store_generation_history(self, prompt: str, result: Dict[str, Any], style: Optional[str], resolution: str):
        """Store image generation in history."""
        import time
        from datetime import datetime
        
        history_record = {
            "timestamp": time.time(),
            "datetime": datetime.now().isoformat(),
            "prompt": prompt,
            "style": style or "default",
            "resolution": resolution,
            "result": result,
            "success": result.get("generation_method") != "textual_description"
        }
        
        self.generation_history.append(history_record)
        
        # Keep last 20 entries
        if len(self.generation_history) > 20:
            self.generation_history.pop(0)

    def edit_image(
        self,
        image_data: Any,
        edit_prompt: str,
        style: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Edit an existing image based on a prompt.
        
        Args:
            image_data: Image data (file path, URL, or binary data)
            edit_prompt: Description of edits to make
            style: Target artistic style
            context: Additional context
            
        Returns:
            Dictionary with edited image information
        """
        if not self.connector:
            return self._basic_image_editing(image_data, edit_prompt, style)
        
        try:
            result = self.connector.edit_image(image_data, edit_prompt, style=style, context=context)
            return {
                **result,
                "edit_method": "specialized_model"
            }
        except Exception as e:
            logger.error(f"Specialized image editing failed: {e}")
            return self._basic_image_editing(image_data, edit_prompt, style)

    def _basic_image_editing(
        self,
        image_data: Any,
        edit_prompt: str,
        style: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Basic image editing fallback.
        
        Args:
            image_data: Image data
            edit_prompt: Description of edits
            style: Target style
            
        Returns:
            Dictionary with basic editing information
        """
        return {
            "status": "unavailable",
            "message": "Image editing models are not available.",
            "edit_prompt": edit_prompt,
            "style": style or "default",
            "edit_method": "textual_description",
            "description": f"This edit would apply the following changes to the image: {edit_prompt}"
        }

    def transfer_style(
        self,
        image_data: Any,
        target_style: str,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Apply style transfer to an image.
        
        Args:
            image_data: Image data to transform
            target_style: Style to apply
            context: Additional context
            
        Returns:
            Dictionary with style transfer results
        """
        if not self.connector:
            return self._basic_style_transfer(image_data, target_style)
        
        try:
            result = self.connector.transfer_style(image_data, target_style, context=context)
            return {
                **result,
                "style_transfer_method": "specialized_model"
            }
        except Exception as e:
            logger.error(f"Specialized style transfer failed: {e}")
            return self._basic_style_transfer(image_data, target_style)

    def _basic_style_transfer(self, image_data: Any, target_style: str) -> Dict[str, Any]:
        """
        Basic style transfer fallback.
        
        Args:
            image_data: Image data
            target_style: Target style
            
        Returns:
            Dictionary with basic style transfer information
        """
        style_desc = self._get_style_description(target_style)
        
        return {
            "status": "unavailable",
            "message": "Style transfer models are not available.",
            "target_style": target_style,
            "style_transfer_method": "textual_description",
            "description": f"This would transform the image into {style_desc} style while preserving the original content and composition."
        }

    def _get_style_description(self, style: str) -> str:
        """Get description for a style."""
        style_mapping = {
            "realistic": "photorealistic",
            "cartoon": "vibrant cartoon",
            "anime": "Japanese anime",
            "watercolor": "soft watercolor",
            "oil_painting": "classical oil painting",
            "sketch": "detailed pencil sketch",
            "cyberpunk": "futuristic cyberpunk",
            "fantasy": "magical fantasy",
            "sci_fi": "science fiction",
            "minimalist": "clean minimalist"
        }
        return style_mapping.get(style, style)

    def describe_image(
        self,
        image_data: Any,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate a textual description of an image.
        
        Args:
            image_data: Image data to describe
            context: Additional context
            
        Returns:
            Dictionary with image description
        """
        if not self.connector:
            return self._basic_image_description(image_data)
        
        try:
            result = self.connector.describe_image(image_data, context=context)
            return {
                **result,
                "description_method": "specialized_model"
            }
        except Exception as e:
            logger.error(f"Specialized image description failed: {e}")
            return self._basic_image_description(image_data)

    def _basic_image_description(self, image_data: Any) -> Dict[str, Any]:
        """
        Basic image description fallback.
        
        Args:
            image_data: Image data
            
        Returns:
            Dictionary with basic description information
        """
        return {
            "status": "unavailable",
            "message": "Image description models are not available.",
            "description_method": "textual_fallback",
            "description": "This image contains visual content that would be described in detail if image analysis models were available."
        }

    def get_supported_styles(self) -> List[str]:
        """Get list of supported artistic styles."""
        return self.supported_styles

    def add_custom_style(self, style: str) -> bool:
        """Add support for a custom artistic style."""
        if style not in self.supported_styles:
            self.supported_styles.append(style)
            logger.info(f"Added support for style: {style}")
            return True
        return False

    def get_generation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent image generation history."""
        return self.generation_history[-limit:] if self.generation_history else []

    def get_tool_info(self) -> Dict[str, Any]:
        """Get information about the image generation tools."""
        return {
            "status": "available" if self.connector else "basic_mode",
            "supported_styles": self.supported_styles,
            "generation_history_count": len(self.generation_history),
            "output_directory": self.output_dir,
            "capabilities": [
                "image_generation",
                "image_editing",
                "style_transfer",
                "image_description",
                "multi_style_support"
            ],
            "connector_available": self.connector is not None and hasattr(self.connector, 'is_available') and self.connector.is_available()
        }