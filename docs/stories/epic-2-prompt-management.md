# Epic 2: Prompt Management

## Epic Overview
Implement the core prompt file management system with atomic operations, parsing capabilities, and state preservation to ensure data integrity during processing.

## Stories in this Epic

### Story 2.1: Prompt File Parser
**As a** CCPM user,  
**I want** the system to correctly parse prompts from text files separated by empty lines,  
**So that** I can batch multiple prompts for sequential execution.

**Acceptance Criteria:**
1. System correctly parses prompts separated by empty lines
2. Multi-line prompts are preserved with original formatting
3. UTF-8 encoding is properly handled
4. Both Unix (LF) and Windows (CRLF) line endings are supported
5. Files up to 10MB are processed without issues
6. Empty prompts are ignored (multiple consecutive empty lines)
7. Trailing whitespace in prompts is preserved

**Technical Notes:**
- Implement in PromptManager component as specified in architecture.md section 5
- Follow the file format specification in architecture.md section 8
- Use pathlib for all file operations (never string concatenation)
- Handle encoding errors gracefully

**Definition of Done:**
- [ ] PromptManager.load_prompts() method implemented
- [ ] Handles all specified file format requirements
- [ ] Unit tests cover various prompt file scenarios
- [ ] Error handling for file encoding and corruption
- [ ] Performance tested with 10MB files

---

### Story 2.2: Atomic Prompt Deletion
**As a** CCPM user,  
**I want** prompts to be safely deleted from the file after successful execution,  
**So that** my progress is preserved even if the system crashes.

**Acceptance Criteria:**
1. Prompt deletion uses atomic file operations (temp file + rename)
2. Original file is backed up during the operation
3. File corruption is prevented during unexpected interruptions
4. Remaining prompts maintain correct order and formatting
5. Backup files are cleaned up after successful operations
6. File permissions are preserved during operations
7. Operation is idempotent (safe to retry)

**Technical Notes:**
- Follow the atomic file update workflow from architecture.md section 7
- Use tempfile module for temporary file creation
- Implement the FileState model for tracking operations
- Never modify files in-place

**Definition of Done:**
- [ ] PromptManager.delete_prompt() method implemented
- [ ] Atomic operations prevent file corruption
- [ ] Unit tests verify atomicity under failure conditions
- [ ] Backup and cleanup mechanisms working
- [ ] File permissions preserved correctly

---

### Story 2.3: Prompt State Management
**As a** developer using CCPM,  
**I want** the system to track prompt execution state and session information,  
**So that** I can monitor progress and handle interruptions gracefully.

**Acceptance Criteria:**
1. System tracks current prompt index and total count
2. Remaining prompt count is accurately maintained
3. Session metadata (start time, session ID) is tracked
4. Prompt status transitions are properly managed
5. State survives application restart (via file system state)
6. Progress information is displayed to user
7. Session isolation prevents concurrent execution conflicts

**Technical Notes:**
- Use the PromptBatch and Prompt models defined in architecture
- Implement get_remaining_count() method in PromptManager
- Create simple progress display using logger.info
- Consider file locking to prevent concurrent execution

**Definition of Done:**
- [ ] Prompt state tracking fully implemented
- [ ] Progress display shows current/total prompt counts
- [ ] Session management prevents conflicts
- [ ] Unit tests cover state transitions
- [ ] Progress survives application interruptions

---

### Story 2.4: File Integrity and Recovery
**As a** CCMP user,  
**I want** the system to detect and recover from file corruption,  
**So that** my prompt files remain intact even after system failures.

**Acceptance Criteria:**
1. File checksums are calculated and verified
2. Backup files are created before modifications
3. System can restore from backup on corruption detection
4. File modification timestamps are tracked
5. Graceful handling of permission issues
6. Clear error messages for file system problems
7. Recovery suggestions provided to user

**Technical Notes:**
- Implement FileState model as specified in architecture
- Use hashlib for checksum calculations
- Follow the error handling strategy from architecture.md section 11
- Provide clear recovery instructions in error messages

**Definition of Done:**
- [ ] File integrity checking implemented
- [ ] Backup and recovery mechanisms working
- [ ] Unit tests cover corruption scenarios
- [ ] Error messages are clear and actionable
- [ ] Recovery procedures documented

---

### Story 2.5: Concurrent Execution Prevention
**As a** DevOps engineer running CCMP in automated scripts,  
**I want** the system to prevent multiple instances from running simultaneously,  
**So that** prompt files are not corrupted by concurrent access.

**Acceptance Criteria:**
1. Lock file is created when CCPM starts execution
2. Second instance detects existing lock and exits gracefully
3. Lock file is cleaned up on normal termination
4. Stale lock files are detected and handled appropriately
5. Clear error message when another instance is running
6. Process ID is stored in lock file for diagnostics
7. Lock file location follows standard conventions

**Technical Notes:**
- Create .ccmp.lock file in the same directory as prompts file
- Store process ID and start timestamp in lock file
- Check for stale locks (process no longer exists)
- Follow file locking best practices for the platform

**Definition of Done:**
- [ ] File locking mechanism prevents concurrent execution
- [ ] Stale lock detection and cleanup working
- [ ] Clear error messages for locked scenarios
- [ ] Unit tests cover locking scenarios
- [ ] Cross-platform compatibility verified