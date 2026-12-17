# Architecture

## Data flow

1. **Simulator** (`simulator/`) models a vehicle: driving, battery, thermal system. It encodes its state into CAN frames using the signal catalog in `signals/ev.dbc` and sends them cyclically (for example every 10 ms or 100 ms, depending on the message).
2. **CAN bus.** On Linux this is a virtual SocketCAN interface (`vcan0`), so standard tools like `candump` work. In unit tests and CI, `python-can`'s in-process `virtual` interface is used, so tests run on any OS.
3. **Diagnostic service** (`diag/`) decodes frames back into named signals, evaluates alert rules (threshold, debounce, hysteresis), and runs diagnostic routines (step-by-step tests as state machines).
4. **Bridge** (`bridge/`) streams decoded signals and alerts to the UI over WebSocket. It is written in Python first and rewritten in Rust in phase 7.
5. **UI** (`ui/`) shows live signals, an alert timeline, routine progress, and record & replay.
6. **Validation** (`validation/`) drives the simulator with fault injection and asserts that the right alerts and routine outcomes appear. It runs in CI and exports metrics.

## Key principle: one signal catalog

`signals/ev.dbc` is the single source of truth. The simulator, diagnostic service, bridge and tests all read it. Renaming or rescaling a signal happens in one place.

## Decisions

Architecture decisions are recorded as ADRs in [`adr/`](adr/).
