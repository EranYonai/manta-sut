"""
bank_account.py — simple bank account with deposit, withdraw, and transfer.

Importable library + CLI.

Persists accounts to bank_account.json in CWD.

CLI usage:
    python bank_account.py create alice
    python bank_account.py create bob
    python bank_account.py deposit alice 100
    python bank_account.py withdraw alice 30
    python bank_account.py transfer alice bob 25
    python bank_account.py balance alice
    python bank_account.py list

Exit codes:
    0 — success
    1 — domain error (account not found, insufficient funds)
    2 — bad usage
"""

import json
import sys
from pathlib import Path

DB_FILE = Path("bank_account.json")


# ── data helpers ──────────────────────────────────────────────────────────────


def _load() -> dict[str, float]:
    if not DB_FILE.exists():
        return {}
    return json.loads(DB_FILE.read_text())


def _save(accounts: dict[str, float]) -> None:
    DB_FILE.write_text(json.dumps(accounts, indent=2))


# ── public API ─────────────────────────────────────────────────────────────────


class InsufficientFundsError(Exception):
    pass


class AccountNotFoundError(KeyError):
    pass


def create(name: str) -> float:
    """Create an account with zero balance. Raises ValueError if already exists."""
    accounts = _load()
    if name in accounts:
        raise ValueError(f"Account {name!r} already exists")
    accounts[name] = 0.0
    _save(accounts)
    return accounts[name]


def deposit(name: str, amount: float) -> float:
    """Deposit amount into account. Returns new balance."""
    if amount <= 0:
        raise ValueError("Deposit amount must be positive")
    accounts = _load()
    if name not in accounts:
        raise AccountNotFoundError(name)
    accounts[name] += amount
    _save(accounts)
    return accounts[name]


def withdraw(name: str, amount: float) -> float:
    """Withdraw amount from account. Returns new balance. Raises InsufficientFundsError."""
    if amount <= 0:
        raise ValueError("Withdrawal amount must be positive")
    accounts = _load()
    if name not in accounts:
        raise AccountNotFoundError(name)
    if accounts[name] < amount:
        raise InsufficientFundsError(f"Balance {accounts[name]} < {amount}")
    accounts[name] -= amount
    _save(accounts)
    return accounts[name]


def transfer(src: str, dst: str, amount: float) -> tuple[float, float]:
    """Transfer amount from src to dst. Returns (src_balance, dst_balance)."""
    if amount <= 0:
        raise ValueError("Transfer amount must be positive")
    accounts = _load()
    for name in (src, dst):
        if name not in accounts:
            raise AccountNotFoundError(name)
    if accounts[src] < amount:
        raise InsufficientFundsError(f"Balance {accounts[src]} < {amount}")
    accounts[src] -= amount
    accounts[dst] += amount
    _save(accounts)
    return accounts[src], accounts[dst]


def balance(name: str) -> float:
    """Return current balance. Raises AccountNotFoundError if missing."""
    accounts = _load()
    if name not in accounts:
        raise AccountNotFoundError(name)
    return accounts[name]


def list_accounts() -> dict[str, float]:
    """Return all accounts and balances."""
    return _load()


# ── CLI ────────────────────────────────────────────────────────────────────────


def main() -> None:
    """CLI entry point."""
    args = sys.argv[1:]
    if not args:
        print("Usage: bank_account.py <create|deposit|withdraw|transfer|balance|list> [args]", file=sys.stderr)
        sys.exit(2)

    cmd = args[0]

    try:
        if cmd == "create":
            if len(args) != 2:
                print("Usage: bank_account.py create <name>", file=sys.stderr)
                sys.exit(2)
            create(args[1])
            print(f"Created account {args[1]!r} with balance 0.00")

        elif cmd == "deposit":
            if len(args) != 3:
                print("Usage: bank_account.py deposit <name> <amount>", file=sys.stderr)
                sys.exit(2)
            bal = deposit(args[1], float(args[2]))
            print(f"{args[1]} balance: {bal:.2f}")

        elif cmd == "withdraw":
            if len(args) != 3:
                print("Usage: bank_account.py withdraw <name> <amount>", file=sys.stderr)
                sys.exit(2)
            bal = withdraw(args[1], float(args[2]))
            print(f"{args[1]} balance: {bal:.2f}")

        elif cmd == "transfer":
            if len(args) != 4:
                print("Usage: bank_account.py transfer <src> <dst> <amount>", file=sys.stderr)
                sys.exit(2)
            src_bal, dst_bal = transfer(args[1], args[2], float(args[3]))
            print(f"{args[1]} balance: {src_bal:.2f}  |  {args[2]} balance: {dst_bal:.2f}")

        elif cmd == "balance":
            if len(args) != 2:
                print("Usage: bank_account.py balance <name>", file=sys.stderr)
                sys.exit(2)
            print(f"{args[1]} balance: {balance(args[1]):.2f}")

        elif cmd == "list":
            accounts = list_accounts()
            if not accounts:
                print("(no accounts)")
            for name, bal in sorted(accounts.items()):
                print(f"  {name}: {bal:.2f}")

        else:
            print(f"Error: unknown command {cmd!r}", file=sys.stderr)
            sys.exit(2)

    except (AccountNotFoundError, InsufficientFundsError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
