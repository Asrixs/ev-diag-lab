# ADR 0001: Monorepo, Python first, SocketCAN with a virtual fallback

- **Status:** accepted
- **Date:** 2026-12-17

## Context

The project spans a simulator, a diagnostic service, a web UI, validation, and later C and Rust components. They all share one signal catalog. The author is learning several of these languages along the way.

## Decision

- **One monorepo.** The signal catalog, every component and the CI live together, so a change to a signal and all its consumers lands in one pull request.
- **Python first** for the simulator, diagnostics and the first bridge, because it is the language the author knows best. C (battery onboard check) and Rust (bridge) come in later phases, each with its own learning goal.
- **SocketCAN (`vcan0`) on Linux/WSL2** for realistic tooling (`candump`, `cansend`), with `python-can`'s `virtual` interface for unit tests and CI so tests run anywhere.
- **uv** for Python dependency management, **ruff** for lint and format, **pytest** for tests.

## Consequences

- Development happens in WSL2 or Linux. CI runs on Ubuntu.
- Components need a bus abstraction, so the interface (virtual or socketcan) is configuration, not code.
