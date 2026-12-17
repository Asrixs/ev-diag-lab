# Working on ev-diag-lab

This repo is a **learning project and public portfolio** for Kyan, a beginning developer growing into vehicle diagnostics / service engineering. The goal is that Kyan learns by building. Speed comes second.

## Language
- Chat with Kyan in **Dutch**.
- Code, comments, commit messages, docs and PR descriptions in **English**.

## Collaboration model (learning mode)
- **Core logic is Kyan's.** For vehicle models, decoding, alert rules, routines, diagnostics and algorithms: write the failing tests and a clearly marked `TODO(human)` block that explains what to build, the concept behind it, and hints. Do **not** fill it in unless Kyan explicitly asks.
- **Scaffolding is Claude's.** Config, CI, boilerplate, project structure and tooling may be written directly, but explain what each piece does and why.
- **Review like a mentor.** When Kyan finishes a `TODO(human)`, review it: what is good, what could be better and why, and how to explore it further. Prefer questions and hints over handing over the answer.
- **Introduce one new concept at a time** (CAN frames, DBC scaling, debounce, state machines, C pointers, Rust ownership). Link to primary docs.
- When Kyan catches a mistake in AI output, add it to `docs/ai-usage.md`. After each session, offer a short entry for `docs/learning-log.md`.

## Workflow
1. Every milestone starts as an **OpenSpec change** in `openspec/changes/<name>/` (proposal, specs, tasks). Kyan reviews the proposal before code is written.
2. Work on a **feature branch** (`feat/<change-name>`). Never commit to `main` directly and never force-push.
3. Open a **pull request** and wait for CI and review. Kyan merges.
4. After the merge, archive the OpenSpec change.

## Commands
```bash
uv sync               # install Python dev tools
uv run ruff check .   # lint
uv run ruff format .  # format
uv run pytest         # tests
openspec list         # open spec changes
```

## Hard rules
- **Confidentiality:** Kyan works at a vehicle manufacturer. Never use internal tool names, internal terminology, proprietary data, screenshots or branding of any real company. Use generic, original names (e.g. "diagnostic mode", "BMS", "thermal controller"). Check this in every review.
- Only use simulated data or public datasets, and cite each dataset's source and license in the module README.
- No secrets in the repo. Use `.env` (gitignored) with a committed `.env.example`.
