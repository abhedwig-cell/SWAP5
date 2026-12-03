"""Official selected native/recovery equivalence using the exact same drivers."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_arrival15_policy_native as native
import run_science03_arrival15_policy_recovery as recovery
import run_science03_arrival15_policy_guards as guards

if __name__=='__main__':
    root=PREVIOUS.parent
    native.RAW=root/'arrival15-runtime';native.run(sys.argv[1])
    recovery.RAW=root/'arrival15-runtime-recovery';recovery.RAW.mkdir(exist_ok=True)
    recovery.CACHE=root/'arrival15-runtime';recovery.run(sys.argv[1])
    guards.RAW=root/'arrival15-runtime-guards';guards.RAW.mkdir(exist_ok=True)
    guards.CACHE=root/'arrival15-runtime';guards.run(sys.argv[1])
