"""Check release files without executing study code."""
from pathlib import Path
from hashlib import sha256

root = Path(__file__).resolve().parent
lines = (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
for line in lines:
    expected, name = line.split("  ", 1)
    path = (root / name).resolve()
    if not path.is_relative_to(root) or sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit(f"Integrity check failed for {name}")
print(f"Verified {len(lines)} files.")
