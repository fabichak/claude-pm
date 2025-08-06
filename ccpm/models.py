"""Data models for CCPM."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional


class PromptStatus(Enum):
    """Status of a prompt execution."""

    PENDING = "pending"
    EXECUTING = "executing"
    COMPLETED = "completed"
    BLOCKED = "blocked"


class ResponseType(Enum):
    """Type of response from Claude."""

    SUCCESS = "success"
    BLOCKED = "blocked"
    ERROR = "error"


class DeliveryStatus(Enum):
    """Status of notification delivery."""

    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class NotificationType(Enum):
    """Type of notification."""

    BLOCKED = "blocked"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class Prompt:
    """Represents an individual prompt to be executed through Claude Code."""

    content: str
    index: int
    status: PromptStatus = PromptStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    executed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def __str__(self) -> str:
        """String representation of the prompt."""
        preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"Prompt #{self.index}: {preview} [{self.status.value}]"

    def __repr__(self) -> str:
        """Developer representation of the prompt."""
        return (
            f"Prompt(index={self.index}, status={self.status.value}, "
            f"content_length={len(self.content)})"
        )


@dataclass
class PromptBatch:
    """Represents a collection of prompts from a single file execution session."""

    file_path: Path
    total_prompts: int
    session_id: str
    config: "Configuration"  # Forward reference to avoid circular import
    completed_prompts: int = 0
    started_at: datetime = field(default_factory=datetime.now)

    def __str__(self) -> str:
        """String representation of the batch."""
        return (
            f"PromptBatch {self.session_id}: {self.completed_prompts}/{self.total_prompts} "
            f"from {self.file_path.name}"
        )

    def __repr__(self) -> str:
        """Developer representation of the batch."""
        return (
            f"PromptBatch(session_id={self.session_id}, "
            f"progress={self.completed_prompts}/{self.total_prompts}, "
            f"file={self.file_path.name})"
        )

    @property
    def is_complete(self) -> bool:
        """Check if all prompts in the batch are completed."""
        return self.completed_prompts >= self.total_prompts

    @property
    def progress_percentage(self) -> float:
        """Calculate completion percentage."""
        if self.total_prompts == 0:
            return 100.0
        return (self.completed_prompts / self.total_prompts) * 100


@dataclass
class ExecutionResult:
    """Captures the outcome of a single prompt execution."""

    prompt_id: int
    response_type: ResponseType
    execution_time: float
    response_content: Optional[str] = None
    error_message: Optional[str] = None
    retry_count: int = 0

    def __str__(self) -> str:
        """String representation of the result."""
        status = self.response_type.value
        if self.error_message:
            return f"ExecutionResult #{self.prompt_id}: {status} - {self.error_message}"
        return f"ExecutionResult #{self.prompt_id}: {status} ({self.execution_time:.2f}s)"

    def __repr__(self) -> str:
        """Developer representation of the result."""
        return (
            f"ExecutionResult(prompt_id={self.prompt_id}, "
            f"type={self.response_type.value}, "
            f"time={self.execution_time:.2f}s, retries={self.retry_count})"
        )

    @property
    def is_success(self) -> bool:
        """Check if execution was successful."""
        return self.response_type == ResponseType.SUCCESS

    @property
    def is_blocked(self) -> bool:
        """Check if execution was blocked."""
        return self.response_type == ResponseType.BLOCKED

    @property
    def is_error(self) -> bool:
        """Check if execution resulted in error."""
        return self.response_type == ResponseType.ERROR


@dataclass
class Notification:
    """Represents a WhatsApp notification to be sent."""

    recipient: str
    message: str
    type: NotificationType
    batch_id: str
    delivery_status: DeliveryStatus = DeliveryStatus.PENDING
    sent_at: Optional[datetime] = None
    retry_attempts: int = 0

    def __str__(self) -> str:
        """String representation of the notification."""
        preview = self.message[:50] + "..." if len(self.message) > 50 else self.message
        return f"Notification to {self.recipient}: {preview} [{self.delivery_status.value}]"

    def __repr__(self) -> str:
        """Developer representation of the notification."""
        return (
            f"Notification(type={self.type.value}, "
            f"status={self.delivery_status.value}, "
            f"retries={self.retry_attempts})"
        )

    @property
    def is_sent(self) -> bool:
        """Check if notification was sent."""
        return self.delivery_status == DeliveryStatus.SENT

    @property
    def is_failed(self) -> bool:
        """Check if notification failed."""
        return self.delivery_status == DeliveryStatus.FAILED

    def mark_sent(self) -> None:
        """Mark notification as sent."""
        self.delivery_status = DeliveryStatus.SENT
        self.sent_at = datetime.now()

    def mark_failed(self) -> None:
        """Mark notification as failed."""
        self.delivery_status = DeliveryStatus.FAILED
        self.retry_attempts += 1


@dataclass
class FileState:
    """Tracks the state of the prompts file for atomic operations and recovery."""

    file_path: Path
    last_modified: datetime
    checksum: str
    line_count: int
    backup_path: Optional[Path] = None
    temp_path: Optional[Path] = None

    def __str__(self) -> str:
        """String representation of the file state."""
        return (
            f"FileState for {self.file_path.name}: "
            f"{self.line_count} lines, checksum={self.checksum[:8]}..."
        )

    def __repr__(self) -> str:
        """Developer representation of the file state."""
        return (
            f"FileState(file={self.file_path.name}, "
            f"lines={self.line_count}, "
            f"modified={self.last_modified.isoformat()})"
        )

    @property
    def has_backup(self) -> bool:
        """Check if backup exists."""
        return self.backup_path is not None and self.backup_path.exists()

    @property
    def has_temp(self) -> bool:
        """Check if temporary file exists."""
        return self.temp_path is not None and self.temp_path.exists()

    def cleanup_temp(self) -> None:
        """Remove temporary file if it exists."""
        if self.has_temp and self.temp_path:
            try:
                self.temp_path.unlink()
                self.temp_path = None
            except FileNotFoundError:
                pass  # Already deleted

    def cleanup_backup(self) -> None:
        """Remove backup file if it exists."""
        if self.has_backup and self.backup_path:
            try:
                self.backup_path.unlink()
                self.backup_path = None
            except FileNotFoundError:
                pass  # Already deleted


# Import Configuration here to avoid circular import issues
from ccpm.config import Configuration  # noqa: E402

# Update the forward reference in PromptBatch
PromptBatch.__annotations__["config"] = Configuration