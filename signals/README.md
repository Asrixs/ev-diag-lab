# signals

The CAN signal catalog of the simulated vehicle, [`ev.dbc`](ev.dbc). It is the **single source of truth**: the simulator, diagnostic service, bridge and tests all read this file. Renaming or rescaling a signal happens here and nowhere else.

## Concepts in 2 minutes

A **CAN frame** has an **ID** (11 bits, e.g. `0x110`) and up to **8 bytes** of data. The ID says *what* the data is, and a lower ID wins when two nodes talk at once. The bytes themselves are just numbers, so a **DBC file** describes how to unpack them into named physical values. Each such value is a **signal**.

A signal is stored as an unsigned or signed integer, the **raw value**, somewhere in the 64 data bits. You turn it into a physical value like this:

```
physical = raw × scale + offset          raw = (physical − offset) / scale
```

Example: `PackVoltage` uses scale `0.1`. A pack voltage of 398.4 V is sent as raw `3984`.

## Reading a signal line

```
 SG_ PackCurrent : 16|16@1- (0.1,0) [-500|500] "A" DIAG
     │             │  │ │ │  │   │   │          │   └ receiving node(s)
     │             │  │ │ │  │   │   │          └ unit (plain ASCII, so "degC" not a degree sign)
     │             │  │ │ │  │   │   └ minimum | maximum physical value
     │             │  │ │ │  │   └ offset
     │             │  │ │ │  └ scale (= resolution)
     │             │  │ │ └ + unsigned, - signed (two's complement)
     │             │  │ └ 1 = little-endian (Intel), used for every signal here
     │             │  └ length in bits
     │             └ start bit (0 = lowest bit of byte 0)
     └ signal name
```

The message line above it: `BO_ 272 BMS_Status: 8 BMS` means ID 272 (= `0x110`), named `BMS_Status`, 8 bytes long, sent by node `BMS`.

The cycle time lives in an attribute: `BA_ "GenMsgCycleTime" BO_ 272 100;`, which means "send every 100 ms".

## How many bits does a signal need?

```
steps = (maximum − minimum) / resolution          bits = ceil(log2(steps + 1))
```

`PackVoltage`: (500 − 0) / 0.1 = 5000 steps, which needs 13 bits. The example uses 16 so it starts on a byte boundary. That wastes 3 bits but makes the layout easy to read in `candump`.

A range that goes below zero needs either a **signed** signal (`@1-`, like `PackCurrent`) or an **offset**. Temperatures usually use an offset: with offset −40 and scale 1, raw 0 means −40 °C, so the raw value never goes negative.

## Tools

```bash
uv run python -m cantools dump signals/ev.dbc      # draw every message's bit layout
uv run pytest signals -v                            # check the catalog against the design
candump vcan0 | uv run python -m cantools decode signals/ev.dbc   # decode live traffic
```

## Your turn: tasks 2.2 and 2.3

`Drive_Status` and `BMS_Status` are worked examples. Add the other four messages from the table in [`design.md`](../openspec/changes/add-signal-catalog-and-simulator/design.md). The tests in `signals/tests/` tell you exactly what is still missing or wrong. They are green when you are done.

Hints:
1. **One message at a time.** Add `BO_` + `SG_` lines, a `BA_ "GenMsgCycleTime"` line and `CM_` comments. Then run `uv run pytest signals -v` and `cantools dump` before moving on.
2. **Senders:** `BMS_CellStats` is sent by `BMS`, `Thermal_Status` by `TCU`, `Charger_Status` by `OBC`, and `VCU_Alerts` by `VCU`.
3. **Temperatures:** compute the bits you need with the formula above. Work out which offset makes −40 °C come out as raw 0.
4. **Enums and flags:** `ChargeState` needs a `VAL_` line like `GearState` has. A yes/no flag needs just 1 bit.
5. **No overlaps:** two signals may not use the same bits. The tests load the file in strict mode and tell you which signals collide.
6. Stuck? First read the test's error message, then ask Claude for a *hint* rather than the answer.

## Signal reference (task 2.4)

| Message | Signal | Unit | Range | Resolution | Notes |
|---|---|---|---|---|---|
| `Drive_Status` (0x100, 100 ms) | `VehicleSpeed` | km/h | 0 to 250 | 0.01 | |
| | `GearState` | | 0 to 3 | 1 | P, R, N, D |
| | `AccelPedalPos` | % | 0 to 100 | 0.5 | 0 = released |
| `BMS_Status` (0x110, 100 ms) | `PackVoltage` | V | 0 to 500 | 0.1 | |
| | `PackCurrent` | A | −500 to 500 | 0.1 | positive = discharging |
| | `StateOfCharge` | % | 0 to 100 | 0.1 | |
| _add the remaining messages here_ | | | | | |
