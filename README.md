# 🧠 failure-memory

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![CI](https://github.com/wwb-bill/failure-memory/actions/workflows/ci.yml/badge.svg)](https://github.com/wwb-bill/failure-memory/actions/workflows/ci.yml)
[![No Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)](#)

**Failure memory + pre-action gate (Memory-as-Governance).** 2026 shift: memory that merely answers the agent (Memory-as-Tool) is moving toward memory that deterministically intervenes *before actions*. This library records failures and their fixes, then **warns — or blocks — before an agent repeats a known-failed pattern**.

Complements [decision-memory](https://github.com/wwb-bill/decision-memory) (why-decisions) — failure-memory remembers *what broke*.

> Zero dependencies. Pure Python stdlib.

## Quick Start

```bash
pip install failure-memory
```

## Usage

```python
from failure_memory import FailureStore, check_action

store = FailureStore("failures.jsonl")
store.record(
    "apply hotfix to prod", "schema mismatch", fix="run migrations first",
    signatures=["hotfix", "prod"], verified=True)

result = check_action(store, "apply hotfix to prod now")
print(result.should_block)   # True — verified failure pattern
print(result.message)
```

## CLI

```bash
failure-memory record 'apply hotfix' --failure 'schema mismatch' --fix 'run migrations first' --sig hotfix,prod
failure-memory check 'apply hotfix to prod' --json      # verified match -> exit 1 (blocks CI)
failure-memory verify <id>                              # graduate to verified (blocks)
failure-memory list --json
```

## Gate semantics

| Record state | Match result | Action |
|--------------|--------------|--------|
| no match | `matched=false` | ✅ allow |
| unverified match | warn only | 🟡 exit 0 |
| **verified match** | **`should_block=true`** | ⛔ exit 1 |

Explicit signatures (exact substring) score 1.0; otherwise token overlap vs the failure's action field.

## License

MIT © [wwb-bill](https://github.com/wwb-bill)
