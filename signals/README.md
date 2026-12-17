# signals

The CAN signal catalog for the simulated vehicle, in [DBC format](https://github.com/cantools/cantools). It is the single source of truth: the simulator, diagnostic service, bridge and tests all read `ev.dbc`.

**Phase 1.** Messages: `BMS_Status`, `BMS_CellStats`, `Thermal_Status`, `Drive_Status`, `Charger_Status`, `VCU_Alerts`.
