# Tasks

`[scaffold]` = Claude writes it, with explanation. `[core]` = Kyan writes it, test-first, guided by `TODO(human)` blocks and hints.

## 1. Development environment

- [ ] 1.1 [core] Install WSL2 with Ubuntu 24.04, then `uv` and `can-utils` inside it; clone the repo into the Linux home folder. Verify: `uv run pytest` passes inside WSL.
- [ ] 1.2 [core] Create a virtual CAN interface: `sudo modprobe vcan`, `sudo ip link add dev vcan0 type vcan`, `sudo ip link set up vcan0`. Verify: `cansend vcan0 123#DEADBEEF` appears in `candump vcan0` in a second terminal. If `modprobe` fails, record it in `docs/learning-log.md` and continue on the virtual bus.
- [ ] 1.3 [scaffold] Update the CI actions to versions that run on Node 24. Verify: the CI run has no Node 20 deprecation annotation.

## 2. Signal catalog

- [ ] 2.1 [scaffold] Add `signals/ev.dbc` with `Drive_Status` and `BMS_Status` as worked examples, `signals/README.md` explaining frames, scale and offset, and the catalog tests (names, unique IDs, 8-byte limit, cycle times, units and ranges, round trip). Verify: the tests for these two messages pass, and the tests for the other four fail.
- [ ] 2.2 [core] Add `BMS_CellStats` and `Thermal_Status` to the DBC (choose bit positions, scale and offset). Verify: their catalog tests pass.
- [ ] 2.3 [core] Add `Charger_Status` (with a value table for `ChargeState`) and `VCU_Alerts`. Verify: all catalog tests pass.
- [ ] 2.4 [core] Document every signal (unit, range, resolution) in a table in `signals/README.md`. Verify: Claude's review finds no mismatch with the DBC.

## 3. Simulator package

- [ ] 3.1 [scaffold] Create the uv workspace and the `simulator/` package `evsim` with `cantools` and `python-can`, and extend CI to lint and test it. Verify: `uv run evsim --help` works and CI is green.
- [ ] 3.2 [scaffold] Add the bus factory, catalog loader/encoder (with clamping and warnings) and the simulated-clock scheduler, with tests on the virtual bus. Verify: the scheduler test shows exact frame counts per cycle time.
- [ ] 3.3 [scaffold] Add the vehicle-model stubs with `TODO(human)` blocks, explanations, parameter defaults and failing unit tests. Verify: the model tests fail with clear messages.
- [ ] 3.4 [core] Implement speed tracking with acceleration and deceleration limits. Verify: the speed-tracking tests pass.
- [ ] 3.5 [core] Implement road power, pack current and state-of-charge decrease. Verify: the power and SoC tests pass.
- [ ] 3.6 [core] Implement pack voltage sag (open-circuit voltage minus I·R) and pack temperature change. Verify: the voltage and temperature tests pass.
- [ ] 3.7 [core] Implement the `city_drive` target-speed profile (stops and starts, never above 50 km/h). Verify: the scenario test passes.

## 4. End to end

- [ ] 4.1 [scaffold] Wire up `evsim run --scenario city_drive [--fast] [--interface …] [--channel …]`, with integration tests on the virtual bus for message rates, determinism, ranges and no clamp warnings. Verify: all integration tests pass.
- [ ] 4.2 [core] Run the simulator in WSL on `vcan0` and watch it with `candump vcan0 | python -m cantools decode signals/ev.dbc`. Record a short GIF for the README. Verify: decoded signals change plausibly while driving.
- [ ] 4.3 [core] Add entries to `docs/learning-log.md` and `docs/ai-usage.md`, and update the README roadmap status. Verify: entries are present in the PR.

## Workflow follow-up

- Open a pull request from `feat/add-signal-catalog-and-simulator`. Claude reviews it, Kyan merges after CI is green.
- Archive the change with `/openspec-archive-change` after the merge.
