# ev-diag-lab

**An open-source lab for electric-vehicle diagnostics:** a simulated EV that talks over a CAN bus, a diagnostic service that turns raw signals into alerts and guided routines, a web UI for technicians, and an automated validation pipeline that proves it all keeps working.

> Independent learning project. Not affiliated with any vehicle manufacturer. All vehicle data is simulated or comes from public datasets.

## Why

When a car has a problem, a technician needs to know **what is wrong, why, and what to do next**, quickly and correctly the first time. This repo builds the full chain behind that, end to end:

```mermaid
flowchart LR
    SIM["Vehicle simulator<br/>(Python)"] -- "CAN frames<br/>(vcan / virtual bus)" --> DIAG["Diagnostic service<br/>decoder · alerts · routines"]
    FAULT["Fault injection"] --> SIM
    DIAG -- "WebSocket" --> UI["Diagnostic UI<br/>(React + TypeScript)"]
    VAL["Validation pipeline<br/>(pytest + CI)"] --> SIM
    VAL --> DIAG
    DIAG --> MET["Metrics<br/>(Prometheus / Grafana)"]
```

## Roadmap

| Phase | What | Status |
|---|---|---|
| 0 | Repo, CI, dev environment (WSL2 + SocketCAN) | 🚧 in progress |
| 1 | Signal catalog (`signals/ev.dbc`) + vehicle simulator | ⏳ planned |
| 2 | Diagnostic service: decoding, alert rules (threshold, debounce, hysteresis) | ⏳ planned |
| 3 | Diagnostic UI: live signals, alert timeline, record & replay | ⏳ planned |
| 4 | Diagnostic routines + automated validation and metrics | ⏳ planned |
| 5 | HV battery module: KPIs on public cell data, onboard check in C | ⏳ planned |
| 6 | Thermal module: heat pump / coolant loop under extreme climates | ⏳ planned |
| 7 | Rust CAN-to-WebSocket bridge | ⏳ planned |

Every phase is specified first as an [OpenSpec](https://github.com/Fission-AI/OpenSpec) change in [`openspec/`](openspec/), then built on a feature branch and merged through a reviewed pull request.

## Repository layout

| Path | Contents |
|---|---|
| [`signals/`](signals/) | The CAN signal catalog (DBC) shared by every component |
| [`simulator/`](simulator/) | Vehicle model, scenarios and fault injection |
| [`diag/`](diag/) | Decoder, alert rules, routines, fault trees |
| [`bridge/`](bridge/) | Streams decoded signals to the UI (Python first, Rust later) |
| [`ui/`](ui/) | Diagnostic web UI |
| [`validation/`](validation/) | Test plans, regression suites, metrics |
| [`battery/`](battery/), [`thermal/`](thermal/) | Domain modules (later phases) |
| [`infra/`](infra/) | Docker Compose, Grafana, Prometheus |
| [`docs/`](docs/) | Architecture, decisions (ADRs), learning log, AI-usage log |

## Development

Requirements: Linux (or WSL2 on Windows), Python 3.12+, [uv](https://docs.astral.sh/uv/).

```bash
uv sync                 # install dev tools
uv run ruff check .     # lint
uv run pytest           # tests
```

## How I use AI on this project

I use AI coding tools to brainstorm, explain unfamiliar concepts and generate scaffolding. Core logic I write myself, test-first. Every AI suggestion gets reviewed, and the mistakes I catch are logged in [`docs/ai-usage.md`](docs/ai-usage.md).

## License

[MIT](LICENSE)
