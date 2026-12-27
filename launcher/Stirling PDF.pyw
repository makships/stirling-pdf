"""Double-click launcher for Stirling PDF. Starts Docker, then opens the browser."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from launcher.stirling_launch import main  # noqa: E402

raise SystemExit(main())
