# Spec Delta

## ADDED Requirements

### Requirement: Transcript saved after every turn
The system SHALL update the session's transcript file after every user turn, agent turn and tool call, so a session that never disconnects cleanly still leaves a transcript.

#### Scenario: Server stopped mid-session
- **WHEN** the server is stopped while a caller is still connected after speaking
- **THEN** the transcript file contains every turn completed before the stop
