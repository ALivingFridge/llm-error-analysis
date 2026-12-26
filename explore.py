"""Emit the self-contained paired-review viewer on stdout."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli


def html():
    rows = cli.load()["reviews"]
    pairs = {f"{a}-{b}": cli.compare(rows,a,b) for a in cli.MODELS for b in cli.MODELS if a != b}
    return (cli.ROOT / "examples/view.template").read_text(encoding="utf-8").replace(
        "__RESULTS__", json.dumps(pairs, separators=(",",":")))


if __name__ == "__main__":
    print(html())
