# Design

## Context

The repo has only a skeleton. See proposal.md for the motivation and specs/ for the required behaviour. Development happens in WSL2/Linux, while CI runs on Ubuntu without the `vcan` kernel module. The owner is learning CAN, DBC files and physical modelling in this change, so the design keeps every piece small and explainable.

## Goals / Non-Goals

**Goals:**
- A catalog that is realistic in shape (IDs, scaling, cycle times) and easy to read.
- A vehicle model built from simple, separately testable physics steps.
- Deterministic runs, so tests can assert exact behaviour.

**Non-Goals:**
- Accurate physics. The model only needs to be plausible and explainable, not validated against a real vehicle.
- Regenerative braking, charging sessions and fault injection (later changes).
- Real-time guarantees. Python timing jitter is acceptable on `vcan0`.

## Decisions

### 1. Catalog contents

The table lists the messages and their minimum set of signals. **Choosing the bit layout, scale and offset is part of the owner's exercise.** The constraint: every signal fits its range with at least the stated resolution, inside 8 bytes per message.

| Message | ID | Cycle | Signals (unit, range, resolution) |
|---|---|---|---|
| `Drive_Status` | 0x100 | 100 ms | `VehicleSpeed` (km/h, 0–250, 0.01) · `GearState` (enum P/R/N/D) · `AccelPedalPos` (%, 0–100, 0.5) |
| `BMS_Status` | 0x110 | 100 ms | `PackVoltage` (V, 0–500, 0.1) · `PackCurrent` (A, −500–500, 0.1, signed) · `StateOfCharge` (%, 0–100, 0.1) |
| `BMS_CellStats` | 0x111 | 1000 ms | `CellVoltageMin` / `CellVoltageMax` (mV, 2500–4300, 1) · `CellTempMin` / `CellTempMax` (°C, −40–100, 1) |
| `Thermal_Status` | 0x120 | 1000 ms | `CoolantTempInlet` / `CoolantTempOutlet` / `CabinTemp` / `AmbientTemp` (°C, −40–100, 0.5) · `CoolantPumpSpeed` (%, 0–100, 1) |
| `Charger_Status` | 0x130 | 1000 ms | `ChargeState` (enum Idle/Connected/Charging/Complete/Fault) · `ChargePower` (kW, 0–350, 0.1) |
| `VCU_Alerts` | 0x140 | 1000 ms | `AlertCounter` (0–15, rolling) · flag bits `HvIsolationWarn`, `CoolantTempHigh`, `CellImbalance` (all 0 for now) |

Lower IDs win bus arbitration, which is why driving and battery messages get the lowest IDs. Cycle times are stored in the DBC with the standard `GenMsgCycleTime` attribute, so they live in the catalog and not in code. Signals are little-endian (Intel byte order).

*Alternative considered:* one big message per subsystem. Rejected: it would not fit in 8 bytes, and real networks split messages by update rate.

### 2. Package layout: uv workspace member

`simulator/` becomes its own package `evsim` (src layout, its own `pyproject.toml`) and a member of a uv workspace at the root. Later services (`diag`, `bridge`) follow the same pattern and share one lockfile.

*Alternative considered:* one flat package for everything. Rejected: the boundaries between components would blur, and the Rust/C parts later need separate builds anyway.

### 3. Model as pure functions

`step(state, inputs, dt) -> new_state` is a pure function: no I/O, no clock, no randomness. The vehicle model is split into small functions (speed tracking, power demand, battery current, SoC, voltage, temperature), each with its own unit tests. These are the owner's `TODO(human)` blocks.

Suggested simple physics, explained in the TODO blocks:
- speed follows the scenario's target speed, limited by a maximum acceleration and deceleration;
- road power = (mass × acceleration + rolling resistance + aerodynamic drag) × speed, divided by drivetrain efficiency (traction only, no regen);
- current = power / voltage; SoC decreases by current × dt / capacity;
- pack voltage = open-circuit voltage(SoC) − current × internal resistance;
- temperature rises with I²R heating and falls with coolant cooling towards the coolant temperature.

### 4. Simulated clock and scheduler

A scheduler owns a simulated clock in integer milliseconds. Each tick it advances the model and sends every message whose cycle time divides the current time. **Fast mode** runs ticks back to back, which makes runs deterministic. **Real-time mode** sleeps between ticks to match the wall clock, for `vcan0` and the UI.

*Alternative considered:* one thread per message with `python-can`'s periodic send tasks. Rejected: timing would depend on the OS, so tests could not assert exact frame counts.

### 5. Bus abstraction

`make_bus(interface, channel)` wraps `python-can`. The interface is `virtual` (default in tests and CI) or `socketcan` (WSL/Linux). It is set by the CLI flags `--interface` and `--channel` or the environment variables `EVSIM_INTERFACE` and `EVSIM_CHANNEL`. Nothing else in the code knows which bus is used.

### 6. Encoding with cantools

State is mapped to signal values and encoded with `cantools`, using `signals/ev.dbc` loaded once at start-up. Values are clamped to the catalog range before encoding, and a clamp is logged as a warning, so a model bug is visible but never crashes the bus.

## Risks / Trade-offs

- [`vcan` may be missing from the WSL2 kernel] → Everything except the final manual check works on the virtual bus. Fallback options: a custom WSL kernel, a Linux VM, or a Raspberry Pi.
- [Python timing jitter in real-time mode] → Acceptable for a simulator. Tests use fast mode only.
- [Clamping could hide model bugs] → Each clamp logs a warning, and a test asserts that a full `city_drive` run produces no clamp warnings.
- [Toy physics could look naive to reviewers] → The README states the simplifications explicitly, with the parameter values and their sources.

## Open Questions

- Vehicle parameters (mass, drag coefficient, pack capacity): pick round, plausible values and cite a public source in the simulator README. These can change without affecting the specs.
