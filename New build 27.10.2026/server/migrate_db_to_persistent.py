#!/usr/bin/env python3
"""Move neuron.db out of the deploy tree into permanent cPanel storage.

Why
---
Files under public_html (including server/data/neuron.db) are often overwritten
or deleted on each deploy. Analytics and chat live in SQLite, so the file must
sit outside the site root:

    /home/neuronme/db_storage/neuron.db

What this script does
---------------------
1. Creates /home/neuronme/db_storage if missing.
2. If the permanent DB is missing and the old deploy-tree DB exists — copies it.
3. If the permanent DB already exists — leaves it untouched (never overwrites).
4. Prints the result. Does not delete the old file (keep as backup until verified).

How to run on the server (SSH or cPanel Terminal)
-------------------------------------------------
    cd ~/public_html/server   # or wherever the app lives
    python3 migrate_db_to_persistent.py

After a successful copy:
  - Restart the Passenger / Python App once.
  - Open the analytics dashboard and confirm pageviews are non-zero.
  - Optionally set in server/.env:
        DATABASE_URL=sqlite:////home/neuronme/db_storage/neuron.db
    (this is already the code default; .env only needed if you override it)

Then you may archive or remove the old
    public_html/server/data/neuron.db
after you are sure the dashboard and forms still work.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

PERSISTENT_DIR = Path("/home/neuronme/db_storage")
PERSISTENT_DB = PERSISTENT_DIR / "neuron.db"

# Typical cPanel layouts relative to this script (server/migrate_db_to_persistent.py)
_SCRIPT_DIR = Path(__file__).resolve().parent
_LEGACY_CANDIDATES = [
    _SCRIPT_DIR / "data" / "neuron.db",
    _SCRIPT_DIR.parent / "server" / "data" / "neuron.db",
    Path("/home/neuronme/public_html/server/data/neuron.db"),
]


def _find_legacy() -> Path | None:
    for path in _LEGACY_CANDIDATES:
        if path.is_file() and path.resolve() != PERSISTENT_DB.resolve():
            return path
    return None


def main() -> int:
    print("Persistent target:", PERSISTENT_DB)
    PERSISTENT_DIR.mkdir(parents=True, exist_ok=True)

    if PERSISTENT_DB.is_file():
        size = PERSISTENT_DB.stat().st_size
        print(f"OK: permanent DB already exists ({size} bytes). Nothing copied.")
        print("App default URL: sqlite:////home/neuronme/db_storage/neuron.db")
        return 0

    legacy = _find_legacy()
    if legacy is None:
        print("No legacy neuron.db found under:")
        for path in _LEGACY_CANDIDATES:
            print(" -", path)
        print("Creating an empty placeholder is left to the app (init_db on start).")
        return 0

    print(f"Copying {legacy} -> {PERSISTENT_DB}")
    shutil.copy2(legacy, PERSISTENT_DB)
    print(f"Done. Copied {PERSISTENT_DB.stat().st_size} bytes.")
    print("Old file left in place as backup:", legacy)
    print("Restart Passenger, then check analytics.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
