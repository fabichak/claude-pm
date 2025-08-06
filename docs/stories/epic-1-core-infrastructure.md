# Epic 1: Core Infrastructure

## Epic Overview
Establish the foundational components for the Claude Code Prompt Manager (CCPM) CLI application, including project structure, configuration management, basic CLI interface, and core data models.

## Stories in this Epic

### Story 1.1: Project Setup and Structure
**As a** developer setting up the CCPM project,  
**I want** a proper Python project structure with all necessary configuration files,  
**So that** the development environment is consistent and follows Python best practices.

**Acceptance Criteria:**
1. Project structure matches the Source Tree specification in architecture.md
2. All configuration files are present (pyproject.toml, setup.py, requirements files)
3. Development scripts are available (format_code.sh, run_tests.sh)
4. Git configuration is properly set up with .gitignore
5. README.md contains basic project information and setup instructions

**Technical Notes:**
- Follow the exact structure defined in docs/architecture.md section 9
- Set up Black (line length 100) and Ruff linting configuration
- Create separate requirements files for base, dev, and test dependencies
- Pin claude-code-sdk to version 1.0.0 as specified in architecture

**Definition of Done:**
- [ ] Directory structure created as per architecture specification
- [ ] All configuration files present and working
- [ ] Development environment can be set up successfully
- [ ] Basic project metadata is defined

---

### Story 1.2: Configuration Management System
**As a** CCPM user,  
**I want** to provide project-specific configuration through a JSON file,  
**So that** I can customize prompt processing and notifications for different projects.

**Acceptance Criteria:**
1. ConfigLoader loads and validates JSON configuration files
2. All required fields are validated (project, pre_text, post_text, phone, block, finished)
3. Phone number format validation follows E.164 standard
4. Configuration supports $project variable substitution in message templates
5. Clear error messages for missing or invalid configuration fields
6. Configuration file permissions are validated (600 recommended)

**Technical Notes:**
- Implement ConfigLoader component as specified in architecture.md section 5
- Use JSON schema validation for configuration structure
- Follow the security requirements for configuration file handling
- Implement the exact schema defined in architecture.md section 8

**Definition of Done:**
- [ ] ConfigLoader component implemented with full validation
- [ ] Unit tests cover all validation scenarios
- [ ] Example configuration files created in examples/ directory
- [ ] Error handling provides clear, actionable messages

---

### Story 1.3: CLI Interface and Argument Parsing
**As a** DevOps engineer,  
**I want** a command-line interface that accepts prompt files and configuration,  
**So that** I can easily integrate CCPM into automated workflows.

**Acceptance Criteria:**
1. CLI accepts prompts file path as required argument
2. CLI accepts configuration file path as required argument
3. Optional --verbose flag enables detailed logging
4. --help displays comprehensive usage documentation
5. Invalid arguments show clear error messages with usage examples
6. Exit codes match PRD specification (0=success, 1=config error, etc.)

**Technical Notes:**
- Use argparse as specified in tech stack (not Click or Typer)
- Implement CLI component as specified in architecture.md section 5
- Follow the exit code specifications in PRD Appendix 10.2
- Ensure absolute paths are used for all file operations

**Definition of Done:**
- [ ] CLI interface implemented with argparse
- [ ] All required arguments and options supported
- [ ] Help documentation is comprehensive and clear
- [ ] Exit codes match specification
- [ ] Unit tests cover argument parsing scenarios

---

### Story 1.4: Core Data Models
**As a** developer implementing CCPM features,  
**I want** well-defined data models for system entities,  
**So that** the codebase has consistent data structures and clear relationships.

**Acceptance Criteria:**
1. Prompt model with content, status, timing attributes
2. Configuration model with all required fields and validation
3. ExecutionResult model to capture prompt outcomes
4. PromptBatch model for session management
5. Notification model for WhatsApp message tracking
6. FileState model for atomic file operation tracking
7. All models use Python dataclasses with type hints

**Technical Notes:**
- Implement models as specified in architecture.md section 4
- Use enums for status fields (pending, executing, completed, blocked)
- Include proper relationships between models
- Follow the exact attribute specifications in the architecture

**Definition of Done:**
- [ ] All data models implemented with type hints
- [ ] Model relationships properly defined
- [ ] Enums created for status fields
- [ ] Unit tests cover model creation and validation
- [ ] Models include proper __str__ and __repr__ methods

---

### Story 1.5: Logging and Error Handler Foundation
**As a** developer troubleshooting CCMP issues,  
**I want** structured logging and centralized error handling,  
**So that** problems can be diagnosed and resolved efficiently.

**Acceptance Criteria:**
1. Logging configuration follows structured format specified in architecture
2. Log levels properly configured (DEBUG, INFO, WARNING, ERROR, CRITICAL)
3. No sensitive data (prompts, API keys, phone numbers) in logs
4. Error handler provides centralized exception management
5. Correlation IDs included in log entries for session tracking
6. Log output can be directed to file or stderr

**Technical Notes:**
- Implement ErrorHandler component as specified in architecture.md section 5
- Follow logging standards from architecture.md section 11
- Use Python standard library logging (not external dependencies)
- Implement the hierarchical exception structure specified

**Definition of Done:**
- [ ] ErrorHandler component implemented
- [ ] Logging configuration matches architecture specification
- [ ] No sensitive data leakage in logs verified
- [ ] Unit tests cover error handling scenarios
- [ ] Log format is consistent and structured
