import pathlib
import sys
from pathlib import Path

root = Path(sys.prefix) / "Lib" / "site-packages"
patterns = [
    "You are sending unauthenticated requests to the HF Hub",
    "unauthenticated requests",
    "HF_HUB_DISABLE_WARNING",
    "HF_HUB_DISABLE_IMPLICIT_TOKEN",
    "HF_HUB_DISABLE_SYMLINKS_WARNING",
    "HF_HUB_DISABLE_TELEMETRY",
    "HF_HUB_DISABLE_UPDATE_CHECK",
]

for path in root.rglob("*.py"):
    try:
        text = path.read_text(errors="ignore")
    except Exception:
        continue
    low = text.lower()
    for pat in patterns:
        if pat.lower() in low:
            print(path)
            for i, line in enumerate(text.splitlines(), 1):
                if pat.lower() in line.lower():
                    print(f"  {i}: {line.strip()}")
            print()
            break
