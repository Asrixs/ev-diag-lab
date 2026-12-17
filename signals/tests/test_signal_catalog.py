"""Contract tests for the CAN signal catalog (signals/ev.dbc).

These tests encode the catalog table from the OpenSpec design
(openspec/changes/add-signal-catalog-and-simulator/design.md). They check *what*
each message and signal must offer. They do not check *how* you lay out the bits:
bit positions, scale and offset are yours to choose, as long as every signal
covers its range at its required resolution and the message fits in 8 bytes.

Run only these tests:   uv run pytest signals -v
See a message layout:   uv run python -m cantools dump signals/ev.dbc
"""

from __future__ import annotations

from pathlib import Path

import cantools
import pytest
from cantools.database.can import Database, Message

DBC_PATH = Path(__file__).resolve().parent.parent / "ev.dbc"

# message name -> (frame ID, cycle time in ms)
EXPECTED_MESSAGES: dict[str, tuple[int, int]] = {
    "Drive_Status": (0x100, 100),
    "BMS_Status": (0x110, 100),
    "BMS_CellStats": (0x111, 1000),
    "Thermal_Status": (0x120, 1000),
    "Charger_Status": (0x130, 1000),
    "VCU_Alerts": (0x140, 1000),
}

# message name -> signal name -> (unit, minimum, maximum, required resolution)
# Units are plain ASCII ("degC" instead of a degree sign): DBC files are not UTF-8.
EXPECTED_SIGNALS: dict[str, dict[str, tuple[str, float, float, float]]] = {
    "Drive_Status": {
        "VehicleSpeed": ("km/h", 0, 250, 0.01),
        "GearState": ("", 0, 3, 1),
        "AccelPedalPos": ("%", 0, 100, 0.5),
    },
    "BMS_Status": {
        "PackVoltage": ("V", 0, 500, 0.1),
        "PackCurrent": ("A", -500, 500, 0.1),
        "StateOfCharge": ("%", 0, 100, 0.1),
    },
    "BMS_CellStats": {
        "CellVoltageMin": ("mV", 2500, 4300, 1),
        "CellVoltageMax": ("mV", 2500, 4300, 1),
        "CellTempMin": ("degC", -40, 100, 1),
        "CellTempMax": ("degC", -40, 100, 1),
    },
    "Thermal_Status": {
        "CoolantTempInlet": ("degC", -40, 100, 0.5),
        "CoolantTempOutlet": ("degC", -40, 100, 0.5),
        "CabinTemp": ("degC", -40, 100, 0.5),
        "AmbientTemp": ("degC", -40, 100, 0.5),
        "CoolantPumpSpeed": ("%", 0, 100, 1),
    },
    "Charger_Status": {
        "ChargeState": ("", 0, 4, 1),
        "ChargePower": ("kW", 0, 350, 0.1),
    },
    "VCU_Alerts": {
        "AlertCounter": ("", 0, 15, 1),
        "HvIsolationWarn": ("", 0, 1, 1),
        "CoolantTempHigh": ("", 0, 1, 1),
        "CellImbalance": ("", 0, 1, 1),
    },
}

# Enum signals must name their values in the DBC (a VAL_ table).
EXPECTED_CHOICES: dict[str, dict[str, list[str]]] = {
    "Drive_Status": {"GearState": ["P", "R", "N", "D"]},
    "Charger_Status": {"ChargeState": ["Idle", "Connected", "Charging", "Complete", "Fault"]},
}


@pytest.fixture(scope="module")
def db() -> Database:
    # strict=True makes cantools reject overlapping signals and signals that
    # do not fit inside the message, so layout mistakes fail loudly.
    return cantools.database.load_file(DBC_PATH, strict=True)


def get_message(db: Database, name: str) -> Message:
    try:
        return db.get_message_by_name(name)
    except KeyError:
        pytest.fail(f"Message {name} is not in signals/ev.dbc yet. See the design table.")


# --- Whole-catalog rules ---------------------------------------------------


def test_frame_ids_are_unique(db: Database) -> None:
    ids = [message.frame_id for message in db.messages]
    assert len(ids) == len(set(ids)), f"Duplicate frame IDs: {sorted(ids)}"


def test_no_unexpected_messages(db: Database) -> None:
    unexpected = {message.name for message in db.messages} - EXPECTED_MESSAGES.keys()
    assert not unexpected, f"Messages not in the design: {unexpected}"


def test_messages_fit_classic_can(db: Database) -> None:
    for message in db.messages:
        assert not message.is_extended_frame, f"{message.name} must use an 11-bit ID"
        assert message.frame_id <= 0x7FF, f"{message.name} ID is above 0x7FF"
        assert message.length <= 8, f"{message.name} is longer than 8 bytes"


# --- Per-message rules -----------------------------------------------------


@pytest.mark.parametrize("name", EXPECTED_MESSAGES)
def test_message_id_and_cycle_time(db: Database, name: str) -> None:
    frame_id, cycle_ms = EXPECTED_MESSAGES[name]
    message = get_message(db, name)
    assert message.frame_id == frame_id, f"{name}: expected ID {frame_id:#x}"
    assert message.cycle_time == cycle_ms, (
        f'{name}: expected cycle time {cycle_ms} ms (BA_ "GenMsgCycleTime")'
    )


@pytest.mark.parametrize("name", EXPECTED_MESSAGES)
def test_signals_have_unit_range_and_resolution(db: Database, name: str) -> None:
    message = get_message(db, name)
    actual = {signal.name: signal for signal in message.signals}
    expected = EXPECTED_SIGNALS[name]

    missing = expected.keys() - actual.keys()
    assert not missing, f"{name} is missing signals: {sorted(missing)}"

    for signal_name, (unit, minimum, maximum, resolution) in expected.items():
        signal = actual[signal_name]
        assert (signal.unit or "") == unit, f"{signal_name}: unit should be {unit!r}"
        assert signal.minimum == minimum, f"{signal_name}: minimum should be {minimum}"
        assert signal.maximum == maximum, f"{signal_name}: maximum should be {maximum}"
        assert signal.scale <= resolution, (
            f"{signal_name}: scale {signal.scale} is coarser than the required {resolution}"
        )
        if minimum < 0 and signal.offset == 0:
            assert signal.is_signed, (
                f"{signal_name}: negative values need a signed signal or an offset"
            )


@pytest.mark.parametrize("name", EXPECTED_CHOICES)
def test_enum_signals_name_their_values(db: Database, name: str) -> None:
    message = get_message(db, name)
    for signal_name, labels in EXPECTED_CHOICES[name].items():
        signal = message.get_signal_by_name(signal_name)
        assert signal.choices, f"{signal_name} needs a VAL_ table"
        actual = [str(signal.choices[i]) for i in range(len(labels))]
        assert actual == labels, f"{signal_name}: values should be {labels}"


@pytest.mark.parametrize("name", EXPECTED_MESSAGES)
def test_values_survive_round_trip(db: Database, name: str) -> None:
    """Encode the minimum, maximum and middle of every signal, decode, compare."""
    message = get_message(db, name)
    for point in ("minimum", "middle", "maximum"):
        values = {}
        for signal in message.signals:
            if point == "middle":
                steps = round((signal.maximum - signal.minimum) / 2 / signal.scale)
                values[signal.name] = signal.minimum + steps * signal.scale
            else:
                values[signal.name] = getattr(signal, point)

        try:
            frame = message.encode(values)
        except Exception as error:  # cantools raises several error types here
            pytest.fail(
                f"{name}: encoding every signal at its {point} failed ({error}). "
                "Usually a signal has too few bits for its range, or is unsigned "
                "while its range goes below zero."
            )
        decoded = message.decode(frame, decode_choices=False)

        for signal in message.signals:
            tolerance = signal.scale / 2 + 1e-9
            difference = abs(decoded[signal.name] - values[signal.name])
            assert difference <= tolerance, (
                f"{signal.name} at its {point}: sent {values[signal.name]}, "
                f"got back {decoded[signal.name]}. Is the bit length big enough?"
            )
