"""
Stable Diffusion Connector for ARCHER SWARM 2.0

Connector for the Stable Diffusion image generation model.
Provides text-to-image generation, image editing, and style transfer capabilities.
"""

import logging
import os
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class StableDiffusionConnector:
    """
    Connector for Stable Diffusion model.
    
    Stable Diffusion is a latent text-to-image diffusion model capable of
    generating photo-realistic images from text descriptions.
    """
    
    def __init__(self):
        """Initialize the Stable Diffusion connector."""
        self.model = None
        self.pipe = None
        self.model_loaded = False
        self.model_path = os.getenv("STABLE_DIFFUSION_MODEL_PATH", "CompVis/stable-diffusion-v1-4")
        
        # Try to load the model
        self._load_model()

    def _load_model(self):
        """Load the Stable Diffusion model."""
        try:
            # Check if diffusers is available
            import diffusers
            from diffusers import StableDiffusionPipeline
            import torch
            
            logger.info(f"Loading Stable Diffusion model from: {self.model_path}")
            
            # Load pipeline
            self.pipe = StableDiffusionPipeline.from_pretrained(
                self.model_path,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
            )
            
            # Move to GPU if available, otherwise CPU
            device = "cuda" if torch.cuda.is_available() else "cpu"
            self.pipe = self.pipe.to(device)
            
            self.model_loaded = True
            logger.info("✓ Stable Diffusion model loaded successfully")
            logger.info(f"Using device: {device}")
            
        except ImportError:
            logger.error("Diffusers library not available. Install with: pip install diffusers")
            self.model_loaded = False
            
        except Exception as e:
            logger.error(f"Failed to load Stable Diffusion model: {e}")
            self.model_loaded = False

    def is_available(self) -> bool:
        """Check if the Stable Diffusion connector is available."""
        return self.model_loaded and self.pipe is not None

    def generate_image(
        self,
        prompt: str,
        style: Optional[str] = None,
        resolution: str = "512x512",
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate an image using Stable Diffusion.
        
        Args:
            prompt: Text description of the image
            style: Artistic style modifier
            resolution: Image resolution (e.g., "512x512")
            context: Additional context
            
        Returns:
            Dictionary with generated image information
        """
        if not self.is_available():
            raise RuntimeError("Stable Diffusion model not available")
        
        try:
            import torch
            from PIL import Image
            import io
            import base64
            
            # Parse resolution
            try:
                width, height = map(int, resolution.lower().split('x'))
            except:
                width, height = 512, 512  # Default
            
            # Apply style modifier if provided
            styled_prompt = self._apply_style_modifier(prompt, style)
            
            logger.info(f"Generating image: {styled_prompt}")
            logger.info(f"Resolution: {width}x{height}")
            
            # Generate image
            with torch.autocast("cuda" if torch.cuda.is_available() else "cpu"):
                image = self.pipe(
                    styled_prompt,
                    width=width,
                    height=height,
                    num_inference_steps=50,
                    guidance_scale=7.5
                ).images[0]
            
            # Save image to bytes
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            img_bytes = img_byte_arr.getvalue()
            
            # Encode as base64 for easy transmission
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            
            # Generate filename
            filename = self._generate_filename(prompt, style, resolution)
            filepath = os.path.join("image_output", filename)
            
            # Save to file
            image.save(filepath)
            
            return {
                "prompt": prompt,
                "styled_prompt": styled_prompt,
                "style": style or "default",
                "resolution": resolution,
                "image_data": img_base64,
                "image_format": "png",
                "image_size": len(img_bytes),
                "filename": filename,
                "filepath": filepath,
                "generation_method": "stable_diffusion",
                "model_version": self.model_path,
                "success": True,
                "message": "Image generated successfully"
            }
            
        except Exception as e:
            logger.error(f"Stable Diffusion image generation failed: {e}")
            raise

    def _apply_style_modifier(self, prompt: str, style: Optional[str] = None) -> str:
        """Apply style modifiers to the prompt."""
        if not style:
            return prompt
        
        style_modifiers = {
            "realistic": "photorealistic, highly detailed, 8k resolution",
            "cartoon": "vibrant cartoon style, bold outlines, animated",
            "anime": "anime style, Japanese animation, expressive characters",
            "watercolor": "watercolor painting, soft edges, flowing colors",
            "oil_painting": "oil painting, textured brush strokes, classical art",
            "sketch": "pencil sketch, detailed line art, black and white",
            "cyberpunk": "cyberpunk style, neon lights, futuristic city",
            "fantasy": "fantasy art, magical elements, mystical creatures",
            "sci_fi": "science fiction, advanced technology, space themes",
            "minimalist": "minimalist design, clean lines, simple composition"
        }
        
        modifier = style_modifiers.get(style, style)
        return f"{prompt}, {modifier}"

    def _generate_filename(self, prompt: str, style: Optional[str] = None, resolution: str = "512x512") -> str:
        """Generate a filename for the generated image."""
        import time
        from datetime import datetime
        
        # Clean prompt for filename
        clean_prompt = "".join(c if c.isalnum() or c in ["_", "-"] else "_" for c in prompt.lower())
        clean_prompt = clean_prompt[:50]  # Limit length
        
        style_part = f"_{style}" if style else ""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        return f"sd_gen_{timestamp}_{clean_prompt}{style_part}_{resolution}.png"

    def edit_image(
        self,
        image_data: Any,
        edit_prompt: str,
        style: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Edit an existing image using Stable Diffusion.
        
        Args:
            image_data: Image data to edit (file path, URL, or binary)
            edit_prompt: Description of edits to make
            style: Target artistic style
            context: Additional context
            
        Returns:
            Dictionary with edited image information
        """
        if not self.is_available():
            raise RuntimeError("Stable Diffusion model not available")
        
        try:
            # In a full implementation, this would use Stable Diffusion img2img
            # For now, we'll simulate the functionality
            
            # Apply style to edit prompt
            styled_prompt = self._apply_style_modifier(edit_prompt, style)
            
            return {
                "edit_prompt": edit_prompt,
                "styled_prompt": styled_prompt,
                "style": style or "default",
                "edit_method": "stable_diffusion_img2img",
                "model_version": self.model_path,
                "status": "simulated",
                "message": "Image editing would be performed using Stable Diffusion img2img pipeline"
            }
            
        except Exception as e:
            logger.error(f"Stable Diffusion image editing failed: {e}")
            raise

    def transfer_style(
        self,
        image_data: Any,
        target_style: str,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Apply style transfer using Stable Diffusion.
        
        Args:
            image_data: Image data to transform
            target_style: Style to apply
            context: Additional context
            
        Returns:
            Dictionary with style transfer results
        """
        if not self.is_available():
            raise RuntimeError("Stable Diffusion model not available")
        
        try:
            # In a full implementation, this would use Stable Diffusion with style prompts
            # For now, we'll simulate the functionality
            
            style_desc = self._get_style_description(target_style)
            
            return {
                "target_style": target_style,
                "style_description": style_desc,
                "style_transfer_method": "stable_diffusion",
                "model_version": self.model_path,
                "status": "simulated",
                "message": f"Style transfer would transform the image into {style_desc} style"
            }
            
        except Exception as e:
            logger.error(f"Stable Diffusion style transfer failed: {e}")
            raise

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
        if not self.is_available():
            raise RuntimeError("Stable Diffusion model not available")
        
        try:
            # In a full implementation, this would use a separate image captioning model
            # For now, we'll simulate the functionality
            
            return {
                "description": "This image contains visual elements that would be described in detail by an image captioning model.",
                "description_method": "simulated_captioning",
                "model_version": self.model_path,
                "status": "simulated",
                "message": "Image description would be generated using a dedicated captioning model"
            }
            
        except Exception as e:
            logger.error(f"Stable Diffusion image description failed: {e}")
            raise

    def process_request(self, prompt: str, context: Optional[Dict] = None, **kwargs) -> Any:
        """
        Process a general request using Stable Diffusion.
        
        Args:
            prompt: Input prompt
            context: Additional context
            **kwargs: Additional parameters
            
        Returns:
            Model response
        """
        # Determine request type from context or kwargs
        request_type = kwargs.get("request_type", "image_generation")
        style = kwargs.get("style")
        resolution = kwargs.get("resolution", "512x512")
        image_data = kwargs.get("image_data")
        
        if request_type == "image_generation":
            return self.generate_image(prompt, style=style, resolution=resolution, context=context)
        elif request_type == "image_editing":
            return self.edit_image(image_data, prompt, style=style, context=context)
        elif request_type == "style_transfer":
            return self.transfer_style(image_data, prompt, context=context)
        elif request_type == "image_description":
            return self.describe_image(image_data, context=context)
        else:
            # Default to image generation
            return self.generate_image(prompt, style=style, resolution=resolution, context=context)

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        if not self.is_available():
            return {"status": "not_available"}
        
        return {
            "status": "available",
            "model_path": self.model_path,
            "model_type": "stable_diffusion",
            "is_local": True,
            "requires_auth": False,
            "capabilities": [
                "image_generation",
                "image_editing",
                "style_transfer",
                "multi_style_support",
                "high_resolution"
            ],
            "supported_styles": [
                "realistic", "cartoon", "anime", "watercolor", "oil_painting",
                "sketch", "cyberpunk", "fantasy", "sci_fi", "minimalist"
            ],
            "default_resolution": "512x512",
            "max_resolution": "1024x1024"
        }