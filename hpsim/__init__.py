"""Root compatibility entry point; production modules live only in src/hpsim.

Keeps `python -m hpsim.cli` working without an editable installation.
"""
from pathlib import Path

__path__ = [str(Path(__file__).resolve().parents[1] / "src" / "hpsim")]
