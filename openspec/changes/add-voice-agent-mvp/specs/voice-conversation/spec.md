# Spec Delta

## Purpose

Lets a person hold a natural spoken conversation with the agent from a web browser on the same machine, without installing a client or paying for media infrastructure.

## ADDED Requirements

### Requirement: Browser voice session
The system SHALL serve a local web page from which a user can start a voice session using their microphone and speakers, with no account or paid media server.

#### Scenario: Start a session
- **WHEN** the user runs the start command and opens the printed local URL, then clicks connect and grants microphone access
- **THEN** a voice session is established and the agent's audio plays in the browser

### Requirement: Agent greets first
The system SHALL have the agent speak a short greeting as soon as a session connects, before the user says anything.

#### Scenario: Greeting on connect
- **WHEN** a session connects
- **THEN** the agent speaks a greeting that states what it can help with

### Requirement: Turn-taking
The system SHALL decide that the user has finished speaking from the audio itself, so that short pauses mid-sentence do not trigger a reply.

#### Scenario: Pause inside a sentence
- **WHEN** the user pauses briefly in the middle of a sentence and then continues
- **THEN** the agent does not reply until the user has finished the sentence

#### Scenario: End of turn
- **WHEN** the user finishes speaking
- **THEN** the agent begins its reply without the user pressing anything

### Requirement: Interruptions
The system SHALL stop the agent's speech when the user starts talking over it, and respond to what the user said.

#### Scenario: User barges in
- **WHEN** the agent is speaking and the user starts speaking
- **THEN** the agent's audio stops and the agent responds to the new user speech

### Requirement: Speakable replies
The system SHALL produce replies suited to speech: short, with no markdown, lists, emojis or URLs read aloud.

#### Scenario: Reply format
- **WHEN** the agent answers any question
- **THEN** the reply contains no markdown symbols, bullet lists or emojis

### Requirement: Latency reporting
The system SHALL log, for each agent turn, the time from the end of the user's speech to the start of the agent's audio.

#### Scenario: Latency in logs
- **WHEN** the agent replies to a user turn
- **THEN** the console log shows that turn's response latency in milliseconds
