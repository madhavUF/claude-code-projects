"""
Configuration management for the Indian History YouTube Automation project.
Loads configuration from YAML files and environment variables.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv

from .logger import get_logger

logger = get_logger(__name__)


class Config:
    """
    Configuration manager that loads settings from YAML and environment variables.
    """

    def __init__(self, config_path: Optional[str] = None, env_path: Optional[str] = None):
        """
        Initialize configuration.

        Args:
            config_path: Path to config.yaml file
            env_path: Path to .env file
        """
        self.project_root = Path(__file__).parent.parent.parent

        # Load environment variables
        if env_path:
            load_dotenv(env_path)
        else:
            # Try to load from default location
            default_env = self.project_root / ".env"
            if default_env.exists():
                load_dotenv(default_env)

        # Load YAML configuration
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = self.project_root / "config" / "config.yaml"

        self._config: Dict[str, Any] = {}
        self._load_config()

    def _load_config(self) -> None:
        """Load configuration from YAML file."""
        try:
            if not self.config_path.exists():
                logger.warning(f"Config file not found at {self.config_path}, using defaults")
                self._config = {}
                return

            with open(self.config_path, 'r') as f:
                self._config = yaml.safe_load(f) or {}

            logger.info(f"Configuration loaded from {self.config_path}")
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            self._config = {}

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.

        Args:
            key: Configuration key (e.g., 'content.script.target_word_count')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value

    def get_env(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Get an environment variable.

        Args:
            key: Environment variable name
            default: Default value if not found

        Returns:
            Environment variable value or default
        """
        return os.getenv(key, default)

    def get_api_key(self, provider: str = None) -> Optional[str]:
        """
        Get API key for the specified provider.

        Args:
            provider: AI provider name (anthropic, openai). If None, uses default from config.

        Returns:
            API key or None
        """
        if provider is None:
            provider = self.get('content.ai_provider', 'anthropic')

        key_map = {
            'anthropic': 'ANTHROPIC_API_KEY',
            'openai': 'OPENAI_API_KEY'
        }

        env_key = key_map.get(provider.lower())
        if not env_key:
            logger.error(f"Unknown AI provider: {provider}")
            return None

        api_key = self.get_env(env_key)
        if not api_key:
            logger.warning(f"API key not found for provider: {provider}")

        return api_key

    def get_data_dir(self, subdir: str = None) -> Path:
        """
        Get path to data directory or subdirectory.

        Args:
            subdir: Subdirectory name (scripts, audio, images, videos)

        Returns:
            Path to data directory
        """
        data_dir = self.project_root / "data"

        if subdir:
            data_dir = data_dir / subdir
            data_dir.mkdir(parents=True, exist_ok=True)

        return data_dir

    def __repr__(self) -> str:
        """String representation of config."""
        return f"Config(config_path={self.config_path})"


# Global config instance
_config_instance: Optional[Config] = None


def get_config(config_path: Optional[str] = None, env_path: Optional[str] = None) -> Config:
    """
    Get or create the global configuration instance.

    Args:
        config_path: Path to config.yaml file
        env_path: Path to .env file

    Returns:
        Config instance
    """
    global _config_instance

    if _config_instance is None:
        _config_instance = Config(config_path, env_path)

    return _config_instance
