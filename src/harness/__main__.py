"""Allow invoking Harness via ``python -m harness``."""

from __future__ import annotations

from harness.cli import entrypoint

if __name__ == "__main__":
    entrypoint()
