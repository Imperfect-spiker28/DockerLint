# DockerLint

Zero-dependency `Dockerfile` and `.dockerignore` security and best-practice linter for CI/CD.

## Rules

- `DL001` (`HIGH`) — Base image uses `:latest` or omits an explicit tag.
- `DL002` (`HIGH`) — Container runs as `root` (missing non-root `USER` instruction).
- `DL003` (`MEDIUM`) — `ADD` used instead of `COPY` for local files.
- `DL004` (`MEDIUM`) — `apt-get install` missing `--no-install-recommends` or `/var/lib/apt/lists/*` cleanup.
- `DL005` (`HIGH`) — Unverified remote script piped to shell (`curl ... | sh` / `wget ... | bash`).
- `DL006` (`LOW`) — Missing `.dockerignore` alongside `Dockerfile`.

## Installation

```bash
pip install -e .
```

## Usage

```bash
dockerlint check examples/Dockerfile --fail-on high --json
```
