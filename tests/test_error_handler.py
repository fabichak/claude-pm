"""Tests for error handling."""

import time
from typing import Any, Dict

import pytest

from ccpm.error_handler import (
    CCPMError,
    ConfigError,
    ErrorHandler,
    ErrorStrategy,
    ExecutionError,
    NotificationError,
    PromptError,
)


class TestErrorHandler:
    """Test suite for ErrorHandler class."""

    def test_error_handler_initialization(self) -> None:
        """Test ErrorHandler initialization."""
        handler = ErrorHandler()
        assert handler.error_count == 0
        assert not handler.has_errors
        assert handler.create_error_report()["total_errors"] == 0

    def test_handle_config_error(self) -> None:
        """Test handling configuration errors."""
        handler = ErrorHandler()
        error = ConfigError("Invalid configuration")
        context = {"component": "config_loader", "file": "config.json"}

        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.ABORT
        assert handler.has_errors
        assert handler.error_count == 1

    def test_handle_network_error_retry(self) -> None:
        """Test handling network errors with retry strategy."""
        handler = ErrorHandler()
        error = ConnectionError("Connection refused")
        context = {"component": "claude_executor", "attempt": 1}

        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.RETRY

        # Test max retries
        context["attempt"] = 3
        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.ABORT

    def test_handle_timeout_error(self) -> None:
        """Test handling timeout errors."""
        handler = ErrorHandler()
        error = TimeoutError("Request timeout")
        context = {"component": "claude_executor", "attempt": 1}

        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.RETRY

    def test_handle_prompt_error(self) -> None:
        """Test handling prompt errors."""
        handler = ErrorHandler()
        error = PromptError("Invalid prompt format")
        context = {"component": "prompt_manager", "prompt_id": 1}

        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.SKIP

    def test_handle_execution_error_rate_limit(self) -> None:
        """Test handling rate limit errors."""
        handler = ErrorHandler()
        error = ExecutionError("Rate limit exceeded")
        context = {"component": "claude_executor"}

        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.RETRY

    def test_handle_execution_error_blocked(self) -> None:
        """Test handling blocked execution errors."""
        handler = ErrorHandler()
        error = ExecutionError("Claude blocked interaction")
        context = {"component": "claude_executor"}

        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.ABORT

    def test_handle_notification_error(self) -> None:
        """Test handling notification errors."""
        handler = ErrorHandler()
        error = NotificationError("WhatsApp send failed")
        context = {"component": "notification_service"}

        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.CONTINUE

    def test_handle_unknown_error(self) -> None:
        """Test handling unknown errors."""
        handler = ErrorHandler()
        error = ValueError("Unexpected error")
        context = {"component": "unknown"}

        strategy = handler.handle_execution_error(error, context)
        assert strategy == ErrorStrategy.ABORT

    def test_should_retry_logic(self) -> None:
        """Test retry decision logic."""
        handler = ErrorHandler()

        # Retriable errors
        assert handler.should_retry(ConnectionError(), 1)
        assert handler.should_retry(TimeoutError(), 2)
        assert handler.should_retry(ConnectionResetError(), 1)
        assert handler.should_retry(BrokenPipeError(), 1)

        # Max retries exceeded
        assert not handler.should_retry(ConnectionError(), 3)
        assert not handler.should_retry(TimeoutError(), 4)

        # Non-retriable errors
        assert not handler.should_retry(ValueError(), 1)
        assert not handler.should_retry(TypeError(), 1)

    def test_should_retry_with_messages(self) -> None:
        """Test retry logic based on error messages."""
        handler = ErrorHandler()

        # Retriable messages
        assert handler.should_retry(Exception("Connection timeout"), 1)
        assert handler.should_retry(Exception("Network error"), 1)
        assert handler.should_retry(Exception("Rate limit exceeded"), 1)
        assert handler.should_retry(Exception("Service temporarily unavailable"), 1)

        # Non-retriable messages
        assert not handler.should_retry(Exception("Invalid input"), 1)
        assert not handler.should_retry(Exception("Authentication failed"), 1)

    def test_calculate_retry_delay(self) -> None:
        """Test exponential backoff calculation."""
        handler = ErrorHandler()

        # Test exponential increase
        delay1 = handler.calculate_retry_delay(1)
        delay2 = handler.calculate_retry_delay(2)
        delay3 = handler.calculate_retry_delay(3)

        assert delay1 >= handler.BASE_RETRY_DELAY
        assert delay2 > delay1
        assert delay3 > delay2

        # Test max delay cap
        delay_max = handler.calculate_retry_delay(10)
        assert delay_max <= handler.MAX_RETRY_DELAY

    def test_error_logging(self, caplog: Any) -> None:
        """Test error logging functionality."""
        handler = ErrorHandler()

        # Test CCPM error logging
        ccpm_error = ConfigError("Test config error")
        handler.log_error(ccpm_error, "test_component")
        assert "CCPM Error in test_component" in caplog.text
        assert "Test config error" in caplog.text

        # Test general error logging
        general_error = ValueError("Test value error")
        handler.log_error(general_error, "another_component")
        assert "Unexpected error in another_component" in caplog.text

    def test_error_report_generation(self) -> None:
        """Test error report generation."""
        handler = ErrorHandler()

        # Generate some errors
        errors = [
            (ConfigError("Config error"), {"component": "config"}),
            (PromptError("Prompt error"), {"component": "prompt"}),
            (ExecutionError("Exec error"), {"component": "executor"}),
        ]

        for error, context in errors:
            handler.handle_execution_error(error, context)

        # Get report
        report = handler.create_error_report()

        assert report["total_errors"] == 3
        assert len(report["error_history"]) == 3
        assert "ConfigError" in report["error_types"]
        assert "PromptError" in report["error_types"]
        assert "ExecutionError" in report["error_types"]
        assert "config" in report["components_affected"]
        assert "prompt" in report["components_affected"]
        assert "executor" in report["components_affected"]

    def test_error_history_limit(self) -> None:
        """Test that error history is limited to prevent memory issues."""
        handler = ErrorHandler()

        # Generate more than 100 errors
        for i in range(150):
            error = ValueError(f"Error {i}")
            context = {"component": f"component_{i}"}
            handler.handle_execution_error(error, context)

        # Check history is limited
        report = handler.create_error_report()
        assert len(handler._error_history) <= 100
        assert handler.error_count == 150  # Total count preserved

    def test_reset_handler(self) -> None:
        """Test resetting error handler state."""
        handler = ErrorHandler()

        # Generate some errors
        handler.handle_execution_error(ValueError("Test"), {"component": "test"})
        assert handler.has_errors
        assert handler.error_count == 1

        # Reset
        handler.reset()
        assert not handler.has_errors
        assert handler.error_count == 0
        assert len(handler._error_history) == 0

    def test_error_type_counts(self) -> None:
        """Test error type counting."""
        handler = ErrorHandler()

        # Generate various error types
        handler.handle_execution_error(ConfigError("1"), {"component": "test"})
        handler.handle_execution_error(ConfigError("2"), {"component": "test"})
        handler.handle_execution_error(PromptError("1"), {"component": "test"})

        counts = handler._get_error_type_counts()
        assert counts["ConfigError"] == 2
        assert counts["PromptError"] == 1

    def test_component_counts(self) -> None:
        """Test component error counting."""
        handler = ErrorHandler()

        # Generate errors from different components
        handler.handle_execution_error(ValueError("1"), {"component": "comp1"})
        handler.handle_execution_error(ValueError("2"), {"component": "comp1"})
        handler.handle_execution_error(ValueError("3"), {"component": "comp2"})

        counts = handler._get_component_counts()
        assert counts["comp1"] == 2
        assert counts["comp2"] == 1


class TestErrorClasses:
    """Test suite for error exception classes."""

    def test_ccpm_error_hierarchy(self) -> None:
        """Test CCPM error class hierarchy."""
        base_error = CCPMError("Base error")
        assert isinstance(base_error, Exception)

        config_error = ConfigError("Config error")
        assert isinstance(config_error, CCPMError)

        prompt_error = PromptError("Prompt error")
        assert isinstance(prompt_error, CCPMError)

        exec_error = ExecutionError("Exec error")
        assert isinstance(exec_error, CCPMError)

        notif_error = NotificationError("Notif error")
        assert isinstance(notif_error, CCPMError)

    def test_error_messages(self) -> None:
        """Test error message preservation."""
        message = "Test error message"
        errors = [
            CCPMError(message),
            ConfigError(message),
            PromptError(message),
            ExecutionError(message),
            NotificationError(message),
        ]

        for error in errors:
            assert str(error) == message

    def test_error_catching(self) -> None:
        """Test catching errors in hierarchy."""

        def raise_config_error() -> None:
            raise ConfigError("Config problem")

        # Can catch as specific type
        with pytest.raises(ConfigError):
            raise_config_error()

        # Can catch as base type
        with pytest.raises(CCPMError):
            raise_config_error()

        # Can catch as Exception
        with pytest.raises(Exception):
            raise_config_error()


class TestErrorStrategy:
    """Test suite for ErrorStrategy enum."""

    def test_strategy_values(self) -> None:
        """Test ErrorStrategy enum values."""
        assert ErrorStrategy.RETRY.value == "retry"
        assert ErrorStrategy.ABORT.value == "abort"
        assert ErrorStrategy.CONTINUE.value == "continue"
        assert ErrorStrategy.SKIP.value == "skip"

    def test_strategy_comparison(self) -> None:
        """Test ErrorStrategy comparison."""
        assert ErrorStrategy.RETRY == ErrorStrategy.RETRY
        assert ErrorStrategy.RETRY != ErrorStrategy.ABORT
        assert ErrorStrategy.CONTINUE != ErrorStrategy.SKIP