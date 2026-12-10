# Spec Delta

## Purpose

Gives the agent a realistic example job, a clinic receptionist booking appointments, so developers can see tool calling end to end and replace it with their own tools.

## ADDED Requirements

### Requirement: List open slots
The system SHALL let the agent look up open appointment slots for a requested date, returning only slots that are within clinic hours and not already booked.

#### Scenario: Open slots for a date
- **WHEN** the user asks what times are free on a given date
- **THEN** the agent reads back open slots for that date and none that are already booked

#### Scenario: Clinic closed
- **WHEN** the user asks about a date when the clinic is closed
- **THEN** the agent says the clinic is closed that day and offers the next open day

### Requirement: Book an appointment
The system SHALL let the agent book a slot for a named patient with a phone number, after the agent has confirmed the details aloud with the user.

#### Scenario: Successful booking
- **WHEN** the user confirms a free slot, their name and phone number
- **THEN** the booking is stored and the agent confirms the date and time

#### Scenario: Slot taken
- **WHEN** the user tries to book a slot that is no longer free
- **THEN** no booking is stored and the agent offers other open slots

### Requirement: Persistent local storage
The system SHALL store bookings in a local database file that survives restarts and is created automatically on first run.

#### Scenario: Booking survives restart
- **WHEN** a booking is made and the agent is restarted
- **THEN** that slot is reported as booked
