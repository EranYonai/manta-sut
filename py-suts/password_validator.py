"""
password_validator.py — password strength validator and hasher.

Importable library + CLI. Uses only stdlib (hashlib, secrets).

Rules enforced by validate():
    - minimum length (default 8)
    - at least one uppercase letter
    - at least one lowercase letter
    - at least one digit
    - at least one special character (!@#$%^&*...)

CLI usage:
    python password_validator.py validate "MyPass1!"
    python password_validator.py validate "weak"
    python password_validator.py hash "MyPass1!"
    python password_validator.py check "MyPass1!" <hash>
    python password_validator.py generate          # print a random strong password

Exit codes:
    0 — success / password is valid
    1 — password invalid / hash mismatch
    2 — bad usage
"""

import hashlib
import hmac
import secrets
import string
import sys

SPECIAL_CHARS = "!@#$%^&*()-_=+[]{}|;:,.<>?"
_ALPHABET = string.ascii_letters + string.digits + SPECIAL_CHARS


# ── public API ─────────────────────────────────────────────────────────────────


def validate(password: str, min_length: int = 8) -> list[str]:
    """
    Validate password strength.

    Returns a list of violation messages (empty list = valid).
    """
    errors = []
    if len(password) < min_length:
        errors.append(f"must be at least {min_length} characters")
    if not any(c.isupper() for c in password):
        errors.append("must contain at least one uppercase letter")
    if not any(c.islower() for c in password):
        errors.append("must contain at least one lowercase letter")
    if not any(c.isdigit() for c in password):
        errors.append("must contain at least one digit")
    if not any(c in SPECIAL_CHARS for c in password):
        errors.append(f"must contain at least one special character ({SPECIAL_CHARS})")
    return errors


def hash_password(password: str) -> str:
    """Hash a password with a random salt. Returns 'salt$hash' (hex-encoded)."""
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return f"{salt}${hashed}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a stored 'salt$hash' string."""
    try:
        salt, expected = stored_hash.split("$", 1)
    except ValueError:
        return False
    actual = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return hmac.compare_digest(actual, expected)


def generate(length: int = 16) -> str:
    """Generate a cryptographically random password that passes validate()."""
    while True:
        pwd = "".join(secrets.choice(_ALPHABET) for _ in range(length))
        if not validate(pwd):
            return pwd


# ── CLI ────────────────────────────────────────────────────────────────────────


def main() -> None:
    """CLI entry point."""
    args = sys.argv[1:]
    if not args:
        print("Usage: password_validator.py <validate|hash|check|generate> [args]", file=sys.stderr)
        sys.exit(2)

    cmd = args[0]

    if cmd == "validate":
        if len(args) != 2:
            print("Usage: password_validator.py validate <password>", file=sys.stderr)
            sys.exit(2)
        errors = validate(args[1])
        if not errors:
            print("Password is valid")
        else:
            for e in errors:
                print(f"  - {e}")
            sys.exit(1)

    elif cmd == "hash":
        if len(args) != 2:
            print("Usage: password_validator.py hash <password>", file=sys.stderr)
            sys.exit(2)
        print(hash_password(args[1]))

    elif cmd == "check":
        if len(args) != 3:
            print("Usage: password_validator.py check <password> <stored_hash>", file=sys.stderr)
            sys.exit(2)
        if verify_password(args[1], args[2]):
            print("Match")
        else:
            print("No match", file=sys.stderr)
            sys.exit(1)

    elif cmd == "generate":
        length = int(args[1]) if len(args) == 2 and args[1].isdigit() else 16
        print(generate(length))

    else:
        print(f"Error: unknown command {cmd!r}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
