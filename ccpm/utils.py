"""Utility functions for CCPM."""

import hashlib
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def setup_logging(
    log_level: int = logging.INFO,
    log_file: Optional[Path] = None,
    correlation_id: Optional[str] = None,
) -> None:
    """
    Configure logging for the application.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file
        correlation_id: Optional correlation ID for this session
    """
    # Create formatter with correlation ID if provided
    if correlation_id:
        log_format = f"%(asctime)s - [{correlation_id}] - %(name)s - %(levelname)s - %(message)s"
    else:
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Configure handlers
    handlers = []

    # Console handler (stderr)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(logging.Formatter(log_format))
    handlers.append(console_handler)

    # File handler if specified
    if log_file:
        try:
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setLevel(log_level)
            file_handler.setFormatter(logging.Formatter(log_format))
            handlers.append(file_handler)
        except Exception as e:
            logger.warning(f"Failed to create log file handler: {e}")

    # Configure root logger
    logging.basicConfig(
        level=log_level,
        handlers=handlers,
        force=True,  # Override any existing configuration
    )

    # Set third-party loggers to WARNING to reduce noise
    for lib in ["urllib3", "httpx", "asyncio"]:
        logging.getLogger(lib).setLevel(logging.WARNING)

    logger.info(f"Logging configured at {logging.getLevelName(log_level)} level")
    if log_file:
        logger.info(f"Logging to file: {log_file}")


def generate_session_id() -> str:
    """
    Generate a unique session ID for tracking.

    Returns:
        Session ID in format: session_{timestamp}_{random}
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    random_part = str(uuid.uuid4())[:8]
    session_id = f"session_{timestamp}_{random_part}"
    logger.debug(f"Generated session ID: {session_id}")
    return session_id


def calculate_checksum(file_path: Path) -> str:
    """
    Calculate SHA256 checksum of a file.

    Args:
        file_path: Path to the file

    Returns:
        Hexadecimal checksum string

    Raises:
        FileNotFoundError: If file doesn't exist
        IOError: If file cannot be read
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            # Read in chunks to handle large files
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
    except Exception as e:
        raise IOError(f"Failed to read file {file_path}: {e}")

    checksum = sha256_hash.hexdigest()
    logger.debug(f"Calculated checksum for {file_path.name}: {checksum[:8]}...")
    return checksum


def sanitize_for_logging(text: str, max_length: int = 100) -> str:
    """
    Sanitize text for safe logging (remove sensitive data, truncate).

    Args:
        text: Text to sanitize
        max_length: Maximum length to return

    Returns:
        Sanitized text safe for logging
    """
    # Remove potential sensitive patterns
    import re

    # Patterns to redact
    patterns = [
        (r"\+\d{10,15}", "+[PHONE]"),  # Phone numbers
        (r"[A-Za-z0-9+/]{20,}={0,2}", "[APIKEY]"),  # Potential API keys
        (r"Bearer\s+[A-Za-z0-9\-._~+/]+=*", "Bearer [TOKEN]"),  # Bearer tokens
        (r"password['\"]?\s*[:=]\s*['\"]?[^'\"}\s]+", "password=[REDACTED]"),  # Passwords
    ]

    sanitized = text
    for pattern, replacement in patterns:
        sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)

    # Truncate if too long
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + "..."

    return sanitized


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.

    Args:
        seconds: Duration in seconds

    Returns:
        Formatted string (e.g., "2m 30s", "45s", "1h 15m")
    """
    if seconds < 0:
        return "0s"

    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 or not parts:
        parts.append(f"{secs}s")

    return " ".join(parts)


def ensure_directory(path: Path) -> None:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path to ensure exists

    Raises:
        OSError: If directory cannot be created
    """
    if not path.exists():
        try:
            path.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Created directory: {path}")
        except Exception as e:
            raise OSError(f"Failed to create directory {path}: {e}")
    elif not path.is_dir():
        raise OSError(f"Path exists but is not a directory: {path}")


def get_file_size_human(file_path: Path) -> str:
    """
    Get human-readable file size.

    Args:
        file_path: Path to the file

    Returns:
        Human-readable size string (e.g., "1.5 MB", "842 KB")
    """
    if not file_path.exists():
        return "0 B"

    size = file_path.stat().st_size
    units = ["B", "KB", "MB", "GB", "TB"]
    unit_index = 0

    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1

    if unit_index == 0:
        return f"{size} {units[unit_index]}"
    else:
        return f"{size:.1f} {units[unit_index]}"


def count_lines(file_path: Path) -> int:
    """
    Count number of lines in a text file.

    Args:
        file_path: Path to the text file

    Returns:
        Number of lines in the file

    Raises:
        FileNotFoundError: If file doesn't exist
        IOError: If file cannot be read
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return sum(1 for _ in f)
    except Exception as e:
        raise IOError(f"Failed to read file {file_path}: {e}")


def validate_file_size(file_path: Path, max_size_mb: float = 10.0) -> bool:
    """
    Validate that a file is within size limits.

    Args:
        file_path: Path to the file
        max_size_mb: Maximum allowed size in megabytes

    Returns:
        True if file is within limits, False otherwise
    """
    if not file_path.exists():
        return False

    size_bytes = file_path.stat().st_size
    size_mb = size_bytes / (1024 * 1024)

    if size_mb > max_size_mb:
        logger.warning(
            f"File {file_path.name} exceeds size limit: "
            f"{size_mb:.1f} MB > {max_size_mb} MB"
        )
        return False

    return True