"""Tests for configuration loading and validation."""

import json
import os
from pathlib import Path
from typing import Any, Dict

import pytest

from ccpm.config import ConfigError, ConfigLoader, Configuration


class TestConfigLoader:
    """Test suite for ConfigLoader class."""

    def test_load_valid_config(self, valid_config_file: Path) -> None:
        """Test loading a valid configuration file."""
        loader = ConfigLoader()
        config = loader.load_config(valid_config_file)

        assert config.project == "TestProject"
        assert config.pre_text == "Context: Test\n"
        assert config.post_text == "\nEnd of prompt"
        assert config.phone == "+1234567890"
        assert config.block_message == "Claude needs interaction for $project"
        assert config.finished_message == "$project prompts completed"
        assert config.config_path == valid_config_file.resolve()

    def test_file_not_found(self, tmp_dir: Path) -> None:
        """Test handling of missing configuration file."""
        loader = ConfigLoader()
        non_existent = tmp_dir / "missing.json"

        with pytest.raises(FileNotFoundError, match="Configuration file not found"):
            loader.load_config(non_existent)

    def test_invalid_json(self, tmp_dir: Path) -> None:
        """Test handling of invalid JSON file."""
        config_path = tmp_dir / "invalid.json"
        with open(config_path, "w", encoding="utf-8") as f:
            f.write("{ invalid json }")

        loader = ConfigLoader()
        with pytest.raises(ConfigError, match="Invalid JSON"):
            loader.load_config(config_path)

    def test_missing_required_fields(self, tmp_dir: Path) -> None:
        """Test validation of missing required fields."""
        config_path = tmp_dir / "incomplete.json"
        incomplete_data = {
            "project": "Test",
            "pre_text": "pre",
            # Missing: post_text, phone, block, finished
        }
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(incomplete_data, f)

        loader = ConfigLoader()
        with pytest.raises(ConfigError, match="Missing required configuration fields"):
            loader.load_config(config_path)

    def test_invalid_phone_format(self, tmp_dir: Path, valid_config_data: Dict[str, Any]) -> None:
        """Test validation of invalid phone number format."""
        valid_config_data["phone"] = "1234567890"  # Missing + prefix
        config_path = tmp_dir / "bad_phone.json"
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(valid_config_data, f)

        loader = ConfigLoader()
        with pytest.raises(ConfigError, match="Invalid phone number format"):
            loader.load_config(config_path)

    def test_phone_formats(self, tmp_dir: Path, valid_config_data: Dict[str, Any]) -> None:
        """Test various phone number formats."""
        valid_phones = [
            "+1234567890",
            "+12345678901234",  # 14 digits
            "+441234567890",  # UK format
        ]

        invalid_phones = [
            "1234567890",  # No + prefix
            "+0123456789",  # Starts with 0
            "+123456789012345",  # 15 digits (too long)
            "+1",  # Too short
            "++1234567890",  # Double +
            "+12 345 6789",  # Contains spaces
        ]

        loader = ConfigLoader()

        # Test valid phone numbers
        for phone in valid_phones:
            valid_config_data["phone"] = phone
            config_path = tmp_dir / f"phone_{phone.replace('+', '')}.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(valid_config_data, f)
            config = loader.load_config(config_path)
            assert config.phone == phone

        # Test invalid phone numbers
        for phone in invalid_phones:
            valid_config_data["phone"] = phone
            config_path = tmp_dir / f"invalid_{phone.replace('+', '').replace(' ', '')}.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(valid_config_data, f)
            with pytest.raises(ConfigError, match="Invalid phone number format"):
                loader.load_config(config_path)

    def test_field_length_validation(self, tmp_dir: Path, valid_config_data: Dict[str, Any]) -> None:
        """Test validation of field length constraints."""
        test_cases = [
            ("project", "", "Project name must be between 1 and 50 characters"),
            ("project", "a" * 51, "Project name must be between 1 and 50 characters"),
            ("pre_text", "a" * 501, "pre_text must not exceed 500 characters"),
            ("post_text", "a" * 501, "post_text must not exceed 500 characters"),
            ("block", "a" * 201, "block message must not exceed 200 characters"),
            ("finished", "a" * 201, "finished message must not exceed 200 characters"),
        ]

        loader = ConfigLoader()
        for field, value, error_msg in test_cases:
            test_config = valid_config_data.copy()
            test_config[field] = value
            config_path = tmp_dir / f"test_{field}.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(test_config, f)

            with pytest.raises(ConfigError, match=error_msg):
                loader.load_config(config_path)

    def test_non_string_fields(self, tmp_dir: Path, valid_config_data: Dict[str, Any]) -> None:
        """Test validation of non-string field types."""
        loader = ConfigLoader()
        for field in ConfigLoader.REQUIRED_FIELDS:
            test_config = valid_config_data.copy()
            test_config[field] = 123  # Non-string value
            config_path = tmp_dir / f"non_string_{field}.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(test_config, f)

            with pytest.raises(ConfigError, match=f"field '{field}' must be a string"):
                loader.load_config(config_path)

    def test_file_permissions_warning(
        self, tmp_dir: Path, valid_config_data: Dict[str, Any], caplog: Any
    ) -> None:
        """Test warning for insecure file permissions."""
        config_path = tmp_dir / "config.json"
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(valid_config_data, f)

        # Set permissions to 644 (not recommended)
        os.chmod(config_path, 0o644)

        loader = ConfigLoader()
        loader.load_config(config_path)

        assert "Recommended permissions are 600" in caplog.text

    def test_substitute_variables(self, valid_config_file: Path) -> None:
        """Test variable substitution in templates."""
        loader = ConfigLoader()
        config = loader.load_config(valid_config_file)

        # Test substitution
        result = loader.substitute_variables("$project is running", config)
        assert result == "TestProject is running"

        # Test multiple substitutions
        result = loader.substitute_variables("$project: $project complete", config)
        assert result == "TestProject: TestProject complete"

        # Test no substitution needed
        result = loader.substitute_variables("No variables here", config)
        assert result == "No variables here"

    def test_get_config(self, valid_config_file: Path) -> None:
        """Test getting the loaded configuration."""
        loader = ConfigLoader()

        # Before loading
        assert loader.get_config() is None

        # After loading
        config = loader.load_config(valid_config_file)
        assert loader.get_config() == config

    def test_validate_config_method(self) -> None:
        """Test the validate_config method directly."""
        loader = ConfigLoader()

        # Valid config
        valid_data = {
            "project": "Test",
            "pre_text": "pre",
            "post_text": "post",
            "phone": "+123",
            "block": "block",
            "finished": "done",
        }
        assert loader.validate_config(valid_data) is True

        # Missing field
        invalid_data = valid_data.copy()
        del invalid_data["phone"]
        with pytest.raises(ConfigError, match="Missing required configuration fields: phone"):
            loader.validate_config(invalid_data)

        # Non-string field
        invalid_data = valid_data.copy()
        invalid_data["project"] = 123
        with pytest.raises(ConfigError, match="field 'project' must be a string"):
            loader.validate_config(invalid_data)


class TestConfiguration:
    """Test suite for Configuration dataclass."""

    def test_valid_configuration(self) -> None:
        """Test creating a valid Configuration object."""
        config = Configuration(
            project="TestProject",
            pre_text="pre",
            post_text="post",
            phone="+1234567890",
            block_message="blocked",
            finished_message="done",
            config_path=Path("/test/config.json"),
        )

        assert config.project == "TestProject"
        assert config.phone == "+1234567890"

    def test_invalid_phone_validation(self) -> None:
        """Test phone number validation in Configuration."""
        with pytest.raises(ConfigError, match="Invalid phone number format"):
            Configuration(
                project="Test",
                pre_text="pre",
                post_text="post",
                phone="invalid",
                block_message="blocked",
                finished_message="done",
                config_path=Path("/test/config.json"),
            )

    def test_field_length_validation_in_config(self) -> None:
        """Test field length validation in Configuration."""
        with pytest.raises(ConfigError, match="Project name must be between"):
            Configuration(
                project="",
                pre_text="pre",
                post_text="post",
                phone="+1234567890",
                block_message="blocked",
                finished_message="done",
                config_path=Path("/test/config.json"),
            )