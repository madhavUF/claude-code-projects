"""
Script generation for the Indian History YouTube Automation project.
Uses AI to generate historically accurate and engaging video scripts.
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
import yaml

from ..utils.logger import get_logger
from ..utils.config import get_config
from .topic_manager import Topic

logger = get_logger(__name__)


class ScriptGenerator:
    """
    Generates video scripts using AI models (Anthropic Claude or OpenAI GPT).
    """

    def __init__(self, ai_provider: Optional[str] = None):
        """
        Initialize script generator.

        Args:
            ai_provider: AI provider to use (anthropic or openai). If None, uses config default.
        """
        self.config = get_config()

        # Determine AI provider
        self.ai_provider = ai_provider or self.config.get('content.ai_provider', 'anthropic')

        # Get API key
        self.api_key = self.config.get_api_key(self.ai_provider)
        if not self.api_key:
            raise ValueError(f"API key not found for provider: {self.ai_provider}")

        # Load model configuration
        self.model = self.config.get('content.model', 'claude-sonnet-4-5-20250929')
        self.max_tokens = self.config.get('content.max_tokens', 4000)
        self.temperature = self.config.get('content.temperature', 0.7)

        # Script specifications
        self.target_duration = self.config.get('content.script.target_duration_seconds', 600)
        self.words_per_minute = self.config.get('content.script.words_per_minute', 150)
        self.target_word_count = self.config.get('content.script.target_word_count', 1500)
        self.min_sources = self.config.get('content.script.min_sources', 3)

        # Load prompts
        self.prompts = self._load_prompts()

        # Initialize AI client
        self.client = self._initialize_client()

        logger.info(f"ScriptGenerator initialized with provider: {self.ai_provider}, model: {self.model}")

    def _load_prompts(self) -> Dict[str, str]:
        """Load prompt templates from YAML file."""
        try:
            prompts_file = self.config.project_root / "config" / "prompts" / "script_prompts.yaml"

            if not prompts_file.exists():
                logger.warning(f"Prompts file not found at {prompts_file}, using defaults")
                return self._get_default_prompts()

            with open(prompts_file, 'r') as f:
                prompts = yaml.safe_load(f)

            logger.debug("Loaded prompt templates")
            return prompts

        except Exception as e:
            logger.error(f"Error loading prompts: {e}")
            return self._get_default_prompts()

    def _get_default_prompts(self) -> Dict[str, str]:
        """Get default prompts if file not found."""
        return {
            'system_prompt': "You are an expert historian specializing in Indian history.",
            'script_generation_prompt': "Generate a video script about: {title}"
        }

    def _initialize_client(self):
        """Initialize the AI client based on provider."""
        if self.ai_provider == 'anthropic':
            try:
                from anthropic import Anthropic
                return Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("anthropic package not installed. Run: pip install anthropic")

        elif self.ai_provider == 'openai':
            try:
                from openai import OpenAI
                return OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package not installed. Run: pip install openai")

        else:
            raise ValueError(f"Unsupported AI provider: {self.ai_provider}")

    def generate_script(self, topic: Topic, output_dir: Optional[str] = None) -> Optional[str]:
        """
        Generate a video script for the given topic.

        Args:
            topic: Topic to generate script for
            output_dir: Directory to save script (default: data/scripts)

        Returns:
            Path to generated script file or None if failed
        """
        try:
            logger.info(f"Generating script for topic: {topic.title}")

            # Prepare prompt with topic details
            script_prompt = self._prepare_prompt(topic)

            # Generate script using AI
            script_content = self._call_ai_api(script_prompt)

            if not script_content:
                logger.error("Failed to generate script content")
                return None

            # Save script to file
            script_path = self._save_script(topic, script_content, output_dir)

            logger.info(f"Script generated successfully: {script_path}")
            return script_path

        except Exception as e:
            logger.error(f"Error generating script: {e}")
            return None

    def _prepare_prompt(self, topic: Topic) -> str:
        """
        Prepare the prompt for script generation.

        Args:
            topic: Topic to generate prompt for

        Returns:
            Formatted prompt string
        """
        keywords_str = ", ".join(topic.keywords) if topic.keywords else "N/A"

        prompt = self.prompts.get('script_generation_prompt', '').format(
            title=topic.title,
            description=topic.description,
            era=topic.era,
            estimated_date=topic.estimated_date,
            keywords=keywords_str,
            target_duration=self.target_duration,
            target_word_count=self.target_word_count,
            words_per_minute=self.words_per_minute,
            min_sources=self.min_sources
        )

        return prompt

    def _call_ai_api(self, prompt: str) -> Optional[str]:
        """
        Call the AI API to generate content.

        Args:
            prompt: Prompt to send to AI

        Returns:
            Generated content or None if failed
        """
        try:
            system_prompt = self.prompts.get('system_prompt', '')

            if self.ai_provider == 'anthropic':
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    system=system_prompt,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.content[0].text

            elif self.ai_provider == 'openai':
                response = self.client.chat.completions.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Error calling AI API: {e}")
            return None

    def _save_script(self, topic: Topic, content: str, output_dir: Optional[str] = None) -> str:
        """
        Save generated script to file.

        Args:
            topic: Topic the script was generated for
            content: Script content
            output_dir: Directory to save script

        Returns:
            Path to saved script file
        """
        if output_dir:
            save_dir = Path(output_dir)
        else:
            save_dir = self.config.get_data_dir('scripts')

        save_dir.mkdir(parents=True, exist_ok=True)

        # Create filename from topic title
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{topic.id}_{timestamp}_{self._sanitize_filename(topic.title)}.md"
        filepath = save_dir / filename

        # Format script with metadata
        formatted_content = self._format_script_file(topic, content)

        # Save to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(formatted_content)

        logger.debug(f"Saved script to {filepath}")
        return str(filepath)

    def _format_script_file(self, topic: Topic, content: str) -> str:
        """
        Format script file with metadata header.

        Args:
            topic: Topic information
            content: Script content

        Returns:
            Formatted script content
        """
        header = f"""---
Topic ID: {topic.id}
Title: {topic.title}
Era: {topic.era}
Date: {topic.estimated_date}
Keywords: {', '.join(topic.keywords)}
Generated: {datetime.now().isoformat()}
AI Provider: {self.ai_provider}
Model: {self.model}
---

"""
        return header + content

    def _sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename by removing invalid characters.

        Args:
            filename: Original filename

        Returns:
            Sanitized filename
        """
        # Remove invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '')

        # Replace spaces with underscores and limit length
        filename = filename.replace(' ', '_').lower()
        return filename[:50]  # Limit length

    def research_topic(self, topic: Topic) -> Optional[str]:
        """
        Generate research and context for a topic (useful for pre-planning).

        Args:
            topic: Topic to research

        Returns:
            Research content or None if failed
        """
        try:
            logger.info(f"Researching topic: {topic.title}")

            research_prompt = self.prompts.get('research_prompt', '').format(
                title=topic.title,
                era=topic.era,
                estimated_date=topic.estimated_date
            )

            research_content = self._call_ai_api(research_prompt)

            if research_content:
                logger.info("Research completed successfully")

            return research_content

        except Exception as e:
            logger.error(f"Error researching topic: {e}")
            return None

    def __repr__(self) -> str:
        """String representation."""
        return f"ScriptGenerator(provider={self.ai_provider}, model={self.model})"
