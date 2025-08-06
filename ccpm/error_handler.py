"""Centralized error handling for CCPM."""

import logging
import traceback
from enum import Enum
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class ErrorStrategy(Enum):
    """Strategy for handling errors."""

    RETRY = "retry"
    ABORT = "abort"
    CONTINUE = "continue"
    SKIP = "skip"


class CCPMError(Exception):
    """Base exception for all CCPM errors."""

    pass


class ConfigError(CCPMError):
    """Configuration related errors."""

    pass


class PromptError(CCPMError):
    """Prompt processing related errors."""

    pass


class ExecutionError(CCPMError):
    """Claude execution related errors."""

    pass


class NotificationError(CCPMError):
    """WhatsApp notification related errors."""

    pass


class ErrorHandler:
    """Centralized error handling, recovery strategies, and logging coordination."""

    # Retry configuration
    MAX_RETRIES = 3
    BASE_RETRY_DELAY = 1.0  # seconds
    MAX_RETRY_DELAY = 30.0  # seconds

    def __init__(self) -> None:
        """Initialize the error handler."""
        self._error_count = 0
        self._error_history: list[Dict[str, Any]] = []

    def handle_execution_error(self, error: Exception, context: Dict[str, Any]) -> ErrorStrategy:
        """
        Determine how to handle an execution error.

        Args:
            error: The exception that occurred
            context: Additional context about the error (component, prompt_id, etc.)

        Returns:
            ErrorStrategy indicating how to proceed
        """
        self._error_count += 1
        self._record_error(error, context)

        # Log the error with context
        self.log_error(error, context.get("component", "unknown"))

        # Determine strategy based on error type
        if isinstance(error, (ConnectionError, TimeoutError)):
            # Network errors - retry with backoff
            attempt = context.get("attempt", 1)
            if self.should_retry(error, attempt):
                return ErrorStrategy.RETRY
            else:
                return ErrorStrategy.ABORT

        elif isinstance(error, ConfigError):
            # Configuration errors - cannot recover
            return ErrorStrategy.ABORT

        elif isinstance(error, PromptError):
            # Prompt errors - skip this prompt
            return ErrorStrategy.SKIP

        elif isinstance(error, ExecutionError):
            # Claude execution errors - check if retriable
            if "rate_limit" in str(error).lower():
                return ErrorStrategy.RETRY
            elif "blocked" in str(error).lower():
                return ErrorStrategy.ABORT
            else:
                return ErrorStrategy.SKIP

        elif isinstance(error, NotificationError):
            # Notification errors - continue without notifications
            logger.warning("Notification failed, continuing without WhatsApp alerts")
            return ErrorStrategy.CONTINUE

        else:
            # Unknown errors - log and abort
            logger.error(f"Unknown error type: {type(error).__name__}")
            return ErrorStrategy.ABORT

    def should_retry(self, error: Exception, attempt: int) -> bool:
        """
        Determine if an operation should be retried.

        Args:
            error: The exception that occurred
            attempt: Current attempt number (1-based)

        Returns:
            True if should retry, False otherwise
        """
        if attempt >= self.MAX_RETRIES:
            logger.warning(f"Max retries ({self.MAX_RETRIES}) exceeded for {type(error).__name__}")
            return False

        # Retry for transient errors
        retriable_errors = (
            ConnectionError,
            TimeoutError,
            ConnectionResetError,
            BrokenPipeError,
        )

        if isinstance(error, retriable_errors):
            logger.info(f"Retriable error detected: {type(error).__name__}, attempt {attempt}")
            return True

        # Check for specific error messages
        error_msg = str(error).lower()
        retriable_messages = [
            "connection",
            "timeout",
            "network",
            "rate limit",
            "temporarily",
            "unavailable",
        ]

        if any(msg in error_msg for msg in retriable_messages):
            logger.info(f"Retriable error message detected: {error_msg[:100]}")
            return True

        return False

    def calculate_retry_delay(self, attempt: int) -> float:
        """
        Calculate exponential backoff delay for retries.

        Args:
            attempt: Current attempt number (1-based)

        Returns:
            Delay in seconds before next retry
        """
        # Exponential backoff with jitter
        import random

        base_delay = self.BASE_RETRY_DELAY * (2 ** (attempt - 1))
        jitter = random.uniform(0, 1)
        delay = min(base_delay + jitter, self.MAX_RETRY_DELAY)

        logger.debug(f"Calculated retry delay: {delay:.2f}s for attempt {attempt}")
        return delay

    def log_error(self, error: Exception, component: str) -> None:
        """
        Log an error with structured formatting.

        Args:
            error: The exception to log
            component: Component where error occurred
        """
        error_type = type(error).__name__
        error_msg = str(error)

        # Create structured log entry
        log_data = {
            "component": component,
            "error_type": error_type,
            "error_message": error_msg,
            "error_count": self._error_count,
        }

        # Log at appropriate level
        if isinstance(error, CCPMError):
            logger.error(f"CCPM Error in {component}: {error_msg}", extra=log_data)
        else:
            logger.exception(f"Unexpected error in {component}: {error_msg}", extra=log_data)

    def create_error_report(self) -> Dict[str, Any]:
        """
        Generate a summary report of all errors.

        Returns:
            Dictionary containing error statistics and details
        """
        report = {
            "total_errors": self._error_count,
            "error_history": self._error_history[-10:],  # Last 10 errors
            "error_types": self._get_error_type_counts(),
            "components_affected": self._get_component_counts(),
        }

        logger.info(f"Error report generated: {self._error_count} total errors")
        return report

    def _record_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """
        Record error in history for reporting.

        Args:
            error: The exception that occurred
            context: Additional context about the error
        """
        import datetime

        error_record = {
            "timestamp": datetime.datetime.now().isoformat(),
            "type": type(error).__name__,
            "message": str(error),
            "component": context.get("component", "unknown"),
            "context": context,
            "traceback": traceback.format_exc() if logger.isEnabledFor(logging.DEBUG) else None,
        }

        self._error_history.append(error_record)

        # Keep history limited to prevent memory issues
        if len(self._error_history) > 100:
            self._error_history = self._error_history[-100:]

    def _get_error_type_counts(self) -> Dict[str, int]:
        """Get count of errors by type."""
        counts: Dict[str, int] = {}
        for error in self._error_history:
            error_type = error["type"]
            counts[error_type] = counts.get(error_type, 0) + 1
        return counts

    def _get_component_counts(self) -> Dict[str, int]:
        """Get count of errors by component."""
        counts: Dict[str, int] = {}
        for error in self._error_history:
            component = error["component"]
            counts[component] = counts.get(component, 0) + 1
        return counts

    def reset(self) -> None:
        """Reset error handler state."""
        self._error_count = 0
        self._error_history = []
        logger.info("Error handler state reset")

    @property
    def has_errors(self) -> bool:
        """Check if any errors have been recorded."""
        return self._error_count > 0

    @property
    def error_count(self) -> int:
        """Get total error count."""
        return self._error_count