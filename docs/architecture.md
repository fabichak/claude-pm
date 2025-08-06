# Claude Code Prompt Manager (CCPM) Architecture Document

## Document Information
- **Project Name:** Claude Code Prompt Manager (CCPM)
- **Version:** 1.0.0
- **Date:** 2025-08-06
- **Author:** Winston (Architect)
- **Status:** Approved

## Change Log

| Date | Version | Description | Author |
|------|---------|-------------|--------|
| 2025-08-06 | 1.0.0 | Initial architecture document | Winston (Architect) |

---

## 1. Introduction

This document outlines the overall project architecture for Claude Code Prompt Manager (CCPM), including backend systems, shared services, and non-UI specific concerns. Its primary goal is to serve as the guiding architectural blueprint for AI-driven development, ensuring consistency and adherence to chosen patterns and technologies.

**Relationship to Frontend Architecture:**
This is a backend-only CLI project with no user interface components. No Frontend Architecture Document is needed.

### Starter Template or Existing Project

This is a **greenfield Python CLI project** built from scratch without using starter templates. The project follows Python best practices and standard packaging conventions.

---

## 2. High Level Architecture

### Technical Summary

The Claude Code Prompt Manager (CCPM) is a command-line application built on a modular, component-based architecture. It leverages Python's async capabilities for efficient prompt processing, integrates with the claude-code SDK for AI interactions, and uses subprocess calls to mudslide for WhatsApp notifications. The system follows a pipeline pattern where prompts flow through distinct processing stages, with atomic file operations ensuring data integrity and state preservation.

### High Level Overview

1. **Architectural Style**: Modular Monolith with Component-Based Design
   - Single deployable CLI application with well-defined internal modules
   - Clear separation of concerns through distinct service components
   
2. **Repository Structure**: Monorepo
   - Single repository containing all application code, tests, and documentation
   - Simplified dependency management and versioning
   
3. **Service Architecture**: Standalone CLI Application
   - No client-server separation needed
   - Direct SDK integration with Claude Code
   - Subprocess integration with mudslide CLI
   
4. **Primary Data Flow**:
   - Input: Text file with prompts + JSON configuration
   - Processing: Sequential prompt execution with state management
   - Output: Claude responses + WhatsApp notifications
   - State: File-based persistence (prompt deletion on success)
   
5. **Key Architectural Decisions**:
   - **File-based state management**: Prompts deleted from file after successful execution for simplicity and crash recovery
   - **Synchronous prompt processing**: Sequential execution to prevent rate limiting and ensure order
   - **Component isolation**: Each component has single responsibility for testability

### High Level Project Diagram

```mermaid
graph TB
    subgraph "User Space"
        U[User] -->|executes| CLI[CLI Interface]
        PF[Prompts File] -->|reads| PM
        CF[Config File] -->|loads| CL
    end
    
    subgraph "CCPM Core"
        CLI --> MO[Main Orchestrator]
        MO --> CL[ConfigLoader]
        MO --> PM[PromptManager]
        MO --> CE[ClaudeExecutor]
        MO --> NS[NotificationService]
        
        PM -->|manages state| PF
        CE -->|pre/post text| PT[Prompt Transformer]
    end
    
    subgraph "External Services"
        CE -->|SDK calls| CC[Claude Code API]
        NS -->|subprocess| MS[Mudslide CLI]
        MS -->|sends| WA[WhatsApp]
    end
    
    CC -->|responses| CE
    CE -->|success/blocked| MO
    MO -->|triggers| NS
```

### Architectural and Design Patterns

- **Pipeline Pattern:** Sequential processing of prompts through defined stages - *Rationale:* Ensures clear data flow and makes the system easy to understand and debug
- **Repository Pattern:** PromptManager abstracts file operations - *Rationale:* Centralizes file I/O logic and enables easier testing with mock implementations
- **Adapter Pattern:** ClaudeExecutor wraps claude-code SDK - *Rationale:* Isolates external dependency and provides consistent interface for testing
- **Template Method Pattern:** Configurable pre/post text application - *Rationale:* Allows project-specific prompt customization without code changes
- **Observer Pattern (simplified):** NotificationService responds to execution events - *Rationale:* Decouples notification logic from core execution flow
- **Atomic Operations Pattern:** File writes use temp files + rename - *Rationale:* Prevents corruption during crashes or interruptions

---

## 3. Tech Stack

### Cloud Infrastructure
- **Provider:** N/A (Standalone CLI application)
- **Key Services:** Local file system only
- **Deployment Regions:** User's local machine

### Technology Stack Table

| Category | Technology | Version | Purpose | Rationale |
|----------|------------|---------|---------|-----------|
| **Language** | Python | 3.10+ | Primary development language | Specified in PRD, wide compatibility, async support |
| **Runtime** | CPython | 3.10+ | Python interpreter | Standard Python runtime, most compatible |
| **CLI Framework** | argparse | stdlib | Command-line interface | Standard library, no extra dependencies, sufficient for needs |
| **Async Library** | anyio | 4.3.0 | Async/await support | Specified in PRD, compatibility with multiple async backends |
| **SDK** | claude-code-sdk | 1.0.0 | Claude API integration | Required for Claude Code interaction (MUST PIN VERSION) |
| **WhatsApp CLI** | mudslide | external | WhatsApp messaging | Pre-installed system dependency |
| **Configuration** | json | stdlib | Config file parsing | Standard library, simple format specified in PRD |
| **Logging** | logging | stdlib | Application logging | Standard library, comprehensive features |
| **File Operations** | pathlib | stdlib | Path manipulation | Modern Python path handling |
| **Process Management** | subprocess | stdlib | Mudslide integration | Standard library for external command execution |
| **Testing Framework** | pytest | 7.4.4 | Unit and integration tests | Better test discovery, fixtures, plugins |
| **Test Coverage** | pytest-cov | 4.1.0 | Code coverage reporting | Integration with pytest |
| **Code Formatter** | black | 24.1.0 | Code formatting | Consistent style, no debates |
| **Linter** | ruff | 0.1.14 | Code quality checks | Fast, comprehensive, replaces multiple tools |
| **Type Checker** | mypy | 1.8.0 | Static type checking | Catch type errors early |
| **Package Manager** | pip | 23.3+ | Dependency management | Standard Python package manager |
| **Build Tool** | setuptools | 69.0.3 | Package building | Standard Python packaging |
| **Documentation** | Markdown | N/A | Documentation format | Simple, GitHub-compatible |

---

## 4. Data Models

### Prompt
**Purpose:** Represents an individual prompt to be executed through Claude Code

**Key Attributes:**
- `content`: str - The actual prompt text (can be multi-line)
- `index`: int - Position in the original file for ordering
- `status`: Enum[pending, executing, completed, blocked] - Current execution state
- `created_at`: datetime - When prompt was loaded
- `executed_at`: Optional[datetime] - When execution started
- `completed_at`: Optional[datetime] - When execution finished

**Relationships:**
- Belongs to a PromptBatch (1:N relationship)
- Has one ExecutionResult (1:1 relationship)

### PromptBatch
**Purpose:** Represents a collection of prompts from a single file execution session

**Key Attributes:**
- `file_path`: Path - Source file location
- `total_prompts`: int - Original count of prompts
- `completed_prompts`: int - Number of successfully executed prompts
- `session_id`: str - Unique identifier for this execution session
- `started_at`: datetime - Batch execution start time
- `config`: Configuration - Associated configuration for this batch

**Relationships:**
- Contains multiple Prompts (1:N relationship)
- Uses one Configuration (N:1 relationship)
- Produces multiple Notifications (1:N relationship)

### Configuration
**Purpose:** Stores project-specific settings for prompt execution and notifications

**Key Attributes:**
- `project`: str - Project name for identification
- `pre_text`: str - Text prepended to each prompt
- `post_text`: str - Text appended to each prompt
- `phone`: str - WhatsApp phone number for notifications
- `block_message`: str - Template for interaction-required notifications
- `finished_message`: str - Template for completion notifications
- `config_path`: Path - Location of configuration file

**Relationships:**
- Used by multiple PromptBatches (1:N relationship)
- Parameterizes NotificationTemplates (1:N relationship)

### ExecutionResult
**Purpose:** Captures the outcome of a single prompt execution

**Key Attributes:**
- `prompt_id`: int - Reference to the executed prompt
- `response_type`: Enum[success, blocked, error] - Type of response from Claude
- `response_content`: Optional[str] - Claude's response if available
- `error_message`: Optional[str] - Error details if failed
- `retry_count`: int - Number of execution attempts
- `execution_time`: float - Time taken in seconds

**Relationships:**
- Belongs to one Prompt (1:1 relationship)
- May trigger a Notification (1:1 relationship)

### Notification
**Purpose:** Represents a WhatsApp notification to be sent

**Key Attributes:**
- `recipient`: str - Phone number to send to
- `message`: str - Formatted message content
- `type`: Enum[blocked, completed, error] - Notification category
- `sent_at`: Optional[datetime] - When successfully sent
- `delivery_status`: Enum[pending, sent, failed] - Current status
- `retry_attempts`: int - Number of send attempts
- `batch_id`: str - Reference to the prompt batch

**Relationships:**
- Associated with a PromptBatch (N:1 relationship)
- May reference an ExecutionResult (1:1 relationship)

### FileState
**Purpose:** Tracks the state of the prompts file for atomic operations and recovery

**Key Attributes:**
- `file_path`: Path - Original file location
- `backup_path`: Optional[Path] - Backup file location if created
- `temp_path`: Optional[Path] - Temporary file during writes
- `last_modified`: datetime - Last modification timestamp
- `checksum`: str - File integrity hash
- `line_count`: int - Number of prompt blocks in file

**Relationships:**
- Managed by PromptManager component
- Associated with PromptBatch operations

---

## 5. Components

### Main Orchestrator (`cli.py` / `orchestrator.py`)
**Responsibility:** Entry point and coordination of all system components, managing the overall execution flow and error handling

**Key Interfaces:**
- `run(prompts_file: Path, config_file: Path) -> int` - Main execution method
- `handle_interrupt() -> None` - Graceful shutdown handler
- `get_exit_code() -> int` - Determine appropriate exit code

**Dependencies:** ConfigLoader, PromptManager, ClaudeExecutor, NotificationService, logging

**Technology Stack:** Python 3.10+, argparse for CLI parsing, anyio for async coordination

### ConfigLoader (`config.py`)
**Responsibility:** Load, validate, and provide access to configuration settings from JSON files

**Key Interfaces:**
- `load_config(file_path: Path) -> Configuration` - Load and validate config
- `validate_config(config: dict) -> bool` - Ensure all required fields present
- `substitute_variables(template: str, config: Configuration) -> str` - Handle $project substitution

**Dependencies:** json (stdlib), pathlib, logging

**Technology Stack:** Python 3.10+, json standard library, dataclasses for Configuration model

### PromptManager (`prompt_manager.py`)
**Responsibility:** Manage prompt file I/O operations including parsing, state preservation, and atomic deletion

**Key Interfaces:**
- `load_prompts(file_path: Path) -> List[Prompt]` - Parse prompts from file
- `delete_prompt(file_path: Path, prompt: Prompt) -> None` - Atomic prompt removal
- `create_backup(file_path: Path) -> Path` - Create safety backup
- `get_remaining_count(file_path: Path) -> int` - Count unprocessed prompts

**Dependencies:** pathlib, tempfile, hashlib (for checksums), logging

**Technology Stack:** Python 3.10+, pathlib for file operations, atomic file operations pattern

### ClaudeExecutor (`claude_executor.py`)
**Responsibility:** Wrap claude-code SDK, apply pre/post text transformations, and detect response types

**Key Interfaces:**
- `execute_prompt(prompt: Prompt, config: Configuration) -> ExecutionResult` - Main execution
- `apply_transformations(content: str, pre: str, post: str) -> str` - Apply pre/post text
- `detect_response_type(response: Any) -> ResponseType` - Classify Claude response
- `handle_retry(prompt: Prompt, error: Exception) -> ExecutionResult` - Retry logic

**Dependencies:** claude-code-sdk, anyio, logging, asyncio

**Technology Stack:** Python 3.10+, claude-code-sdk, anyio for async operations

### NotificationService (`notification_service.py`)
**Responsibility:** Format and send WhatsApp messages via mudslide CLI integration

**Key Interfaces:**
- `send_blocked_notification(config: Configuration, prompt: Prompt) -> bool` - Send interaction needed alert
- `send_completion_notification(config: Configuration, batch: PromptBatch) -> bool` - Send finished alert
- `format_message(template: str, config: Configuration) -> str` - Apply template substitutions
- `execute_mudslide(phone: str, message: str) -> bool` - Subprocess call to mudslide

**Dependencies:** subprocess, logging, tempfile (for message files if needed)

**Technology Stack:** Python 3.10+, subprocess for mudslide integration, string templating

### ErrorHandler (`error_handler.py`)
**Responsibility:** Centralized error handling, recovery strategies, and logging coordination

**Key Interfaces:**
- `handle_execution_error(error: Exception, context: dict) -> ErrorStrategy` - Determine error response
- `should_retry(error: Exception, attempt: int) -> bool` - Retry decision logic
- `log_error(error: Exception, component: str) -> None` - Structured error logging
- `create_error_report() -> dict` - Generate error summary for debugging

**Dependencies:** logging, traceback, enum (for ErrorStrategy)

**Technology Stack:** Python 3.10+, standard library logging, structured logging format

### Component Diagram

```mermaid
graph LR
    subgraph "Core Components"
        MO[Main Orchestrator] --> CL[ConfigLoader]
        MO --> PM[PromptManager]
        MO --> CE[ClaudeExecutor]
        MO --> NS[NotificationService]
        MO --> EH[ErrorHandler]
        
        CE --> EH
        NS --> EH
        PM --> EH
    end
    
    subgraph "Data Flow"
        CL --> |Configuration| MO
        PM --> |Prompts| MO
        MO --> |Prompt+Config| CE
        CE --> |ExecutionResult| MO
        MO --> |Trigger| NS
    end
    
    subgraph "External Interfaces"
        CE --> |SDK| CC[claude-code]
        NS --> |subprocess| MS[mudslide]
        PM --> |file I/O| FS[File System]
    end
```

---

## 6. External APIs

### Claude Code API
- **Purpose:** Execute AI prompts and receive responses for code generation and analysis
- **Documentation:** [claude-code-sdk documentation - to be provided]
- **Base URL(s):** Configured within claude-code-sdk
- **Authentication:** API key/token configured in claude-code-sdk
- **Rate Limits:** Unknown - implement defensive throttling

**Key Endpoints Used:**
- SDK abstracts direct endpoint access
- Primary method: `claude_code.query()` or similar

**Integration Notes:** 
- SDK handles connection management and retries
- Need to detect response types (success vs needs interaction)
- Must handle network failures gracefully
- Consider implementing exponential backoff for rate limiting

### Mudslide WhatsApp CLI
- **Purpose:** Send WhatsApp notifications for blocked prompts and completion status
- **Documentation:** https://github.com/robvanderleek/mudslide
- **Base URL(s):** N/A (Local CLI command)
- **Authentication:** Pre-configured WhatsApp session (already set up per PRD)
- **Rate Limits:** WhatsApp anti-spam limits apply (estimated 50-100 messages per minute)

**Key Endpoints Used:**
- `mudslide send [phone] [message]` - Send text message
- Exit codes for success/failure detection

**Integration Notes:**
- Subprocess execution with timeout handling
- Must escape message text properly for shell execution
- Pre-installed and configured on target systems (not managed by CCPM)
- Consider message queuing if rate limits are hit
- Handle mudslide configuration errors gracefully

---

## 7. Core Workflows

### Main Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Orchestrator
    participant ConfigLoader
    participant PromptManager
    participant ClaudeExecutor
    participant NotificationService
    participant ClaudeAPI
    participant Mudslide

    User->>CLI: ccpm prompts.txt --config project.json
    CLI->>Orchestrator: run(prompts_file, config_file)
    
    Orchestrator->>ConfigLoader: load_config(config_file)
    ConfigLoader-->>Orchestrator: Configuration
    
    Orchestrator->>PromptManager: load_prompts(prompts_file)
    PromptManager-->>Orchestrator: List[Prompt]
    
    loop For each prompt
        Orchestrator->>ClaudeExecutor: execute_prompt(prompt, config)
        ClaudeExecutor->>ClaudeExecutor: apply_transformations(pre/post)
        ClaudeExecutor->>ClaudeAPI: query(transformed_prompt)
        
        alt Claude exits successfully
            ClaudeAPI-->>ClaudeExecutor: success_response
            ClaudeExecutor-->>Orchestrator: ExecutionResult(success)
            Orchestrator->>PromptManager: delete_prompt(file, prompt)
            PromptManager->>PromptManager: atomic_file_update()
        else Claude needs interaction
            ClaudeAPI-->>ClaudeExecutor: interaction_needed
            ClaudeExecutor-->>Orchestrator: ExecutionResult(blocked)
            Orchestrator->>NotificationService: send_blocked_notification()
            NotificationService->>Mudslide: send [phone] [message]
            Mudslide->>Mudslide: WhatsApp delivery
            NotificationService-->>Orchestrator: notification_sent
            Orchestrator->>Orchestrator: wait_and_exit()
        else Claude returns error
            ClaudeAPI-->>ClaudeExecutor: error_response
            ClaudeExecutor->>ClaudeExecutor: handle_retry()
            ClaudeExecutor-->>Orchestrator: ExecutionResult(error)
        end
    end
    
    Orchestrator->>NotificationService: send_completion_notification()
    NotificationService->>Mudslide: send [phone] "project finished"
    Orchestrator-->>User: exit(0)
```

### Error Recovery Workflow

```mermaid
sequenceDiagram
    participant Orchestrator
    participant ClaudeExecutor
    participant ErrorHandler
    participant PromptManager
    participant NotificationService

    ClaudeExecutor->>ClaudeAPI: query(prompt)
    ClaudeAPI--xClaudeExecutor: NetworkError
    
    ClaudeExecutor->>ErrorHandler: handle_execution_error(NetworkError)
    ErrorHandler->>ErrorHandler: classify_error()
    ErrorHandler->>ErrorHandler: should_retry(error, attempt)
    
    alt Retry recommended
        ErrorHandler-->>ClaudeExecutor: ErrorStrategy.RETRY
        ClaudeExecutor->>ClaudeExecutor: wait(exponential_backoff)
        ClaudeExecutor->>ClaudeAPI: query(prompt) [retry]
        
        alt Retry succeeds
            ClaudeAPI-->>ClaudeExecutor: success
            ClaudeExecutor-->>Orchestrator: ExecutionResult(success)
        else Max retries exceeded
            ClaudeExecutor->>ErrorHandler: log_error()
            ClaudeExecutor-->>Orchestrator: ExecutionResult(error)
            Orchestrator->>Orchestrator: preserve_remaining_prompts()
            Orchestrator->>NotificationService: send_error_notification()
        end
    else Fatal error
        ErrorHandler-->>ClaudeExecutor: ErrorStrategy.ABORT
        ClaudeExecutor-->>Orchestrator: ExecutionResult(fatal_error)
        Orchestrator->>PromptManager: create_backup()
        Orchestrator->>Orchestrator: graceful_shutdown()
    end
```

### Atomic File Update Workflow

```mermaid
sequenceDiagram
    participant PromptManager
    participant FileSystem
    participant TempFile
    participant BackupFile

    Note over PromptManager: Prompt executed successfully
    
    PromptManager->>FileSystem: read(prompts.txt)
    FileSystem-->>PromptManager: current_content
    
    PromptManager->>PromptManager: remove_completed_prompt()
    
    PromptManager->>TempFile: write(updated_content)
    TempFile-->>PromptManager: temp_path
    
    PromptManager->>FileSystem: checksum(temp_path)
    FileSystem-->>PromptManager: new_checksum
    
    critical Atomic Operation
        PromptManager->>BackupFile: copy(prompts.txt -> .backup)
        PromptManager->>FileSystem: rename(temp_path -> prompts.txt)
        Note over FileSystem: Atomic rename ensures no corruption
    end
    
    PromptManager->>BackupFile: delete(.backup)
    PromptManager-->>Orchestrator: update_complete
```

---

## 8. Database Schema

Since CCPM is a file-based CLI tool with no database requirements, this section documents the file formats and structures used for persistence:

### Prompts File Structure
```plaintext
# File: prompts.txt
# Format: Plain text with empty line separation

First prompt can be single line

Second prompt can be
multiple lines with
any content including special chars

Third prompt after empty line separator
```

**Schema Constraints:**
- UTF-8 encoding required
- Empty lines (containing only whitespace) act as delimiters
- No escape sequences needed
- Maximum file size: 10MB (per NFR-003)
- Line endings: Unix (LF) or Windows (CRLF) supported

### Configuration File Schema (JSON)
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["project", "pre_text", "post_text", "phone", "block", "finished"],
  "properties": {
    "project": {
      "type": "string",
      "description": "Project name for notifications",
      "minLength": 1,
      "maxLength": 50
    },
    "pre_text": {
      "type": "string", 
      "description": "Text prepended to each prompt",
      "maxLength": 500
    },
    "post_text": {
      "type": "string",
      "description": "Text appended to each prompt",
      "maxLength": 500
    },
    "phone": {
      "type": "string",
      "description": "WhatsApp phone with country code",
      "pattern": "^\\+[1-9]\\d{1,14}$"
    },
    "block": {
      "type": "string",
      "description": "Message template when blocked ($project substituted)",
      "maxLength": 200
    },
    "finished": {
      "type": "string",
      "description": "Message template when finished ($project substituted)",
      "maxLength": 200
    }
  }
}
```

### State Files (Runtime)
```plaintext
# Temporary file during atomic updates
.prompts.txt.tmp.{random}

# Backup file during operations  
.prompts.txt.backup

# Lock file to prevent concurrent execution
.ccpm.lock
```

### Log File Structure
```plaintext
# Standard Python logging format
# File: ccpm.log or stderr

2024-01-15 10:30:45,123 - INFO - ccpm.orchestrator - Starting prompt batch execution
2024-01-15 10:30:45,234 - DEBUG - ccpm.prompt_manager - Loaded 5 prompts from file
2024-01-15 10:30:46,345 - INFO - ccpm.claude_executor - Executing prompt 1/5
2024-01-15 10:30:48,456 - WARNING - ccpm.notification - WhatsApp delivery failed, retrying
2024-01-15 10:30:50,567 - ERROR - ccpm.claude_executor - Network error: Connection timeout
```

---

## 9. Source Tree

```plaintext
claude-prompt-manager/
├── ccpm/                           # Main package directory
│   ├── __init__.py                # Package initialization, version info
│   ├── __main__.py               # Entry point for python -m ccpm
│   ├── cli.py                    # CLI argument parsing with argparse
│   ├── orchestrator.py           # Main execution coordinator
│   ├── config.py                 # Configuration loader and validator
│   ├── prompt_manager.py         # Prompt file I/O and state management
│   ├── claude_executor.py        # Claude Code SDK integration
│   ├── notification_service.py   # WhatsApp/mudslide integration
│   ├── error_handler.py          # Centralized error handling
│   ├── models.py                 # Data models (Prompt, Configuration, etc.)
│   └── utils.py                  # Shared utilities (logging setup, etc.)
│
├── tests/                         # Test directory
│   ├── __init__.py
│   ├── conftest.py              # Pytest fixtures and configuration
│   ├── test_cli.py              # CLI argument parsing tests
│   ├── test_orchestrator.py     # Orchestrator logic tests
│   ├── test_config.py           # Configuration validation tests
│   ├── test_prompt_manager.py   # File operations tests
│   ├── test_claude_executor.py  # Claude integration tests (mocked)
│   ├── test_notification.py     # Notification service tests
│   ├── test_error_handler.py    # Error handling tests
│   ├── test_models.py           # Data model tests
│   └── test_integration.py      # End-to-end integration tests
│
├── examples/                      # Example files for users
│   ├── simple_prompts.txt       # Basic prompt file example
│   ├── multiline_prompts.txt    # Multi-line prompt examples
│   ├── basic_config.json        # Minimal configuration
│   ├── advanced_config.json     # Full configuration example
│   └── README.md                # Examples documentation
│
├── scripts/                       # Development and maintenance scripts
│   ├── install_dev.sh           # Development environment setup
│   ├── run_tests.sh             # Test runner with coverage
│   ├── format_code.sh           # Black + ruff formatting
│   └── build_release.sh         # Package building script
│
├── docs/                          # Documentation
│   ├── architecture.md          # This architecture document
│   ├── user_guide.md            # End-user documentation
│   ├── developer_guide.md       # Developer documentation
│   ├── api_reference.md         # API documentation
│   └── troubleshooting.md       # Common issues and solutions
│
├── .github/                       # GitHub specific files
│   ├── workflows/
│   │   ├── test.yml            # CI testing workflow
│   │   └── release.yml         # Release automation
│   └── ISSUE_TEMPLATE/
│       ├── bug_report.md
│       └── feature_request.md
│
├── requirements/                  # Dependency management
│   ├── base.txt                 # Core dependencies
│   ├── dev.txt                  # Development dependencies
│   └── test.txt                 # Testing dependencies
│
├── .gitignore                    # Git ignore patterns
├── .ruff.toml                   # Ruff linter configuration
├── pyproject.toml               # Black formatter and build config
├── setup.py                     # Package setup configuration
├── setup.cfg                    # Additional setup configuration
├── MANIFEST.in                  # Package file inclusion rules
├── README.md                    # Project documentation
├── LICENSE                      # MIT or appropriate license
├── CHANGELOG.md                 # Version history
└── pytest.ini                   # Pytest configuration
```

---

## 10. Infrastructure and Deployment

### Infrastructure as Code
- **Tool:** N/A (Standalone CLI application)
- **Location:** N/A
- **Approach:** Local installation via pip

### Deployment Strategy
- **Strategy:** Python package distribution via PyPI
- **CI/CD Platform:** GitHub Actions
- **Pipeline Configuration:** `.github/workflows/`

### Environments
- **Development:** Local developer machines with Python 3.10+
- **Testing:** CI environment (GitHub Actions)
- **Production:** End-user machines with pip install

### Environment Promotion Flow
```
Development (local) -> CI Testing (GitHub) -> PyPI Release -> User Installation
```

### Rollback Strategy
- **Primary Method:** Version pinning via pip
- **Trigger Conditions:** Critical bugs discovered post-release
- **Recovery Time Objective:** < 1 hour for hotfix release

---

## 11. Error Handling Strategy

### General Approach
- **Error Model:** Hierarchical exception classes with specific handling per category
- **Exception Hierarchy:** 
  - `CCPMError` (base) → `ConfigError`, `PromptError`, `ExecutionError`, `NotificationError`
  - Standard exceptions for external failures: `NetworkError`, `TimeoutError`, `IOError`
- **Error Propagation:** Errors bubble up to orchestrator for centralized handling, with context preservation

### Logging Standards
- **Library:** logging (stdlib)
- **Format:** `%(asctime)s - %(name)s - %(levelname)s - %(message)s - %(extra)s`
- **Levels:** 
  - DEBUG: Detailed execution flow
  - INFO: Normal operations and milestones  
  - WARNING: Recoverable issues (e.g., notification failures)
  - ERROR: Failures requiring intervention
  - CRITICAL: System-wide failures
- **Required Context:**
  - Correlation ID: `session_{timestamp}_{random}`
  - Service Context: Component name, method, line number
  - User Context: No PII logged, only project name and prompt index

### Error Handling Patterns

#### External API Errors
- **Retry Policy:** Exponential backoff with jitter: `wait = base * (2^attempt) + random(0, 1000)ms`
- **Circuit Breaker:** After 5 consecutive failures, pause for 30 seconds before retry
- **Timeout Configuration:** 
  - Claude API: 60s per request
  - Mudslide: 15s per notification
- **Error Translation:** Map SDK exceptions to user-friendly messages with actionable guidance

#### Business Logic Errors
- **Custom Exceptions:**
  - `InvalidConfigError`: Missing or malformed configuration
  - `PromptParseError`: Corrupted prompt file
  - `ClaudeBlockedError`: Interaction required from Claude
- **User-Facing Errors:** Clear messages without technical stack traces
- **Error Codes:** Numeric exit codes per PRD Appendix 10.2

#### Data Consistency
- **Transaction Strategy:** File operations use write-rename pattern for atomicity
- **Compensation Logic:** On failure, restore from `.backup` file if available
- **Idempotency:** Prompt deletion is idempotent - missing prompts are considered already processed

---

## 12. Coding Standards

**⚠️ IMPORTANT**: These standards are MANDATORY for AI agents generating code.

### Core Standards
- **Languages & Runtimes:** Python 3.10+ exclusively, use type hints for all public functions
- **Style & Linting:** Black formatter (line length 100), Ruff with default rules
- **Test Organization:** Tests mirror source structure in `tests/`, prefix with `test_`, use pytest

### Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Files | snake_case | `prompt_manager.py` |
| Classes | PascalCase | `PromptManager` |
| Functions | snake_case | `load_prompts()` |
| Constants | UPPER_SNAKE_CASE | `MAX_RETRIES` |
| Private methods | Leading underscore | `_parse_line()` |

### Critical Rules
- **Never use print() for output:** Always use logger (logger.info, logger.error, etc.)
- **All file operations must be atomic:** Use temp file + rename pattern, never modify files in-place
- **Type hint all function signatures:** Include return types, use Optional for nullable values
- **Handle all external calls in try-except:** Claude SDK and subprocess calls must have exception handling
- **Never hardcode file paths:** Use pathlib.Path and accept paths as parameters
- **Always validate configuration on load:** Check required fields before proceeding
- **Use async/await consistently:** If a function calls async code, it must be async
- **Exit codes must match PRD spec:** 0=success, 1=config error, 2=file not found, 3=Claude error, 4=network error, 5=notification error

### Python-Specific Guidelines
- **Import order:** Standard library, third-party, local imports (separated by blank lines)
- **Docstrings:** Use Google style docstrings for all public functions and classes
- **Path handling:** Always use pathlib.Path, never string concatenation for paths
- **String formatting:** Use f-strings exclusively, no % or .format()
- **Context managers:** Use `with` statements for all file operations and resources

---

## 13. Test Strategy and Standards

### Testing Philosophy
- **Approach:** Test-Driven Development (TDD) where practical, comprehensive test-after for complex integrations
- **Coverage Goals:** Minimum 80% line coverage, 100% for critical paths (file operations, error handling)
- **Test Pyramid:** 70% unit tests, 20% integration tests, 10% end-to-end tests

### Test Types and Organization

#### Unit Tests
- **Framework:** pytest 7.4.4
- **File Convention:** `test_{module_name}.py` matching source module names
- **Location:** `tests/` directory mirroring source structure
- **Mocking Library:** unittest.mock (stdlib) for external dependencies
- **Coverage Requirement:** 80% minimum per module

**AI Agent Requirements:**
- Generate tests for all public methods
- Cover edge cases and error conditions
- Follow AAA pattern (Arrange, Act, Assert)
- Mock all external dependencies

#### Integration Tests
- **Scope:** Component interactions, file I/O operations, configuration loading
- **Location:** `tests/test_integration.py`
- **Test Infrastructure:**
  - **File System:** tmp_path fixture for temporary files
  - **Claude API:** Mock responses with unittest.mock
  - **Mudslide:** Mock subprocess calls, verify command construction
  - **Configuration:** Test fixtures in `tests/fixtures/`

#### End-to-End Tests
- **Framework:** pytest with subprocess for CLI testing
- **Scope:** Complete workflow from CLI invocation to completion
- **Environment:** Isolated test environment with mock external services
- **Test Data:** Predefined prompt files and configurations in `tests/fixtures/`

### Test Data Management
- **Strategy:** Fixture-based test data with pytest fixtures
- **Fixtures:** `tests/fixtures/` directory with sample files
- **Factories:** Helper functions to generate test prompts and configs
- **Cleanup:** Automatic cleanup via tmp_path fixture

### Continuous Testing
- **CI Integration:** 
  - Run tests on every push via GitHub Actions
  - Block merge if coverage drops below 80%
  - Run linting (ruff) and formatting (black) checks
- **Performance Tests:** Basic timing assertions for file operations (<100ms)
- **Security Tests:** Validate no sensitive data in logs, proper file permissions

---

## 14. Security

### Input Validation
- **Validation Library:** Built-in Python validation with pathlib and json schema
- **Validation Location:** At component boundaries - ConfigLoader, PromptManager, CLI
- **Required Rules:**
  - All external inputs MUST be validated
  - Validation at API boundary before processing
  - Whitelist approach preferred over blacklist

### Authentication & Authorization
- **Auth Method:** API key/token management via claude-code SDK configuration
- **Session Management:** No session state - each execution is independent
- **Required Patterns:**
  - Never expose API keys in logs or error messages
  - Configuration files should have 600 permissions (owner read/write only)

### Secrets Management
- **Development:** Environment variables or `.env` file (not in git)
- **Production:** System keyring or environment variables
- **Code Requirements:**
  - NEVER hardcode secrets
  - Access via configuration service only
  - No secrets in logs or error messages

### API Security
- **Rate Limiting:** Implement exponential backoff to respect Claude API limits
- **CORS Policy:** N/A (CLI application)
- **Security Headers:** N/A (CLI application)
- **HTTPS Enforcement:** Enforced by claude-code SDK

### Data Protection
- **Encryption at Rest:** Rely on file system encryption
- **Encryption in Transit:** HTTPS for Claude API, WhatsApp handled by mudslide
- **PII Handling:** 
  - No PII in logs (only prompt index, not content)
  - Phone numbers only in configuration file
  - No prompt content in error messages
- **Logging Restrictions:** 
  - Never log prompt content
  - Never log API keys or tokens
  - Never log phone numbers
  - Sanitize error messages before logging

### Dependency Security
- **Scanning Tool:** `pip-audit` for vulnerability scanning
- **Update Policy:** Monthly security updates, quarterly minor updates
- **Approval Process:** Review changelog before updating dependencies

### Security Testing
- **SAST Tool:** `bandit` for Python security scanning
- **DAST Tool:** N/A (CLI application)
- **Penetration Testing:** Not required for initial release

### Additional Security Considerations

**File System Security:**
- Validate all file paths to prevent directory traversal
- Use `Path.resolve()` to canonicalize paths
- Check file permissions before reading configuration
- Implement lock file to prevent concurrent execution

**Command Injection Prevention:**
- Use subprocess with list arguments, never shell=True
- Properly escape all arguments to mudslide
- Validate phone number format before passing to mudslide

---

## 15. Checklist Results Report

### Executive Summary
**Overall Architecture Readiness: HIGH**
- **Project Type:** Backend-only CLI Application
- **Overall Pass Rate:** 92%
- **Critical Risks:** Claude-code-sdk version pinning, concurrent execution prevention
- **Key Strengths:** Clear modular architecture, comprehensive error handling, strong AI implementation suitability

### Risk Assessment
1. **HIGH: Pin claude-code-sdk to version 1.0.0** (1 hour to implement)
2. **MEDIUM: Implement file locking for concurrent execution** (2-4 hours)
3. **MEDIUM: Enhance production monitoring** (4-6 hours)
4. **LOW: Add dependency lock file** (1-2 hours)
5. **LOW: Document disaster recovery** (2-3 hours)

### Recommendations
**Must-Fix Before Development:**
- Pin claude-code-sdk version
- Add concurrent execution prevention

**Should-Fix for Better Quality:**
- Enhance monitoring approach
- Implement dependency lock file
- Document disaster recovery

---

## 16. Next Steps

### Immediate Actions
1. Pin the claude-code-sdk to version 1.0.0
2. Implement file locking mechanism in PromptManager
3. Create project structure as defined in Source Tree

### Development Phase
1. Begin with ConfigLoader and PromptManager components
2. Implement comprehensive unit tests alongside each component
3. Set up CI/CD pipeline with GitHub Actions

### Dev Agent Handoff Prompt
```
I have a complete architecture document for the Claude Code Prompt Manager (CCPM) CLI tool. Please implement the core components following the architecture specifications:

Architecture: docs/architecture.md
PRD: claude-prompt-manager-prd.md

Start with:
1. Project structure setup as defined in Source Tree section
2. ConfigLoader component with full validation
3. PromptManager with atomic file operations
4. Comprehensive unit tests for each component

Key requirements:
- Python 3.10+ with type hints
- Use argparse for CLI (not Click/Typer)
- Atomic file operations for all prompt file updates
- Follow the coding standards exactly as specified
- Never use print(), always use logger
- 80% test coverage minimum

Please begin with the project setup and ConfigLoader implementation.
```

---

*This architecture document is approved and ready for implementation.*