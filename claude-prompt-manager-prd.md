# Product Requirements Document (PRD)
## Claude Code Prompt Manager CLI

### Document Information
- **Product Name**: Claude Code Prompt Manager (CCPM)
- **Version**: 1.0.0
- **Author**: John, Product Manager
- **Date**: 2025-08-06
- **Status**: Draft

---

## 1. Executive Summary

### 1.1 Purpose
The Claude Code Prompt Manager (CCPM) is a command-line interface tool designed to automate the execution of multiple Claude Code prompts from a single text file. It enables batch processing of AI queries with automatic progress management and remote monitoring capabilities via WhatsApp notifications.

### 1.2 Problem Statement
Developers and teams working with Claude Code often need to:
- Execute multiple prompts sequentially across different projects
- Handle both automated and interactive Claude responses
- Monitor long-running batch operations remotely
- Maintain project-specific configurations
- Track progress without manual intervention

### 1.3 Solution Overview
CCPM provides an automated, configurable CLI solution that:
- Processes prompts from a text file sequentially
- Automatically handles successful completions and interactive scenarios
- Sends WhatsApp notifications for remote monitoring
- Supports project-specific configurations
- Maintains execution state and progress tracking

---

## 2. User Personas

### 2.1 Primary Persona: DevOps Engineer
- **Name**: Alex
- **Role**: DevOps/Automation Engineer
- **Needs**: 
  - Automate repetitive Claude Code tasks
  - Monitor batch operations remotely
  - Configure different settings per project
- **Pain Points**:
  - Manual execution of multiple prompts is time-consuming
  - Can't monitor progress when away from desk
  - Different projects require different prompt contexts

### 2.2 Secondary Persona: Development Team Lead
- **Name**: Sarah
- **Role**: Technical Lead
- **Needs**:
  - Standardize team's AI-assisted development workflow
  - Ensure consistent prompt execution across projects
  - Track team's Claude Code usage patterns
- **Pain Points**:
  - Lack of standardization in prompt execution
  - No visibility into blocked operations
  - Manual intervention required for batch operations

---

## 3. Functional Requirements

### 3.1 Core Features

#### 3.1.1 Prompt File Management
- **FR-001**: System SHALL read prompts from a text file
- **FR-002**: Prompts SHALL be separated by empty lines
- **FR-003**: Multi-line prompts SHALL be supported
- **FR-004**: System SHALL delete executed prompts from the file upon successful completion
- **FR-005**: System SHALL preserve unexecuted prompts in case of interruption

#### 3.1.2 Claude Code Integration
- **FR-006**: System SHALL use claude-code Python SDK for query execution
- **FR-007**: System SHALL detect when Claude exits successfully
- **FR-008**: System SHALL detect when Claude requires user interaction
- **FR-009**: System SHALL apply pre-text and post-text to each prompt from configuration
- **FR-010**: System SHALL handle SDK exceptions gracefully

#### 3.1.3 Configuration Management
- **FR-011**: System SHALL read configuration from a JSON file
- **FR-012**: Configuration SHALL include project name
- **FR-013**: Configuration SHALL include pre-text for prompts
- **FR-014**: Configuration SHALL include post-text for prompts
- **FR-015**: Configuration SHALL include WhatsApp phone number
- **FR-016**: Configuration SHALL include notification messages (block/finished)
- **FR-017**: System SHALL substitute $project variable in notification messages

#### 3.1.4 WhatsApp Notifications
- **FR-018**: System SHALL send WhatsApp message when Claude requires interaction
- **FR-019**: System SHALL send WhatsApp message when the final prompt is completed
- **FR-020**: System SHALL use mudslide CLI for WhatsApp integration (already installed in the system)
- **FR-021**: Notifications SHALL include project name from configuration

#### 3.1.5 Progress Tracking
- **FR-022**: System SHALL display current prompt being executed
- **FR-023**: System SHALL show remaining prompt count
- **FR-024**: System SHALL log execution results
- **FR-025**: System SHALL provide clear error messages

### 3.2 User Interface Requirements

#### 3.2.1 CLI Interface
- **UI-001**: System SHALL accept prompts file path as argument
- **UI-002**: System SHALL accept configuration file path as argument
- **UI-003**: System SHALL provide --help documentation
- **UI-004**: System SHALL display progress indicators
- **UI-005**: System SHALL support verbose logging mode

### 3.3 Integration Requirements

#### 3.3.1 External Dependencies
- **INT-001**: System SHALL integrate with claude-code Python SDK
- **INT-002**: System SHALL integrate with mudslide WhatsApp CLI (already installed and configured in the system)
- **INT-003**: System SHALL support Python 3.10+
- **INT-004**: System SHALL handle network connectivity issues

---

## 4. Non-Functional Requirements

### 4.1 Performance
- **NFR-001**: System SHALL process prompts sequentially without unnecessary delays
- **NFR-002**: File operations SHALL be atomic to prevent corruption
- **NFR-003**: System SHALL handle files up to 10MB in size
- **NFR-004**: Notification delivery SHALL complete within 15 seconds

### 4.2 Reliability
- **NFR-006**: System SHALL preserve prompt file integrity during operations
- **NFR-007**: System SHALL implement retry logic for transient failures

### 4.3 Usability
- **NFR-009**: Configuration file SHALL use standard JSON format
- **NFR-010**: Error messages SHALL be clear and actionable
- **NFR-011**: System SHALL provide meaningful exit codes
- **NFR-012**: README.md Documentation SHALL include usage examples

### 4.4 Security
- **NFR-014**: Configuration files SHALL support file system permissions
- **NFR-016**: System SHALL validate configuration file format

### 4.5 Maintainability
- **NFR-018**: System SHALL use structured logging
- **NFR-019**: Components SHALL be modular and testable
- **NFR-020**: System SHALL include comprehensive error handling

---

## 5. Technical Architecture

### 5.1 System Components

#### 5.1.1 Main Orchestrator
- Entry point for CLI application
- Argument parsing and validation
- Coordination of all components
- Error handling and recovery

#### 5.1.2 PromptManager
- File I/O operations
- Prompt parsing and extraction
- Prompt deletion after execution
- State preservation

#### 5.1.3 ClaudeExecutor
- Claude Code SDK wrapper
- Query execution with pre/post text
- Response type detection
- Exception handling

#### 5.1.4 NotificationService
- WhatsApp message formatting
- Mudslide CLI integration
- Message template processing
- Delivery confirmation

#### 5.1.5 ConfigLoader
- JSON configuration parsing
- Validation of required fields
- Default value handling
- Environment variable support

### 5.2 Data Flow

```
1. User executes: ccpm prompts.txt --config project.json
2. ConfigLoader loads and validates configuration
3. PromptManager reads and parses prompts file
4. For each prompt:
   a. ClaudeExecutor applies pre/post text
   b. ClaudeExecutor sends query to Claude Code
   c. If Claude exits:
      - PromptManager deletes prompt from file
      - Continue to next prompt
   d. If Claude needs interaction:
      - NotificationService sends block message
      - System waits for resolution
5. When all prompts complete:
   - NotificationService sends finished message
   - System exits with success code
```

### 5.3 File Formats

#### 5.3.1 Prompts File Format
```
First prompt line 1
First prompt line 2

Second prompt single line

Third prompt line 1
Third prompt line 2
Third prompt line 3
```

#### 5.3.2 Configuration File Format
```json
{
    "project": "project_name",
    "pre_text": "using context7, sequential-strategy and serena, think hard:",
    "post_text": "say XYZ",
    "phone": "+5511962719203",
    "block": "$project is waiting for an answer",
    "finished": "$project has finished"
}
```

---

## 6. Implementation Plan

### 6.1 Development Phases

#### Phase 1: Core Infrastructure (Week 1)
- Set up project structure
- Implement ConfigLoader
- Implement PromptManager
- Basic CLI argument parsing

#### Phase 2: Claude Integration (Week 2)
- Implement ClaudeExecutor
- Integrate claude-code SDK
- Handle response types
- Implement retry logic

#### Phase 3: Notification System (Week 3)
- Implement NotificationService
- Integrate mudslide CLI
- Test WhatsApp delivery
- Handle notification failures

#### Phase 4: Testing & Polish (Week 4)
- Comprehensive testing
- Error handling improvements
- Documentation
- Performance optimization

### 6.2 Technology Stack
- **Language**: Python 3.10+
- **Dependencies**:
  - claude-code-sdk
  - anyio (async support)
  - argparse (CLI)
  - json (configuration)
  - logging (debugging)
  - subprocess (mudslide integration)
  - pathlib (file operations)

### 6.3 Testing Strategy

#### 6.3.1 Unit Tests
- PromptManager file operations
- ConfigLoader validation
- NotificationService formatting
- ClaudeExecutor query building

#### 6.3.2 Integration Tests
- Claude Code SDK integration
- Mudslide CLI integration
- End-to-end workflow

#### 6.3.3 Error Scenarios
- Network failures
- Invalid configuration
- Corrupt prompt files
- Claude Code unavailable
- WhatsApp delivery failures

---

## 7. Success Metrics

### 7.1 Functional Success
- ✅ All prompts execute without manual intervention
- ✅ Notifications delivered successfully
- ✅ Configuration works across different projects
- ✅ Error recovery works as expected

### 7.2 Performance Metrics
- Prompt execution time: < 2s overhead per prompt
- File operation time: < 100ms per operation
- Notification delivery: < 5s per message
- Memory usage: < 1000MB for typical operations

### 7.3 Quality Metrics
- Code coverage: > 50%
- Error handling coverage: 100% of external calls
- Documentation completeness: All features documented
- User satisfaction: Positive feedback from pilot users

---

## 8. Risk Assessment

### 8.1 Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Claude Code SDK API changes | Medium | High | Version pinning, comprehensive testing |
| Network connectivity issues | High | Medium | Retry logic, offline queue |
| File corruption during deletion | Low | High | Atomic operations, backups |
| Mudslide configuration issues | Medium | Medium | Clear setup documentation |
| Rate limiting from Claude | Low | Medium | Throttling, queue management |

### 8.2 Operational Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Large prompt files | Medium | Low | Streaming parser, pagination |
| Concurrent executions | Low | High | File locking, process management |
| WhatsApp delivery failures | Medium | Low | Retry logic, alternative notifications |
| Configuration errors | High | Low | Validation, clear error messages |

---


## 10. Appendices

### 10.1 Example Usage

```bash
# Basic usage
ccpm prompts.txt --config project.json

# With verbose logging
ccpm prompts.txt --config project.json --verbose

# With custom paths
ccpm /path/to/prompts.txt --config /path/to/config.json

```

### 10.2 Error Codes

| Code | Description |
|------|-------------|
| 0 | Success |
| 1 | Configuration error |
| 2 | File not found |
| 3 | Claude Code error |
| 4 | Network error |
| 5 | Notification error |

### 10.3 Dependencies Installation

```bash
# Install Python dependencies
pip install claude-code-sdk anyio

# Install mudslide (Node.js required)
npm install -g mudslide

```

### 10.4 Sample Implementation Structure

```
claude-prompt-manager/
├── ccpm/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── config.py
│   ├── prompt_manager.py
│   ├── claude_executor.py
│   └── notification_service.py
├── tests/
│   ├── test_config.py
│   ├── test_prompt_manager.py
│   ├── test_claude_executor.py
│   └── test_notification_service.py
├── examples/
│   ├── prompts.txt
│   └── config.json
├── requirements.txt
├── setup.py
├── README.md
└── LICENSE
```

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2025-08-06 | John | Initial draft |

---

*This PRD is a living document and will be updated as requirements evolve and stakeholder feedback is incorporated.*