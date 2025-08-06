"""Pytest fixtures and configuration for CCPM tests."""

import json
import tempfile
from pathlib import Path
from typing import Any, Dict, Generator

import pytest


@pytest.fixture
def tmp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def valid_config_data() -> Dict[str, Any]:
    """Return valid configuration data."""
    return {
        "project": "TestProject",
        "pre_text": "Context: Test\n",
        "post_text": "\nEnd of prompt",
        "phone": "+1234567890",
        "block": "Claude needs interaction for $project",
        "finished": "$project prompts completed",
    }


@pytest.fixture
def valid_config_file(tmp_dir: Path, valid_config_data: Dict[str, Any]) -> Path:
    """Create a valid configuration file."""
    config_path = tmp_dir / "config.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(valid_config_data, f)
    return config_path


@pytest.fixture
def prompts_content() -> str:
    """Return sample prompts content."""
    return """First prompt

Second prompt with
multiple lines

Third prompt"""


@pytest.fixture
def prompts_file(tmp_dir: Path, prompts_content: str) -> Path:
    """Create a prompts file."""
    prompts_path = tmp_dir / "prompts.txt"
    with open(prompts_path, "w", encoding="utf-8") as f:
        f.write(prompts_content)
    return prompts_path