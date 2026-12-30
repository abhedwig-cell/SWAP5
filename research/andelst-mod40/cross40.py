"""Cross-profile cold one-day replays from exact O2 historical predecessors."""
import json,sys,os
from pathlib import Path
from run40 import run_day,digest
d=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir()
old=d/'mod40O0';ref=d/'mod40O2';binding=json.loads((old/'binding.json').read_text())
for name in ('input','window'):(out/name).symlink_to(old/name)
for day in map(int,sys.argv[3:]):
 seed=ref/f'day-{day-1:04d}'/'candidate.bin'
 target=run_day(out,binding,day,seed)
 assert target.read_bytes()==(ref/f'day-{day:04d}'/'candidate.bin').read_bytes()
 assert (target.parent/'stdout').read_bytes()==(ref/f'day-{day:04d}'/'stdout').read_bytes()
 print(day,digest(target),'EXACT_STATE_AND_LOG',flush=True)
