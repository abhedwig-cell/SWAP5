"""Real final-visit refusal and fresh complete-profile recovery on the same executable."""
import json,sys
from pathlib import Path
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'cached-positive-profile'
def run(opt):
    owner=json.loads((RAW/f'{opt}-result.json').read_text());exe=Path(owner['executable']);input=Path(owner['input'])
    assert sha(exe)==owner['executable_sha256'] and sha(input)==owner['input_sha256']
    dest=Path(owner['folder'])/'late';dest.mkdir();trial=command([exe,input,'0','16952','1','2','phi'],dest)
    assert trial['returncode']==0 and trial['seconds']<20,trial
    assert (dest/'own-component.bin').read_bytes()==input.read_bytes()
    retry=dest/'retry';retry.mkdir();recovery=command([exe,dest/'own-component.bin','0','20000','1','2','phi'],retry)
    assert recovery['returncode']==0 and recovery['seconds']<20 and recovery['stdout']==owner['runs']['phi']['stdout'],recovery
    assert (retry/'own-component.bin').read_bytes()==input.read_bytes()
    r=dict(executable=str(exe),executable_sha256=sha(exe),input=str(input),input_sha256=sha(input),trial=trial,recovery=recovery)
    (RAW/(opt+'-late.json')).write_text(json.dumps(r,indent=2)+'\n');print(opt,'late',trial['stdout'].splitlines()[-1],trial['seconds'])
if __name__=='__main__':run(sys.argv[1])
