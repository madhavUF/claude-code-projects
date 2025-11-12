"""
Image generation for the Indian History YouTube Automation project.
Uses DALL-E to generate historically accurate images for video content.
"""

import os
import re
import requests
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime

from openai import OpenAI

from ..utils.logger import get_logger
from ..utils.config import get_config

logger = get_logger(__name__)


class ImageGenerator:
    """
    Generates images for video content using DALL-E.
    """

    def __init__(self, model: str = 'dall-e-3', quality: str = 'standard'):
        """
        Initialize image generator.

        Args:
            model: DALL-E model ('dall-e-2' or 'dall-e-3')
            quality: Image quality ('standard' or 'hd') - only for dall-e-3
        """
        self.config = get_config()

        # Get OpenAI API key
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key or self.api_key == 'your_openai_api_key_here':
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.model = model
        self.quality = quality if model == 'dall-e-3' else None
        self.size = "1792x1024"  # 16:9 aspect ratio for YouTube

        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)

        logger.info(f"ImageGenerator initialized with model: {self.model}, quality: {self.quality}")

    def generate_images_from_script(
        self,
        script_path: str,
        num_images: int = 10,
        output_dir: Optional[str] = None
    ) -> Optional[List[str]]:
        """
        Generate images for a script.

        Args:
            script_path: Path to the script markdown file
            num_images: Number of images to generate
            output_dir: Directory to save images (default: data/images)

        Returns:
            List of paths to generated images or None if failed
        """
        try:
            logger.info(f"Generating {num_images} images for script: {script_path}")

            # Parse script to get sections and topics
            sections = self._parse_script_sections(script_path)

            if not sections:
                logger.error("Failed to parse script sections")
                return None

            # Generate image prompts for each section
            image_prompts = self._generate_image_prompts(sections, num_images, script_path)

            # Determine output directory
            if output_dir:
                save_dir = Path(output_dir)
            else:
                save_dir = self.config.get_data_dir('images')

            # Create subdirectory for this script
            script_filename = Path(script_path).stem
            script_image_dir = save_dir / script_filename
            script_image_dir.mkdir(parents=True, exist_ok=True)

            # Generate each image
            image_paths = []
            for i, prompt in enumerate(image_prompts, 1):
                logger.info(f"Generating image {i}/{len(image_prompts)}...")
                logger.debug(f"Prompt: {prompt}")

                image_path = self._generate_image(prompt, script_image_dir, i)

                if image_path:
                    image_paths.append(image_path)
                else:
                    logger.warning(f"Failed to generate image {i}")

            logger.info(f"Generated {len(image_paths)} images successfully")
            return image_paths

        except Exception as e:
            logger.error(f"Error generating images from script: {e}")
            return None

    def _parse_script_sections(self, script_path: str) -> List[Dict[str, str]]:
        """
        Parse script to extract sections and key topics.

        Returns:
            List of dicts with 'title' and 'content' for each section
        """
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Remove YAML front matter
            content = re.sub(r'^---\n.*?\n---\n', '', content, flags=re.DOTALL)

            # Get script title from first heading
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            script_title = title_match.group(1) if title_match else "Historical Topic"

            # Find all sections with [SECTION] markers or ## headings
            sections = []

            # Extract sections by markers like [INTRO], [SECTION 1], etc.
            section_pattern = r'\[([^\]]+)\]\n+(.*?)(?=\n\[|$)'
            matches = re.findall(section_pattern, content, re.DOTALL)

            for section_title, section_content in matches:
                # Skip sources, visual suggestions, etc.
                if section_title.upper() in ['SOURCES', 'VISUAL SUGGESTIONS', 'CTA']:
                    continue

                sections.append({
                    'title': section_title,
                    'content': section_content.strip()[:500],  # First 500 chars
                    'script_title': script_title
                })

            # If no sections found, split by major headings
            if not sections:
                heading_pattern = r'##\s+([^\n]+)\n+(.*?)(?=\n##|$)'
                matches = re.findall(heading_pattern, content, re.DOTALL)

                for heading, content_part in matches:
                    sections.append({
                        'title': heading,
                        'content': content_part.strip()[:500],
                        'script_title': script_title
                    })

            logger.debug(f"Found {len(sections)} sections in script")
            return sections

        except Exception as e:
            logger.error(f"Error parsing script sections: {e}")
            return []

    def _generate_image_prompts(
        self,
        sections: List[Dict[str, str]],
        num_images: int,
        script_path: str
    ) -> List[str]:
        """
        Generate DALL-E prompts for images based on script sections.

        Args:
            sections: List of script sections
            num_images: Number of images to generate
            script_path: Path to script file

        Returns:
            List of image generation prompts
        """
        # Get script metadata
        script_title = sections[0]['script_title'] if sections else "Historical scene"

        # Select sections to visualize (evenly distributed)
        selected_sections = []
        if len(sections) <= num_images:
            selected_sections = sections
        else:
            step = len(sections) / num_images
            for i in range(num_images):
                idx = int(i * step)
                selected_sections.append(sections[idx])

        # Generate prompts
        prompts = []

        for section in selected_sections:
            # Create a detailed prompt for DALL-E
            prompt = self._create_image_prompt(
                section['title'],
                section['content'],
                script_title
            )
            prompts.append(prompt)

        # Pad with general images if needed
        while len(prompts) < num_images:
            prompts.append(
                f"A cinematic, historically accurate scene depicting {script_title}. "
                f"Educational documentary style, detailed, realistic, dramatic lighting."
            )

        return prompts

    def _create_image_prompt(self, section_title: str, content: str, script_title: str) -> str:
        """
        Create a detailed DALL-E prompt for a section.

        Args:
            section_title: Title of the section
            content: Section content
            script_title: Overall script title

        Returns:
            Detailed image generation prompt
        """
        # Base style for historical accuracy
        base_style = (
            "A cinematic, photorealistic historical scene. "
            "Educational documentary style, detailed and historically accurate. "
            "Dramatic lighting, rich colors, suitable for YouTube video."
        )

        # Create context-aware prompt
        prompt = f"Scene from '{script_title}' - {section_title}. {base_style}"

        return prompt[:1000]  # DALL-E has prompt length limits

    def _generate_image(self, prompt: str, output_dir: Path, index: int) -> Optional[str]:
        """
        Generate a single image using DALL-E.

        Args:
            prompt: Image generation prompt
            output_dir: Directory to save image
            index: Image number

        Returns:
            Path to generated image or None if failed
        """
        try:
            # Call DALL-E API
            response = self.client.images.generate(
                model=self.model,
                prompt=prompt,
                size=self.size,
                quality=self.quality,
                n=1
            )

            # Get image URL
            image_url = response.data[0].url

            # Download image
            image_filename = f"image_{index:03d}.png"
            image_path = output_dir / image_filename

            logger.debug(f"Downloading image from: {image_url}")

            img_response = requests.get(image_url, timeout=30)
            img_response.raise_for_status()

            with open(image_path, 'wb') as f:
                f.write(img_response.content)

            # Log file size
            file_size_mb = image_path.stat().st_size / (1024 * 1024)
            logger.debug(f"Image saved: {image_path} ({file_size_mb:.2f} MB)")

            return str(image_path)

        except Exception as e:
            logger.error(f"Error generating image: {e}")
            return None

    def __repr__(self) -> str:
        """String representation."""
        return f"ImageGenerator(model={self.model}, quality={self.quality})"
