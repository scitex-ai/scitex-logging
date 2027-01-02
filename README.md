# scitex-logging

<p align="center">
  <a href="https://scitex.ai">
    <img src="docs/scitex-icon-navy-inverted.png" alt="SciTeX" width="80">
  </a>
</p>

<p align="center"><b>Logging utilities for SciTeX — SUCCESS/FAIL log levels, typed exception hierarchy, stdout/stderr file capture.</b></p>

<p align="center">
  <a href="https://scitex-logging.readthedocs.io/">Full Documentation</a> · <code>uv pip install scitex-logging[all]</code>
</p>

<!-- scitex-badges:start -->
<p align="center">
  <a href="https://pypi.org/project/scitex-logging/"><img src="https://img.shields.io/pypi/v/scitex-logging?label=pypi" alt="pypi"></a>
  <a href="https://pypi.org/project/scitex-logging/"><img src="https://img.shields.io/pypi/pyversions/scitex-logging?label=python" alt="python"></a>
  <a href="https://github.com/scitex-ai/scitex-logging/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/scitex-ai/scitex-logging/ci.yml?branch=develop&label=checks" alt="checks"></a>
  <a href="https://codecov.io/gh/scitex-ai/scitex-logging"><img src="https://img.shields.io/codecov/c/github/scitex-ai/scitex-logging/develop?label=cov" alt="coverage"></a>
</p>
<!-- scitex-badges:end -->

---

## Problem and Solution

| # | Problem | Solution |
|---|---------|----------|
| 1 | **stdlib `logging` has only 5 levels** -- experiment scripts want a distinct SUCCESS and FAIL signal that stands out in `grep` | **SUCCESS + FAIL levels added** -- color-coded, level-aware handlers; drop-in compatible with `getLogger(__name__)` |
| 2 | **`raise ValueError("shape mismatch")` loses context** -- every package rolls its own exception hierarchy | **30+ typed exceptions** -- `SciTeXError` root + `ShapeError`, `DTypeError`, `ConfigKeyError`, `PDFDownloadError`, ...; `isinstance(e, DataError)` catches the whole class |
| 3 | **Tee stdout-to-file is a recipe** -- every script implements it differently | **`tee(sys, sdir="run-output")`** -- copies stdout and stderr to separate files |

## Installation

```bash
pip install scitex-logging
```

## Quick Start

Send a warning about an invented missing reading to the terminal.

```bash
pip install scitex-logging
```

Copy this into `example.py` and run `python example.py`.

```python
from scitex_logging import getLogger

getLogger("example").warning("Missing reading in the example.")
```

The terminal shows:

```text
WARN: Missing reading in the example.
```

Tested with 0.3.0.

## 1 Interfaces

<details open>
<summary><strong>Python API</strong></summary>

<br>

```python
import scitex_logging

# Configure logging
scitex_logging.configure(level=scitex_logging.INFO, enable_file=True)

# Get a logger
import logging
logger = logging.getLogger(__name__)
logger.info("Hello from SciTeX logging")

# Tee stdout/stderr to log files
import sys
sys.stdout, sys.stderr = scitex_logging.tee(sys)

# Custom error classes
from scitex_logging import SciTeXError, SaveError

# Warning utilities
from scitex_logging import warn_deprecated, warn_performance

# LLM session log parsing
log = scitex_logging.llm.load("session.jsonl")
log.summary()
log.render("out.html")
```

</details>

Use `getLogger()` for diagnostics, `getConsole()` for formatted stdout, and
`getPlainConsole()` for exact result lines. See [stream behavior](docs/stream-behavior.md)
for filtering, caller-owned streams, and configuration ownership.

## Architecture

```
scitex_logging/
├── _config.py            ← `configure()` entry point + level registration
├── _levels.py            ← SUCCESS / FAIL custom log levels
├── _Tee.py               ← stdout/stderr stdout/stderr file capture
├── _errors.py            ← 30+ typed `SciTeXError` subclasses
├── _warnings.py          ← `warn_deprecated`, `warn_performance`
└── llm/                  ← Claude / LLM session-log parsers
```

## Demo

```mermaid
flowchart LR
    A[analysis script] -->|success| B[SUCC record]
    A -->|fail| C[FAIL record]
    A -->|error| D[ERRO record]
    B --> E[run.log]
    C --> E
    D --> E
```

```python
import scitex_logging as sxl

sxl.configure(level=sxl.INFO, log_file="run.log", enable_console=False)
log = sxl.getLogger("analysis")

log.success("model converged")
log.fail("validation failed")
log.error("could not load input")
```

```
2026-05-07 12:00:00 - analysis - SUCC - model converged
2026-05-07 12:00:00 - analysis - FAIL - validation failed
2026-05-07 12:00:00 - analysis - ERRO - could not load input
```

## Part of SciTeX

`scitex-logging` is part of [**SciTeX**](https://scitex.ai). Install via
the umbrella with `pip install scitex[logging]` to use as
`scitex.logging` (Python).

>Four Freedoms for Scientific Research
>
>0. The freedom to **run** your research anywhere — your machine, your terms.
>1. The freedom to **study** how every step works — from raw data to final manuscript.
>2. The freedom to **redistribute** your workflows, not just your papers.
>3. The freedom to **modify** any module and share improvements with the community.
>
>AGPL-3.0 — because we believe research infrastructure deserves the same freedoms as the software it runs on.

## License

AGPL-3.0-only — see [LICENSE](LICENSE).

## Enforced output policy

The logging distribution owns PS-220's shared AST detector, auditor plugin,
linter plugin, and executable `scitex_dev.hooks` provider. Besides raw print
and stdlib logger acquisition, it rejects `logging.basicConfig` and direct
`logging.StreamHandler` construction outside individually proved logger-backend
operations. Importing a helper must not install an extra console handler.

With a scitex-dev version exposing federated provider installation:

```bash
scitex-dev dev hooks install --provider scitex-logging --harness claude --config .claude/settings.local.json --dry-run
scitex-dev dev hooks install --provider scitex-logging --harness claude --config .claude/settings.local.json
```

For Hermes use `--harness hermes --config <profile>/config.yaml` from an
environment with Hermes' atomic configuration writer available. `--python`
selects the interpreter **inside the target environment**; it must have both
packages installed. Discovery alone does not install or activate a hook.
Hermes' own first-use command consent also applies.

Native Write/Edit/MultiEdit and Hermes write_file/patch are checked against the
complete proposed source before execution. Shell/patch-tool changes are checked
against tracked diffs and untracked Python source; a post-tool report cannot
undo a completed shell command, while the next guarded shell invocation and
the auditor enforce the resulting source. A missing required provider fails
closed. Tests exercise actual entry-point discovery, subprocess exit status,
and shared detector results. The detector is static; dynamically generated
calls are outside its proof.

Project audits inventory tracked files plus nonignored untracked files under
`src/`, including hidden authored Python and tracked files matching ignore
patterns. Ignored dependencies installed there (for example by `npm ci`) are
outside that Git inventory. Archives without Git retain the full `src/`
walk. Native edits remain targeted; shell hooks inspect changed and untracked
source rather than all unchanged tracked files.

---

<p align="center">
  <a href="https://scitex.ai" target="_blank"><img src="docs/scitex-icon-navy-inverted.png" alt="SciTeX" width="40"/></a>
</p>
