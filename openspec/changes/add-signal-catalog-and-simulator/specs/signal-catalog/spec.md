# Spec Delta

## Purpose

Defines the CAN messages and signals of the simulated vehicle. It is the single contract that the simulator, diagnostics, UI and validation all rely on.

## ADDED Requirements

### Requirement: Catalog defines the core vehicle messages
The signal catalog SHALL define the messages `Drive_Status`, `BMS_Status`, `BMS_CellStats`, `Thermal_Status`, `Charger_Status` and `VCU_Alerts`, each with a unique frame ID.

#### Scenario: All core messages are present
- **WHEN** the catalog is loaded
- **THEN** it contains exactly these six message names, and no two messages share a frame ID

### Requirement: Messages fit classic CAN
Every message SHALL use a standard 11-bit frame ID and a payload of at most 8 bytes.

#### Scenario: Frame limits respected
- **WHEN** the catalog is loaded
- **THEN** every frame ID is at most 0x7FF and every message length is at most 8 bytes

### Requirement: Every message declares a cycle time
Every message SHALL declare the interval, in milliseconds, at which it is transmitted.

#### Scenario: Cycle time available
- **WHEN** a component reads a message definition from the catalog
- **THEN** a positive cycle time in milliseconds is available for that message

### Requirement: Every signal declares unit and range
Every numeric signal SHALL declare a minimum and a maximum value, and every physical quantity SHALL declare its unit.

#### Scenario: Pack voltage is fully described
- **WHEN** the signal `PackVoltage` is read from the catalog
- **THEN** its unit is `V` and it has a minimum and a maximum value

### Requirement: Values survive an encode/decode round trip
Any value within a signal's range SHALL decode back to the original value, within that signal's resolution, after being encoded into a frame.

#### Scenario: Round trip within resolution
- **GIVEN** a value for every signal of a message, each within its range
- **WHEN** the message is encoded into a frame and decoded again
- **THEN** every decoded value differs from the original by no more than half the signal's resolution
