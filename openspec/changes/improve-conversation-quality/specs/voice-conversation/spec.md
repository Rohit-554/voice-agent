# Spec Delta

## ADDED Requirements

### Requirement: Time-aware greeting
The system SHALL give the agent the current local time so greetings and relative times match the clock.

#### Scenario: Afternoon greeting
- **WHEN** a session starts at 2 PM
- **THEN** the agent does not say "good morning"

### Requirement: Speech-safe output
The system SHALL remove markdown, LaTeX, and bracketed or parenthetical asides from agent text before it is spoken, and SHALL read phone numbers digit by digit.

#### Scenario: LaTeX in a reply
- **WHEN** the LLM produces `\(\sin\theta\)` in a reply
- **THEN** no backslash commands or delimiters are spoken

#### Scenario: Stage direction
- **WHEN** the LLM produces "(Waiting for the caller's phone number)"
- **THEN** nothing of it is spoken

### Requirement: Caller details are asked, not assumed
The system SHALL ask for the patient's name explicitly and SHALL NOT treat other words in the conversation as a name.

#### Scenario: Misheard word
- **WHEN** the transcript reads "book Mia appointment" and no name has been given
- **THEN** the agent asks for the patient's name

### Requirement: Phone number collection
The system SHALL let the caller give a phone number in parts, acknowledging partial numbers briefly, and SHALL read the full number back in groups before booking.

#### Scenario: Number given in pieces
- **WHEN** the caller pauses after the first four digits
- **THEN** the agent replies only with a short prompt to continue

### Requirement: Off-topic requests
The system SHALL decline every request unrelated to the clinic, including easy general-knowledge or maths questions, in one short sentence that offers help with appointments.

#### Scenario: Maths question
- **WHEN** the caller asks "what is sin theta plus cos theta"
- **THEN** the agent declines in one sentence and does not answer it

### Requirement: Clinic information
The system SHALL answer basic questions about the clinic (services, hours, location) from an editable information section, and refer medical advice to a doctor.

#### Scenario: Services question
- **WHEN** the caller asks what treatments the clinic offers
- **THEN** the agent lists the services from the information section

### Requirement: Holding line during tool calls
The system SHALL speak a short holding line when it starts a tool call.

#### Scenario: Booking
- **WHEN** the agent calls the booking tool
- **THEN** the caller hears a short line such as "One moment" before the result

### Requirement: One question per reply
The system SHALL end a spoken reply at its first question and SHALL NOT speak or record any text the model writes after it, so the agent never answers on the caller's behalf.

#### Scenario: Model writes past its question
- **WHEN** the model replies "May I have the phone number? Yes. One moment."
- **THEN** the caller hears only "May I have the phone number?"
