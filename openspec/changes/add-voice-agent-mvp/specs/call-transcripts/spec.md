# Spec Delta

## Purpose

Keeps a record of each conversation on the developer's machine so prompts and tools can be debugged and improved after the fact.

## ADDED Requirements

### Requirement: Save transcript per session
The system SHALL write a transcript file for each session to a local transcripts folder when the session ends, containing each user and agent turn in order with timestamps, and any tool calls made.

#### Scenario: Transcript written on disconnect
- **WHEN** a user ends a session after speaking at least once
- **THEN** a new transcript file exists containing that session's turns in order

### Requirement: Transcripts stay local
The system SHALL keep transcripts out of version control and SHALL NOT send them to any service.

#### Scenario: Git ignores transcripts
- **WHEN** a developer runs `git status` after several sessions
- **THEN** no transcript files are listed
