# Spec Delta

## ADDED Requirements

### Requirement: No past slots
The system SHALL NOT offer or book a slot that starts at or before the current time, including earlier slots on the current day.

#### Scenario: Earlier today is not offered
- **WHEN** the caller asks for open times today at 1:56 PM
- **THEN** only slots from 2:00 PM onwards are offered

#### Scenario: Booking a passed slot
- **WHEN** the agent tries to book today's 10:30 AM slot at 1:56 PM
- **THEN** no booking is stored and the agent is told the time has passed

### Requirement: Spoken slot times
The system SHALL return each open slot with both a 24-hour time for booking and a spoken form for reading aloud.

#### Scenario: Slot formats
- **WHEN** open slots are listed
- **THEN** a 9:30 slot is returned as time `09:30` and spoken form "nine thirty AM"
