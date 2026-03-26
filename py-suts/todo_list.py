"""
todo_list.py — in-memory to-do list with a CLI interface.

Persists to a JSON file (default: todo_list.json in CWD).

Usage:
    python todo_list.py add "Buy milk"
    python todo_list.py list
    python todo_list.py done <id>
    python todo_list.py delete <id>
    python todo_list.py clear

Exit codes:
    0 — success
    1 — item not found
    2 — bad usage
"""

import json
import sys
from pathlib import Path

DB_FILE = Path("todo_list.json")


# ── data helpers ──────────────────────────────────────────────────────────────


def _load() -> list[dict]:
    if not DB_FILE.exists():
        return []
    return json.loads(DB_FILE.read_text())


def _save(items: list[dict]) -> None:
    DB_FILE.write_text(json.dumps(items, indent=2))


def _next_id(items: list[dict]) -> int:
    return max((i["id"] for i in items), default=0) + 1


# ── public API (importable) ────────────────────────────────────────────────────


def add(title: str) -> dict:
    """Add a new item. Returns the created item."""
    if not title.strip():
        raise ValueError("Title must not be empty")
    items = _load()
    item = {"id": _next_id(items), "title": title.strip(), "done": False}
    items.append(item)
    _save(items)
    return item


def list_items() -> list[dict]:
    """Return all items."""
    return _load()


def mark_done(item_id: int) -> dict:
    """Mark an item as done. Raises KeyError if not found."""
    items = _load()
    for item in items:
        if item["id"] == item_id:
            item["done"] = True
            _save(items)
            return item
    raise KeyError(item_id)


def delete(item_id: int) -> None:
    """Delete an item by id. Raises KeyError if not found."""
    items = _load()
    new_items = [i for i in items if i["id"] != item_id]
    if len(new_items) == len(items):
        raise KeyError(item_id)
    _save(new_items)


def clear() -> int:
    """Delete all items. Returns count removed."""
    items = _load()
    _save([])
    return len(items)


# ── CLI ────────────────────────────────────────────────────────────────────────


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("Usage: todo_list.py <add|list|done|delete|clear> [args]", file=sys.stderr)
        sys.exit(2)

    cmd = args[0]

    if cmd == "add":
        if len(args) < 2:
            print("Usage: todo_list.py add <title>", file=sys.stderr)
            sys.exit(2)
        item = add(" ".join(args[1:]))
        print(f"Added #{item['id']}: {item['title']}")

    elif cmd == "list":
        items = list_items()
        if not items:
            print("(no items)")
        for item in items:
            status = "✓" if item["done"] else "○"
            print(f"  {status} [{item['id']}] {item['title']}")

    elif cmd == "done":
        if len(args) != 2 or not args[1].isdigit():
            print("Usage: todo_list.py done <id>", file=sys.stderr)
            sys.exit(2)
        try:
            item = mark_done(int(args[1]))
            print(f"Marked done: #{item['id']} {item['title']}")
        except KeyError:
            print(f"Error: item {args[1]} not found", file=sys.stderr)
            sys.exit(1)

    elif cmd == "delete":
        if len(args) != 2 or not args[1].isdigit():
            print("Usage: todo_list.py delete <id>", file=sys.stderr)
            sys.exit(2)
        try:
            delete(int(args[1]))
            print(f"Deleted #{args[1]}")
        except KeyError:
            print(f"Error: item {args[1]} not found", file=sys.stderr)
            sys.exit(1)

    elif cmd == "clear":
        n = clear()
        print(f"Cleared {n} item(s)")

    else:
        print(f"Error: unknown command {cmd!r}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
