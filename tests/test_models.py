"""Tests for data models."""

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from freezegun import freeze_time

from ccpm.config import Configuration
from ccpm.models import (
    DeliveryStatus,
    ExecutionResult,
    FileState,
    Notification,
    NotificationType,
    Prompt,
    PromptBatch,
    PromptStatus,
    ResponseType,
)


class TestPrompt:
    """Test suite for Prompt model."""

    def test_prompt_creation(self) -> None:
        """Test creating a Prompt with default values."""
        prompt = Prompt(content="Test prompt", index=0)

        assert prompt.content == "Test prompt"
        assert prompt.index == 0
        assert prompt.status == PromptStatus.PENDING
        assert prompt.executed_at is None
        assert prompt.completed_at is None
        assert isinstance(prompt.created_at, datetime)

    def test_prompt_with_status(self) -> None:
        """Test creating a Prompt with specific status."""
        prompt = Prompt(
            content="Test", index=1, status=PromptStatus.EXECUTING
        )
        assert prompt.status == PromptStatus.EXECUTING

    @freeze_time("2024-01-15 10:30:00")
    def test_prompt_timestamps(self) -> None:
        """Test Prompt timestamp fields."""
        now = datetime(2024, 1, 15, 10, 30, 0)
        prompt = Prompt(content="Test", index=0)
        assert prompt.created_at == now

        prompt.executed_at = now + timedelta(seconds=10)
        prompt.completed_at = now + timedelta(seconds=20)
        assert prompt.executed_at == now + timedelta(seconds=10)
        assert prompt.completed_at == now + timedelta(seconds=20)

    def test_prompt_str(self) -> None:
        """Test string representation of Prompt."""
        prompt = Prompt(content="Short prompt", index=1)
        result = str(prompt)
        assert "Prompt #1" in result
        assert "Short prompt" in result
        assert "[pending]" in result

        # Test long content truncation
        long_content = "a" * 100
        prompt = Prompt(content=long_content, index=2)
        result = str(prompt)
        assert "..." in result
        assert len(result) < 100

    def test_prompt_repr(self) -> None:
        """Test developer representation of Prompt."""
        prompt = Prompt(content="Test content", index=3)
        result = repr(prompt)
        assert "Prompt(" in result
        assert "index=3" in result
        assert "status=pending" in result
        assert "content_length=12" in result


class TestPromptBatch:
    """Test suite for PromptBatch model."""

    @pytest.fixture
    def sample_config(self) -> Configuration:
        """Create a sample configuration."""
        return Configuration(
            project="TestProject",
            pre_text="pre",
            post_text="post",
            phone="+1234567890",
            block_message="blocked",
            finished_message="done",
            config_path=Path("/test/config.json"),
        )

    def test_batch_creation(self, sample_config: Configuration) -> None:
        """Test creating a PromptBatch."""
        batch = PromptBatch(
            file_path=Path("/test/prompts.txt"),
            total_prompts=5,
            session_id="session123",
            config=sample_config,
        )

        assert batch.file_path == Path("/test/prompts.txt")
        assert batch.total_prompts == 5
        assert batch.session_id == "session123"
        assert batch.completed_prompts == 0
        assert isinstance(batch.started_at, datetime)

    def test_batch_is_complete(self, sample_config: Configuration) -> None:
        """Test is_complete property."""
        batch = PromptBatch(
            file_path=Path("/test/prompts.txt"),
            total_prompts=3,
            session_id="session123",
            config=sample_config,
        )

        assert not batch.is_complete

        batch.completed_prompts = 2
        assert not batch.is_complete

        batch.completed_prompts = 3
        assert batch.is_complete

        batch.completed_prompts = 4
        assert batch.is_complete  # Over-completion still counts as complete

    def test_batch_progress_percentage(self, sample_config: Configuration) -> None:
        """Test progress_percentage property."""
        batch = PromptBatch(
            file_path=Path("/test/prompts.txt"),
            total_prompts=4,
            session_id="session123",
            config=sample_config,
        )

        assert batch.progress_percentage == 0.0

        batch.completed_prompts = 1
        assert batch.progress_percentage == 25.0

        batch.completed_prompts = 2
        assert batch.progress_percentage == 50.0

        batch.completed_prompts = 4
        assert batch.progress_percentage == 100.0

        # Test zero total prompts
        batch.total_prompts = 0
        assert batch.progress_percentage == 100.0

    def test_batch_str(self, sample_config: Configuration) -> None:
        """Test string representation of PromptBatch."""
        batch = PromptBatch(
            file_path=Path("/test/prompts.txt"),
            total_prompts=10,
            session_id="session123",
            config=sample_config,
            completed_prompts=3,
        )
        result = str(batch)
        assert "PromptBatch session123" in result
        assert "3/10" in result
        assert "prompts.txt" in result

    def test_batch_repr(self, sample_config: Configuration) -> None:
        """Test developer representation of PromptBatch."""
        batch = PromptBatch(
            file_path=Path("/test/prompts.txt"),
            total_prompts=10,
            session_id="session123",
            config=sample_config,
            completed_prompts=3,
        )
        result = repr(batch)
        assert "PromptBatch(" in result
        assert "session_id=session123" in result
        assert "progress=3/10" in result


class TestExecutionResult:
    """Test suite for ExecutionResult model."""

    def test_result_creation(self) -> None:
        """Test creating an ExecutionResult."""
        result = ExecutionResult(
            prompt_id=1,
            response_type=ResponseType.SUCCESS,
            execution_time=2.5,
        )

        assert result.prompt_id == 1
        assert result.response_type == ResponseType.SUCCESS
        assert result.execution_time == 2.5
        assert result.response_content is None
        assert result.error_message is None
        assert result.retry_count == 0

    def test_result_with_error(self) -> None:
        """Test ExecutionResult with error."""
        result = ExecutionResult(
            prompt_id=2,
            response_type=ResponseType.ERROR,
            execution_time=0.5,
            error_message="Network timeout",
            retry_count=3,
        )

        assert result.response_type == ResponseType.ERROR
        assert result.error_message == "Network timeout"
        assert result.retry_count == 3

    def test_result_properties(self) -> None:
        """Test ExecutionResult properties."""
        # Success case
        result = ExecutionResult(
            prompt_id=1, response_type=ResponseType.SUCCESS, execution_time=1.0
        )
        assert result.is_success
        assert not result.is_blocked
        assert not result.is_error

        # Blocked case
        result = ExecutionResult(
            prompt_id=2, response_type=ResponseType.BLOCKED, execution_time=1.0
        )
        assert not result.is_success
        assert result.is_blocked
        assert not result.is_error

        # Error case
        result = ExecutionResult(
            prompt_id=3, response_type=ResponseType.ERROR, execution_time=1.0
        )
        assert not result.is_success
        assert not result.is_blocked
        assert result.is_error

    def test_result_str(self) -> None:
        """Test string representation of ExecutionResult."""
        # Success case
        result = ExecutionResult(
            prompt_id=1, response_type=ResponseType.SUCCESS, execution_time=2.345
        )
        str_result = str(result)
        assert "ExecutionResult #1" in str_result
        assert "success" in str_result
        assert "2.35s" in str_result  # Rounded to 2 decimal places

        # Error case with message
        result = ExecutionResult(
            prompt_id=2,
            response_type=ResponseType.ERROR,
            execution_time=0.5,
            error_message="Connection failed",
        )
        str_result = str(result)
        assert "error" in str_result
        assert "Connection failed" in str_result

    def test_result_repr(self) -> None:
        """Test developer representation of ExecutionResult."""
        result = ExecutionResult(
            prompt_id=1,
            response_type=ResponseType.SUCCESS,
            execution_time=2.345,
            retry_count=2,
        )
        repr_result = repr(result)
        assert "ExecutionResult(" in repr_result
        assert "prompt_id=1" in repr_result
        assert "type=success" in repr_result
        assert "time=2.35s" in repr_result
        assert "retries=2" in repr_result


class TestNotification:
    """Test suite for Notification model."""

    def test_notification_creation(self) -> None:
        """Test creating a Notification."""
        notification = Notification(
            recipient="+1234567890",
            message="Test message",
            type=NotificationType.BLOCKED,
            batch_id="batch123",
        )

        assert notification.recipient == "+1234567890"
        assert notification.message == "Test message"
        assert notification.type == NotificationType.BLOCKED
        assert notification.batch_id == "batch123"
        assert notification.delivery_status == DeliveryStatus.PENDING
        assert notification.sent_at is None
        assert notification.retry_attempts == 0

    def test_notification_properties(self) -> None:
        """Test Notification properties."""
        notification = Notification(
            recipient="+1234567890",
            message="Test",
            type=NotificationType.COMPLETED,
            batch_id="batch123",
        )

        # Initial state
        assert not notification.is_sent
        assert not notification.is_failed

        # Mark as sent
        notification.mark_sent()
        assert notification.is_sent
        assert not notification.is_failed
        assert notification.sent_at is not None

        # Mark as failed
        notification = Notification(
            recipient="+1234567890",
            message="Test",
            type=NotificationType.ERROR,
            batch_id="batch123",
        )
        notification.mark_failed()
        assert not notification.is_sent
        assert notification.is_failed
        assert notification.retry_attempts == 1

        # Mark failed again
        notification.mark_failed()
        assert notification.retry_attempts == 2

    @freeze_time("2024-01-15 10:30:00")
    def test_notification_mark_sent_timestamp(self) -> None:
        """Test that mark_sent sets the timestamp."""
        notification = Notification(
            recipient="+1234567890",
            message="Test",
            type=NotificationType.COMPLETED,
            batch_id="batch123",
        )

        notification.mark_sent()
        assert notification.sent_at == datetime(2024, 1, 15, 10, 30, 0)

    def test_notification_str(self) -> None:
        """Test string representation of Notification."""
        notification = Notification(
            recipient="+1234567890",
            message="Short message",
            type=NotificationType.BLOCKED,
            batch_id="batch123",
        )
        result = str(notification)
        assert "+1234567890" in result
        assert "Short message" in result
        assert "[pending]" in result

        # Test long message truncation
        long_message = "a" * 100
        notification = Notification(
            recipient="+1234567890",
            message=long_message,
            type=NotificationType.BLOCKED,
            batch_id="batch123",
        )
        result = str(notification)
        assert "..." in result

    def test_notification_repr(self) -> None:
        """Test developer representation of Notification."""
        notification = Notification(
            recipient="+1234567890",
            message="Test",
            type=NotificationType.BLOCKED,
            batch_id="batch123",
            retry_attempts=2,
        )
        result = repr(notification)
        assert "Notification(" in result
        assert "type=blocked" in result
        assert "status=pending" in result
        assert "retries=2" in result


class TestFileState:
    """Test suite for FileState model."""

    @freeze_time("2024-01-15 10:30:00")
    def test_filestate_creation(self) -> None:
        """Test creating a FileState."""
        now = datetime(2024, 1, 15, 10, 30, 0)
        state = FileState(
            file_path=Path("/test/prompts.txt"),
            last_modified=now,
            checksum="abc123def456",
            line_count=10,
        )

        assert state.file_path == Path("/test/prompts.txt")
        assert state.last_modified == now
        assert state.checksum == "abc123def456"
        assert state.line_count == 10
        assert state.backup_path is None
        assert state.temp_path is None

    def test_filestate_with_paths(self, tmp_dir: Path) -> None:
        """Test FileState with backup and temp paths."""
        # Create actual files
        backup_path = tmp_dir / "backup.txt"
        temp_path = tmp_dir / "temp.txt"
        backup_path.touch()
        temp_path.touch()

        state = FileState(
            file_path=tmp_dir / "prompts.txt",
            last_modified=datetime.now(),
            checksum="abc123",
            line_count=5,
            backup_path=backup_path,
            temp_path=temp_path,
        )

        assert state.has_backup
        assert state.has_temp

        # Cleanup temp
        state.cleanup_temp()
        assert not state.has_temp
        assert not temp_path.exists()

        # Cleanup backup
        state.cleanup_backup()
        assert not state.has_backup
        assert not backup_path.exists()

    def test_filestate_cleanup_missing_files(self) -> None:
        """Test cleanup methods when files don't exist."""
        state = FileState(
            file_path=Path("/test/prompts.txt"),
            last_modified=datetime.now(),
            checksum="abc123",
            line_count=5,
            backup_path=Path("/nonexistent/backup.txt"),
            temp_path=Path("/nonexistent/temp.txt"),
        )

        # Should not raise errors
        state.cleanup_temp()
        state.cleanup_backup()

    def test_filestate_str(self) -> None:
        """Test string representation of FileState."""
        state = FileState(
            file_path=Path("/test/prompts.txt"),
            last_modified=datetime.now(),
            checksum="abc123def456789",
            line_count=10,
        )
        result = str(state)
        assert "prompts.txt" in result
        assert "10 lines" in result
        assert "abc123de..." in result

    def test_filestate_repr(self) -> None:
        """Test developer representation of FileState."""
        now = datetime(2024, 1, 15, 10, 30, 0)
        state = FileState(
            file_path=Path("/test/prompts.txt"),
            last_modified=now,
            checksum="abc123",
            line_count=10,
        )
        result = repr(state)
        assert "FileState(" in result
        assert "file=prompts.txt" in result
        assert "lines=10" in result
        assert "2024-01-15" in result


class TestEnums:
    """Test suite for enum types."""

    def test_prompt_status_values(self) -> None:
        """Test PromptStatus enum values."""
        assert PromptStatus.PENDING.value == "pending"
        assert PromptStatus.EXECUTING.value == "executing"
        assert PromptStatus.COMPLETED.value == "completed"
        assert PromptStatus.BLOCKED.value == "blocked"

    def test_response_type_values(self) -> None:
        """Test ResponseType enum values."""
        assert ResponseType.SUCCESS.value == "success"
        assert ResponseType.BLOCKED.value == "blocked"
        assert ResponseType.ERROR.value == "error"

    def test_delivery_status_values(self) -> None:
        """Test DeliveryStatus enum values."""
        assert DeliveryStatus.PENDING.value == "pending"
        assert DeliveryStatus.SENT.value == "sent"
        assert DeliveryStatus.FAILED.value == "failed"

    def test_notification_type_values(self) -> None:
        """Test NotificationType enum values."""
        assert NotificationType.BLOCKED.value == "blocked"
        assert NotificationType.COMPLETED.value == "completed"
        assert NotificationType.ERROR.value == "error"