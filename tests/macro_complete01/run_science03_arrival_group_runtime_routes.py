"""Official replay of exactly the qualified private group routes."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_arrival_group_fixed_routes as d
if __name__=='__main__':
    d.PREFIX='arrival-group-runtime';d.CACHE=PREVIOUS.parent/'arrival-group-runtime';d.run(sys.argv[1],sys.argv[2])
