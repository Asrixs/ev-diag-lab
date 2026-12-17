# Proposal

## Why

Every later part of ev-diag-lab (diagnostics, UI, validation) needs a vehicle that produces realistic CAN traffic. Without a shared signal catalog and a simulator, there is nothing to diagnose. This is phase 1 and the foundation of the whole project.

## What Changes

- Add a **signal catalog** (`signals/ev.dbc`) with six CAN messages covering driving, the HV battery (pack and cell statistics), the thermal system, charging, and vehicle alerts. Every signal has a unit, a range and a resolution. Every message has a cycle time.
- Add a **vehicle simulator** (`simulator/`, Python package `evsim`):
  - a simple, explainable vehicle model (speed, power, pack current, state of charge, pack voltage, temperature);
  - a `city_drive` scenario;
  - cyclic transmission of every catalog message on a CAN bus;
  - a CLI: `evsim run`.
- The simulator runs on Linux SocketCAN (`vcan0`) and on an in-process virtual bus, so tests and CI need no special hardware or kernel modules.
- Update the CI workflow to cover the new package.

## Capabilities

### New Capabilities
- `signal-catalog`: the CAN message and signal definitions that all components share, and the rules every definition must satisfy.
- `vehicle-simulator`: producing plausible, deterministic vehicle CAN traffic from a scenario on a selectable CAN interface.

### Modified Capabilities
_None._ This is the first change.

## Impact

- New: `signals/ev.dbc`, `simulator/` (uv workspace member), tests under `signals/` and `simulator/`.
- New dependencies: `cantools` (DBC parsing and encoding) and `python-can` (CAN bus access).
- Development requires WSL2/Linux with `can-utils` for the end-to-end check on `vcan0`. CI uses the virtual bus.
- Out of scope: decoding and alerts (phase 2), fault injection (phase 4), regenerative braking and charging behaviour (the charger message is sent with idle values for now).
