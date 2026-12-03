"""Same fixed current references/recovery/128 for the tighter private group envelope."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_arrival28_linear_routes as d
if __name__=='__main__':
    d.TAG='arrival-group';d.CACHE=PREVIOUS.parent/'arrival-group-private';d.CAP=18465
    d.run(sys.argv[1],sys.argv[2])
