"""Generate a geometry-consistent temporary FSI04 support fixture; never edit canonical."""
from pathlib import Path
import argparse

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("grid",type=int,choices=(4,32))
parser.add_argument("destination",type=Path)
a=parser.parse_args()
root=Path(__file__).resolve().parents[3]
source=(root/"tests/fsi/fsi04_real_headcalc_stubs.f90").read_text()
split=a.grid//4
widths=[width/split for width in (0.5,0.5,1.0,1.0) for _ in range(split)]
centres=[-sum(widths[:i])-w/2 for i,w in enumerate(widths)]
distances=[-centres[0],*(u-l for u,l in zip(centres,centres[1:])),widths[-1]/2]
assert sum(widths)==3.0
replacements={
    "integer, parameter :: numnod = 4":f"integer, parameter :: numnod = {a.grid}",
    "[-0.25d0, -0.75d0, -1.50d0, -2.50d0]":"["+", ".join(f"{v:.8f}d0" for v in centres)+"]",
    "[0.50d0, 0.50d0, 1.00d0, 1.00d0]":"["+", ".join(f"{v:.8f}d0" for v in widths)+"]",
    "disnod(numnod+1) = 1.0d0":"disnod(numnod+1) = ["+", ".join(f"{v:.8f}d0" for v in distances)+"]",
}
for old,new in replacements.items():
    if source.count(old)!=1:
        raise RuntimeError(f"canonical support fixture drift: {old}")
    source=source.replace(old,new)
a.destination.write_text(source)
