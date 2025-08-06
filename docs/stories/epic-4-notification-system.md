# Epic 4: Notification System

## Epic Overview
Implement WhatsApp notification capabilities through mudslide CLI integration to enable remote monitoring of prompt execution status.

## Stories in this Epic

### Story 4.1: Mudslide CLI Integration
**As a** CCPM user,  
**I want** the system to send WhatsApp messages through mudslide,  
**So that** I can receive notifications about prompt execution status.

**Acceptance Criteria:**
1. NotificationService successfully invokes mudslide CLI via subprocess
2. Phone numbers are validated before sending messages
3. Message text is properly escaped for shell execution
4. Subprocess timeouts prevent hanging operations (15 seconds)
5. Exit codes from mudslide are properly interpreted
6. System handles mudslide unavailability gracefully
7. Never uses shell=True for security reasons

**Technical Notes:**
- Implement NotificationService component as specified in architecture.md section 5
- Use subprocess with list arguments (never shell=True)
- Follow command injection prevention from architecture.md section 14
- Validate phone number format: ^\\+[1-9]\\d{1,14}$

**Definition of Done:**
- [ ] NotificationService component implemented
- [ ] Mudslide subprocess integration working
- [ ] Security measures prevent command injection
- [ ] Unit tests mock subprocess calls
- [ ] Error handling covers mudslide failures

---

### Story 4.2: Blocked Notification System
**As a** DevOps engineer running batch operations,  
**I want** to receive WhatsApp notification when Claude needs interaction,  
**So that** I can provide input even when away from my desk.

**Acceptance Criteria:**
1. Notification sent immediately when Claude requires interaction
2. Message includes project name from configuration
3. $project variable is correctly substituted in message template
4. Failed notifications don't block prompt execution
5. Notification attempts are logged for debugging
6. Message clearly indicates which prompt is blocked
7. Delivery failures are handled gracefully

**Technical Notes:**
- Implement send_blocked_notification() method
- Use block message template from configuration
- Log notification attempts at INFO level
- Continue execution even if notification fails

**Definition of Done:**
- [ ] Blocked notification implementation complete
- [ ] Project name substitution working
- [ ] Non-blocking behavior verified
- [ ] Unit tests cover notification scenarios
- [ ] Clear logging of notification status

---

### Story 4.3: Completion Notification System
**As a** team lead monitoring automated tasks,  
**I want** to receive notification when all prompts are completed,  
**So that** I know when batch processing is finished.

**Acceptance Criteria:**
1. Notification sent after final prompt is executed
2. Message includes project name and completion status
3. Summary information included (total prompts processed)
4. $project variable correctly substituted
5. Completion notification sent even if some prompts failed
6. Message distinguishes between full vs partial completion
7. Timestamp included in notification

**Technical Notes:**
- Implement send_completion_notification() method
- Use finished message template from configuration
- Include execution summary in message
- Handle both success and partial completion scenarios

**Definition of Done:**
- [ ] Completion notification implementation complete
- [ ] Summary information included in messages
- [ ] Handles partial completion scenarios
- [ ] Unit tests verify notification behavior
- [ ] Messages are informative and clear

---

### Story 4.4: Message Template Processing
**As a** CCPM user,  
**I want** flexible message templates with variable substitution,  
**So that** I can customize notifications for different projects.

**Acceptance Criteria:**
1. $project variable is replaced with project name
2. Special characters in project names are handled safely
3. Template validation prevents injection attacks
4. Empty templates are handled gracefully
5. Multiple variable substitutions work correctly
6. Unicode characters supported in messages
7. Message length limits are respected

**Technical Notes:**
- Implement format_message() method in NotificationService
- Use string.Template or similar for safe substitution
- Validate messages don't exceed WhatsApp limits
- Handle special characters and Unicode properly

**Definition of Done:**
- [ ] Message template processing implemented
- [ ] Variable substitution working correctly
- [ ] Security measures prevent injection
- [ ] Unit tests cover edge cases
- [ ] Unicode and special characters handled

---

### Story 4.5: Notification Retry and Resilience
**As a** CCPM user in unreliable network conditions,  
**I want** the system to retry failed notifications,  
**So that** important alerts are more likely to be delivered.

**Acceptance Criteria:**
1. Failed notifications are retried up to 3 times
2. Brief delay between retry attempts (1-2 seconds)
3. Different failure types handled appropriately
4. Permanent failures don't retry indefinitely
5. Retry attempts are logged clearly
6. System continues even after all retries fail
7. Rate limiting is respected to avoid spam

**Technical Notes:**
- Implement simple retry logic (not exponential backoff)
- Distinguish between temporary and permanent failures
- Respect WhatsApp rate limits (50-100 messages/minute)
- Log retry attempts at WARNING level

**Definition of Done:**
- [ ] Retry logic implemented for notifications
- [ ] Different failure types handled correctly
- [ ] Rate limiting prevents spam
- [ ] Unit tests verify retry behavior
- [ ] Logging clearly shows retry attempts