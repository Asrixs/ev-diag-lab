# Spec Delta

## Purpose

Produces plausible, deterministic CAN traffic for a simulated electric vehicle, so diagnostics, UI and validation have something real-looking to work with.

## ADDED Requirements

### Requirement: Transmit every catalog message cyclically
The simulator SHALL transmit every message in the signal catalog repeatedly, at that message's declared cycle time.

#### Scenario: Message rates in simulated time
- **GIVEN** the simulator runs a scenario for 10 seconds of simulated time
- **WHEN** the frames on the bus are counted per message
- **THEN** each message appears 10000 / cycle_time_ms times, plus or minus one

### Requirement: Selectable CAN interface
The simulator SHALL run on either a Linux SocketCAN interface or an in-process virtual bus, chosen at start-up without code changes.

#### Scenario: Virtual bus without kernel support
- **WHEN** the simulator is started with the virtual interface on a machine without SocketCAN
- **THEN** it runs and its frames can be received by another client on the same virtual channel

#### Scenario: SocketCAN on vcan0
- **GIVEN** a Linux machine with an active `vcan0` interface
- **WHEN** the simulator is started with the socketcan interface on channel `vcan0`
- **THEN** its frames are visible to `candump vcan0`

### Requirement: Deterministic fast mode
In fast mode, the simulator SHALL advance simulated time as fast as possible, and the same scenario SHALL produce the same sequence of frames on every run.

#### Scenario: Two identical runs
- **WHEN** the `city_drive` scenario is run twice in fast mode
- **THEN** both runs produce identical frame IDs, payloads and simulated timestamps, in the same order

### Requirement: City drive scenario
The simulator SHALL provide a `city_drive` scenario that starts and ends at standstill and never exceeds 50 km/h.

#### Scenario: City drive speed envelope
- **WHEN** the `city_drive` scenario is run to completion
- **THEN** the first and last reported vehicle speed are 0 km/h, and no reported speed exceeds 50 km/h

### Requirement: Physically plausible battery behaviour
While the vehicle drives, the simulator SHALL draw current from the pack, so that state of charge decreases and pack voltage sags under load.

#### Scenario: Energy is consumed
- **WHEN** the `city_drive` scenario is run to completion
- **THEN** the final state of charge is lower than the initial state of charge

#### Scenario: Voltage sags under load
- **GIVEN** two moments with the same state of charge
- **WHEN** the pack current is higher at the second moment
- **THEN** the reported pack voltage is lower at the second moment

### Requirement: Values stay within catalog ranges
Every signal value the simulator transmits SHALL lie within the minimum and maximum declared in the signal catalog.

#### Scenario: No out-of-range values
- **WHEN** every frame from a complete `city_drive` run is decoded
- **THEN** every signal value lies within its catalog range
