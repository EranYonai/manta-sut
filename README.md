# manta-sut

Public repository of **Systems Under Test (SUTs)** used by the Manta platform for
pipeline validation, AI test-design demos, and SDK development.

## Directory Layout

```
manta-sut/
├── py-suts/                   # Standalone Python CLI programs (zero dependencies)
│   ├── calculator.py          # Arithmetic operations via CLI
│   ├── password_validator.py  # Password strength validator + hasher
│   ├── string_utils.py        # String transformation utilities
│   ├── todo_list.py           # Persistent to-do list (JSON backend)
│   └── bank_account.py        # Bank account with deposit / withdraw / transfer
│
└── runners/                   # Manta SDK runners that exercise the SUTs
    └── passthrough-runner/    # Fixture runner for execution-pipeline testing
        ├── pyproject.toml
        └── src/passthrough_runner/
```

## py-suts

Each file is a self-contained Python 3.12+ script with **no external dependencies**.
Every script exposes a public importable API *and* a CLI entry point.

| File | What it does |
|------|-------------|
| `calculator.py` | `add sub mul div mod pow` — CLI calculator |
| `password_validator.py` | Validate strength, hash (PBKDF2-style), verify, generate |
| `string_utils.py` | reverse, palindrome, word_count, truncate, slug, caesar |
| `todo_list.py` | add, list, done, delete, clear — persists to `todo_list.json` |
| `bank_account.py` | create, deposit, withdraw, transfer, balance — persists to `bank_account.json` |

Quick start:

```bash
python py-suts/calculator.py add 3 5          # → 8
python py-suts/password_validator.py generate  # → random strong password
python py-suts/string_utils.py palindrome "A man a plan a canal Panama"  # → true
python py-suts/todo_list.py add "Buy milk"
python py-suts/bank_account.py create alice && python py-suts/bank_account.py deposit alice 100
```

## runners/passthrough-runner

A [Manta SDK](https://github.com/EranYonai/manta-sdk) `BaseRunner` subclass used as
a **fixture** for the queue-manager execution pipeline.

It tests a passthrough binary (reads stdin line-by-line, writes each line to stdout)
and is used in `QUEUE_EXECUTOR=mock-stages` mode — letting you validate the Docker
execution pipeline without spending AI tokens.

### Build

```bash
cd runners/passthrough-runner
uv sync
uv build
```

### Environment variables (injected by queue-manager)

| Variable | Description |
|----------|-------------|
| `MANTA_JOB_ID` | Job UUID used as `run_id` |
| `MANTA_CALLBACK_URL` | Queue-manager endpoint to POST `RunResult` |
| `MANTA_ASSET_ID` | SUT asset ID for storage-service download |
| `MANTA_STORAGE_URL` | Storage-service base URL (default: `http://storage-service:8004`) |

## Contributing

- Python SUTs go in `py-suts/` — stdlib only, no dependencies
- New language SUTs go in `<lang>-suts/` (e.g. `js-suts/`, `go-suts/`)
- New runners go in `runners/<runner-name>/` following the passthrough-runner structure
- All runners must subclass `manta_sdk.BaseRunner`
