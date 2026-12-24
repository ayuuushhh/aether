"""Redraw every README picture, light and dark. Run: python scripts/make_all.py"""

import subprocess
import sys
from pathlib import Path

for script in sorted(Path(__file__).parent.glob("make_*.py")):
    if script.name not in ("make_all.py", "make_example_request.py"):
        subprocess.run([sys.executable, script], check=True)
