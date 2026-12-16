"""Generate only the F-SI04 test context grid; never alter actual HeadCalc."""
import sys
import re
from pathlib import Path
stub, profile, output = map(Path, sys.argv[1:])
rows = profile.read_text().splitlines()
layers = [line.split() for line in rows[1:] if line.strip()]
assert len(layers) == int(rows[0])
dz = [float(row[0])/int(row[1]) for row in layers for _ in range(int(row[1]))]
z = []
depth = 0.
for d in dz:
    z.append(-(depth+d/2))
    depth += d
distance = [-z[0], *(z[i-1]-z[i] for i in range(1,len(z))), dz[-1]/2]
def values(a):
    return '['+', '.join(f'{v:.15f}d0' for v in a)+']'
source = stub.read_text()
source = re.sub(r'(?m)^  integer, parameter :: macp = 4$',f'  integer, parameter :: macp = {len(dz)}',source)
source = re.sub(r'(?m)^  integer, parameter :: numnod = 4$',f'  integer, parameter :: numnod = {len(dz)}',source)
source = re.sub(r'(?m)^  real\(8\), parameter :: z\(numnod\) = .*$',f'  real(8), parameter :: z(numnod) = {values(z)}',source)
source = re.sub(r'(?m)^  real\(8\), parameter :: dz\(numnod\) = .*$',f'  real(8), parameter :: dz(numnod) = {values(dz)}',source)
source = re.sub(r'(?m)^  real\(8\), parameter :: disnod\(numnod\+1\) = .*$',f'  real(8), parameter :: disnod(numnod+1) = {values(distance)}',source)
output.write_text(source)
