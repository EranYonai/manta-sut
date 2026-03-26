"""
calculator.py — a simple CLI calculator for testing Manta's Python SUT pipeline.

Usage:
    python calculator.py <operation> <a> <b>

Operations:
    add      Add two numbers
    sub      Subtract b from a
    mul      Multiply two numbers
    div      Divide a by b (exits 1 on division by zero)
    mod      Modulo a % b
    pow      Raise a to the power of b

Examples:
    python calculator.py add 3 5      → 8
    python calculator.py div 10 2     → 5.0
    python calculator.py div 10 0     → error, exit 1
    python calculator.py pow 2 10     → 1024
    python calculator.py unknown 1 2  → error, exit 2
"""

import sys


def main() -> None:
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <operation> <a> <b>", file=sys.stderr)
        sys.exit(2)

    op = sys.argv[1].lower()

    try:
        a = float(sys.argv[2])
        b = float(sys.argv[3])
    except ValueError:
        print(f"Error: arguments must be numbers, got {sys.argv[2]!r} and {sys.argv[3]!r}", file=sys.stderr)
        sys.exit(2)

    if op == "add":
        result = a + b
    elif op == "sub":
        result = a - b
    elif op == "mul":
        result = a * b
    elif op == "div":
        if b == 0:
            print("Error: division by zero", file=sys.stderr)
            sys.exit(1)
        result = a / b
    elif op == "mod":
        if b == 0:
            print("Error: modulo by zero", file=sys.stderr)
            sys.exit(1)
        result = a % b
    elif op == "pow":
        result = a**b
    else:
        print(f"Error: unknown operation {op!r}. Choose from: add, sub, mul, div, mod, pow", file=sys.stderr)
        sys.exit(2)

    # Print as int if result is a whole number, float otherwise
    if result == int(result):
        print(int(result))
    else:
        print(result)


if __name__ == "__main__":
    main()
