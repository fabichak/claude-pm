"""Configuration loader and validator for CCPM."""

import json
import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

logger = logging.getLogger(__name__)


class ConfigError(Exception):
    """Configuration related errors."""

    pass


@dataclass
class Configuration:
    """Stores project-specific settings for prompt execution and notifications."""

    project: str
    pre_text: str
    post_text: str
    phone: str
    block_message: str
    finished_message: str
    config_path: Path

    def __post_init__(self) -> None:
        """Validate configuration after initialization."""
        self._validate_phone_number()
        self._validate_string_lengths()

    def _validate_phone_number(self) -> None:
        """Validate phone number format (E.164 standard)."""
        pattern = r"^\+[1-9]\d{1,14}$"
        if not re.match(pattern, self.phone):
            raise ConfigError(
                f"Invalid phone number format: {self.phone}. "
                "Must be E.164 format (e.g., +1234567890)"
            )

    def _validate_string_lengths(self) -> None:
        """Validate string field lengths."""
        if len(self.project) == 0 or len(self.project) > 50:
            raise ConfigError("Project name must be between 1 and 50 characters")

        if len(self.pre_text) > 500:
            raise ConfigError("pre_text must not exceed 500 characters")

        if len(self.post_text) > 500:
            raise ConfigError("post_text must not exceed 500 characters")

        if len(self.block_message) > 200:
            raise ConfigError("block message must not exceed 200 characters")

        if len(self.finished_message) > 200:
            raise ConfigError("finished message must not exceed 200 characters")


class ConfigLoader:
    """Load, validate, and provide access to configuration settings from JSON files."""

    REQUIRED_FIELDS = ["project", "pre_text", "post_text", "phone", "block", "finished"]

    def __init__(self) -> None:
        """Initialize the configuration loader."""
        self._config: Configuration | None = None

    def load_config(self, file_path: Path) -> Configuration:
        """
        Load and validate configuration from a JSON file.

        Args:
            file_path: Path to the configuration JSON file

        Returns:
            Configuration object with validated settings

        Raises:
            ConfigError: If configuration is invalid or file cannot be loaded
            FileNotFoundError: If configuration file doesn't exist
        """
        if not file_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {file_path}")

        # Check file permissions (warn if not 600)
        file_stat = file_path.stat()
        file_mode = oct(file_stat.st_mode)[-3:]
        if file_mode != "600":
            logger.warning(
                f"Configuration file {file_path} has permissions {file_mode}. "
                "Recommended permissions are 600 (owner read/write only)"
            )

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)
        except json.JSONDecodeError as e:
            raise ConfigError(f"Invalid JSON in configuration file: {e}")
        except Exception as e:
            raise ConfigError(f"Failed to read configuration file: {e}")

        # Validate required fields
        self.validate_config(config_data)

        # Create Configuration object
        try:
            config = Configuration(
                project=config_data["project"],
                pre_text=config_data["pre_text"],
                post_text=config_data["post_text"],
                phone=config_data["phone"],
                block_message=config_data["block"],
                finished_message=config_data["finished"],
                config_path=file_path.resolve(),
            )
        except Exception as e:
            raise ConfigError(f"Failed to create configuration: {e}")

        self._config = config
        logger.info(f"Configuration loaded successfully from {file_path}")
        return config

    def validate_config(self, config: Dict[str, Any]) -> bool:
        """
        Ensure all required fields are present in the configuration.

        Args:
            config: Dictionary containing configuration data

        Returns:
            True if configuration is valid

        Raises:
            ConfigError: If required fields are missing or invalid
        """
        missing_fields = []
        for field in self.REQUIRED_FIELDS:
            if field not in config:
                missing_fields.append(field)

        if missing_fields:
            raise ConfigError(f"Missing required configuration fields: {', '.join(missing_fields)}")

        # Validate field types
        for field in self.REQUIRED_FIELDS:
            if not isinstance(config[field], str):
                raise ConfigError(f"Configuration field '{field}' must be a string")

        return True

    def substitute_variables(self, template: str, config: Configuration) -> str:
        """
        Handle variable substitution in message templates.

        Args:
            template: Message template with potential $project variable
            config: Configuration object with project name

        Returns:
            Template with $project replaced by actual project name
        """
        return template.replace("$project", config.project)

    def get_config(self) -> Configuration | None:
        """
        Get the currently loaded configuration.

        Returns:
            Configuration object if loaded, None otherwise
        """
        return self._config