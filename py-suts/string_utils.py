"""
string_utils.py — string transformation utilities.

Importable library with a thin CLI wrapper.

Functions:
    reverse(s)            → reverse characters
    palindrome(s)         → True if s is a palindrome (case-insensitive, ignores spaces)
    word_count(s)         → dict of word → frequency
    truncate(s, n, ell)   → truncate to n chars, appending ellipsis if cut
    to_slug(s)            → URL-safe slug ("Hello World!" → "hello-world")
    caesar(s, shift)      → Caesar-cipher encode/decode (positive=encode, negative=decode)

CLI usage:
    python string_utils.py reverse "hello"
    python string_utils.py palindrome "A man a plan a canal Panama"
    python string_utils.py word_count "the cat sat on the mat"
    python string_utils.py truncate "Hello, world!" 8
    python string_utils.py slug "Hello World!"
    python string_utils.py caesar "Hello" 3
    python string_utils.py caesar "Khoor" -3

Exit codes:
    0 — success
    2 — bad usage
"""

import re
import sys
from collections import Counter

# ── public API ─────────────────────────────────────────────────────────────────


def reverse(s: str) -> str:
    return s[::-1]


def palindrome(s: str) -> bool:
    cleaned = re.sub(r"[^a-z0-9]", "", s.lower())
    return cleaned == cleaned[::-1]


def word_count(s: str) -> dict[str, int]:
    words = re.findall(r"[a-zA-Z']+", s.lower())
    return dict(Counter(words))


def truncate(s: str, n: int, ellipsis: str = "...") -> str:
    if n < 0:
        raise ValueError("n must be >= 0")
    if len(s) <= n:
        return s
    cut = max(0, n - len(ellipsis))
    return s[:cut] + ellipsis


def to_slug(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"-+", "-", s)
    return s.strip("-")


def caesar(s: str, shift: int) -> str:
    result = []
    for ch in s:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            result.append(chr((ord(ch) - base + shift) % 26 + base))
        else:
            result.append(ch)
    return "".join(result)


# ── CLI ────────────────────────────────────────────────────────────────────────


def _usage() -> None:
    print(
        "Usage: string_utils.py <reverse|palindrome|word_count|truncate|slug|caesar> [args]",
        file=sys.stderr,
    )


def main() -> None:
    """CLI entry point."""
    args = sys.argv[1:]
    if not args:
        _usage()
        sys.exit(2)

    cmd = args[0]

    if cmd == "reverse":
        if len(args) != 2:
            print("Usage: string_utils.py reverse <string>", file=sys.stderr)
            sys.exit(2)
        print(reverse(args[1]))

    elif cmd == "palindrome":
        if len(args) < 2:
            print("Usage: string_utils.py palindrome <string>", file=sys.stderr)
            sys.exit(2)
        print("true" if palindrome(" ".join(args[1:])) else "false")

    elif cmd == "word_count":
        if len(args) < 2:
            print("Usage: string_utils.py word_count <string>", file=sys.stderr)
            sys.exit(2)
        for word, count in sorted(word_count(" ".join(args[1:])).items()):
            print(f"  {word}: {count}")

    elif cmd == "truncate":
        if len(args) < 3 or not args[2].lstrip("-").isdigit():
            print("Usage: string_utils.py truncate <string> <n>", file=sys.stderr)
            sys.exit(2)
        print(truncate(args[1], int(args[2])))

    elif cmd == "slug":
        if len(args) < 2:
            print("Usage: string_utils.py slug <string>", file=sys.stderr)
            sys.exit(2)
        print(to_slug(" ".join(args[1:])))

    elif cmd == "caesar":
        if len(args) != 3 or not args[2].lstrip("-").isdigit():
            print("Usage: string_utils.py caesar <string> <shift>", file=sys.stderr)
            sys.exit(2)
        print(caesar(args[1], int(args[2])))

    else:
        print(f"Error: unknown command {cmd!r}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
