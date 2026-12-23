"""Allow running via `python -m mi_bl_helper`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
