"""Allow ``python -m svgraf`` to behave exactly like the ``svgraf`` command."""

from __future__ import annotations

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
