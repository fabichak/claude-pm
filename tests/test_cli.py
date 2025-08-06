"""Tests for CLI argument parsing and validation."""

import sys
from pathlib import Path
from typing import Any, List

import pytest

from ccpm.cli import (
    EXIT_CONFIG_ERROR,
    EXIT_FILE_NOT_FOUND,
    EXIT_SUCCESS,
    create_parser,
    main,
    parse_args,
    setup_logging,
    validate_arguments,
)


class TestArgumentParser:
    """Test suite for argument parser creation and configuration."""

    def test_create_parser(self) -> None:
        """Test parser creation and basic configuration."""
        parser = create_parser()
        assert parser.prog == "ccpm"
        assert "Claude Code Prompt Manager" in parser.description

    def test_parse_valid_args(self) -> None:
        """Test parsing valid command-line arguments."""
        args = parse_args(["prompts.txt", "--config", "config.json"])
        assert args.prompts == "prompts.txt"
        assert args.config == "config.json"
        assert args.verbose is False

    def test_parse_with_verbose(self) -> None:
        """Test parsing with verbose flag."""
        args = parse_args(["prompts.txt", "--config", "config.json", "--verbose"])
        assert args.verbose is True

        # Test short form
        args = parse_args(["prompts.txt", "--config", "config.json", "-v"])
        assert args.verbose is True

    def test_missing_required_config(self) -> None:
        """Test that --config is required."""
        with pytest.raises(SystemExit) as exc_info:
            parse_args(["prompts.txt"])
        assert exc_info.value.code != 0

    def test_missing_prompts_file(self) -> None:
        """Test that prompts file is required."""
        with pytest.raises(SystemExit) as exc_info:
            parse_args(["--config", "config.json"])
        assert exc_info.value.code != 0

    def test_version_flag(self, capsys: Any) -> None:
        """Test --version flag."""
        with pytest.raises(SystemExit) as exc_info:
            parse_args(["--version"])
        assert exc_info.value.code == 0
        captured = capsys.readouterr()
        assert "ccpm" in captured.stdout

    def test_help_flag(self, capsys: Any) -> None:
        """Test --help flag."""
        with pytest.raises(SystemExit) as exc_info:
            parse_args(["--help"])
        assert exc_info.value.code == 0
        captured = capsys.readouterr()
        assert "Claude Code Prompt Manager" in captured.stdout
        assert "Exit Codes:" in captured.stdout


class TestArgumentValidation:
    """Test suite for argument validation."""

    def test_validate_existing_files(
        self, prompts_file: Path, valid_config_file: Path
    ) -> None:
        """Test validation with existing files."""
        # Create mock args object
        class Args:
            prompts = str(prompts_file)
            config = str(valid_config_file)

        args = Args()
        prompts_path, config_path = validate_arguments(args)

        assert prompts_path.exists()
        assert config_path.exists()
        assert prompts_path == prompts_file.resolve()
        assert config_path == valid_config_file.resolve()

    def test_validate_missing_prompts_file(self, tmp_dir: Path, valid_config_file: Path) -> None:
        """Test validation with missing prompts file."""

        class Args:
            prompts = str(tmp_dir / "missing.txt")
            config = str(valid_config_file)

        args = Args()
        with pytest.raises(SystemExit) as exc_info:
            validate_arguments(args)
        assert exc_info.value.code == EXIT_FILE_NOT_FOUND

    def test_validate_missing_config_file(self, prompts_file: Path, tmp_dir: Path) -> None:
        """Test validation with missing config file."""

        class Args:
            prompts = str(prompts_file)
            config = str(tmp_dir / "missing.json")

        args = Args()
        with pytest.raises(SystemExit) as exc_info:
            validate_arguments(args)
        assert exc_info.value.code == EXIT_FILE_NOT_FOUND

    def test_validate_directory_as_file(self, tmp_dir: Path, valid_config_file: Path) -> None:
        """Test validation when directory is provided instead of file."""

        class Args:
            prompts = str(tmp_dir)  # Directory, not file
            config = str(valid_config_file)

        args = Args()
        with pytest.raises(SystemExit) as exc_info:
            validate_arguments(args)
        assert exc_info.value.code == EXIT_FILE_NOT_FOUND

    def test_absolute_path_conversion(self, prompts_file: Path, valid_config_file: Path) -> None:
        """Test that relative paths are converted to absolute."""
        # Change to parent directory
        import os

        original_cwd = os.getcwd()
        try:
            os.chdir(prompts_file.parent)

            class Args:
                prompts = prompts_file.name  # Relative path
                config = str(valid_config_file)  # Absolute path

            args = Args()
            prompts_path, config_path = validate_arguments(args)

            assert prompts_path.is_absolute()
            assert config_path.is_absolute()
        finally:
            os.chdir(original_cwd)


class TestLoggingSetup:
    """Test suite for logging configuration."""

    def test_setup_logging_info_level(self, caplog: Any) -> None:
        """Test logging setup with INFO level (default)."""
        setup_logging(verbose=False)
        import logging

        logger = logging.getLogger("test")
        logger.info("Info message")
        logger.debug("Debug message")

        # Only INFO should be captured
        assert "Info message" in caplog.text
        assert "Debug message" not in caplog.text

    def test_setup_logging_debug_level(self, caplog: Any) -> None:
        """Test logging setup with DEBUG level (verbose)."""
        setup_logging(verbose=True)
        import logging

        logger = logging.getLogger("test")
        logger.info("Info message")
        logger.debug("Debug message")

        # Both should be captured
        assert "Info message" in caplog.text
        assert "Debug message" in caplog.text


class TestMainFunction:
    """Test suite for main CLI entry point."""

    def test_main_with_valid_files(
        self, prompts_file: Path, valid_config_file: Path
    ) -> None:
        """Test main function with valid files."""
        exit_code = main([str(prompts_file), "--config", str(valid_config_file)])
        assert exit_code == EXIT_SUCCESS

    def test_main_with_verbose(
        self, prompts_file: Path, valid_config_file: Path, caplog: Any
    ) -> None:
        """Test main function with verbose logging."""
        exit_code = main([str(prompts_file), "--config", str(valid_config_file), "--verbose"])
        assert exit_code == EXIT_SUCCESS
        assert "Starting CCPM" in caplog.text

    def test_main_with_missing_file(self, tmp_dir: Path, valid_config_file: Path) -> None:
        """Test main function with missing prompts file."""
        exit_code = main([str(tmp_dir / "missing.txt"), "--config", str(valid_config_file)])
        assert exit_code == EXIT_FILE_NOT_FOUND

    def test_main_with_keyboard_interrupt(
        self, prompts_file: Path, valid_config_file: Path, monkeypatch: Any
    ) -> None:
        """Test handling of keyboard interrupt."""

        def raise_keyboard_interrupt(*args: Any, **kwargs: Any) -> None:
            raise KeyboardInterrupt()

        # Patch validate_arguments to raise KeyboardInterrupt
        monkeypatch.setattr("ccpm.cli.validate_arguments", raise_keyboard_interrupt)

        exit_code = main([str(prompts_file), "--config", str(valid_config_file)])
        assert exit_code == EXIT_SUCCESS

    def test_main_with_unexpected_error(
        self, prompts_file: Path, valid_config_file: Path, monkeypatch: Any
    ) -> None:
        """Test handling of unexpected errors."""

        def raise_exception(*args: Any, **kwargs: Any) -> None:
            raise RuntimeError("Unexpected error")

        # Patch validate_arguments to raise exception
        monkeypatch.setattr("ccpm.cli.validate_arguments", raise_exception)

        exit_code = main([str(prompts_file), "--config", str(valid_config_file)])
        assert exit_code == EXIT_CONFIG_ERROR

    def test_main_no_arguments(self) -> None:
        """Test main function with no arguments."""
        exit_code = main([])
        assert exit_code != EXIT_SUCCESS

    def test_main_help(self, capsys: Any) -> None:
        """Test main function with --help."""
        exit_code = main(["--help"])
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "Claude Code Prompt Manager" in captured.stdout

    def test_main_version(self, capsys: Any) -> None:
        """Test main function with --version."""
        exit_code = main(["--version"])
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "ccpm" in captured.stdout