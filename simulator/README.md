# simulator

Python vehicle simulator. It models driving, battery and thermal behaviour, encodes its state into CAN frames using `signals/ev.dbc`, and sends them cyclically on a CAN bus (`vcan0` on Linux, or a virtual bus in tests). It supports scenarios (e.g. `city_drive`) and fault injection.

**Phase 1** (fault injection: phase 4).
