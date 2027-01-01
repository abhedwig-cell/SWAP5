"""Split each of the four cells while retaining the original 3 cm domain."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("fixture", type=Path)
parser.add_argument("split", type=int, choices=(2, 4, 8))
args = parser.parse_args()

source = args.fixture.read_text()
original = {
    "numnod": "integer, parameter :: numnod = 4",
    "z": "[-0.25d0, -0.75d0, -1.50d0, -2.50d0]",
    "dz": "[0.50d0, 0.50d0, 1.00d0, 1.00d0]",
    "disnod": "[0.25d0, 0.50d0, 0.75d0, 1.00d0, 0.50d0]",
}
if any(source.count(anchor) != 1 for anchor in original.values()):
    raise ValueError("Expected the geometrically consistent four-cell support fixture")

widths = [width / args.split for width in (0.5, 0.5, 1.0, 1.0) for _ in range(args.split)]
centres = [-sum(widths[:i]) - width / 2 for i, width in enumerate(widths)]
distances = [-centres[0], *(upper - lower for upper, lower in zip(centres, centres[1:])), widths[-1] / 2]
source = source.replace(original["numnod"], f"integer, parameter :: numnod = {len(widths)}")
for name, values in {"z": centres, "dz": widths, "disnod": distances}.items():
    literal = ", ".join(f"{value:.8f}d0" for value in values)
    source = source.replace(original[name], f"[{literal}]")
args.fixture.write_text(source)
