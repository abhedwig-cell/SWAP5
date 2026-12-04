"""One additional original .2 point on the already qualified source executable."""
import json,sys
from pathlib import Path
from fractions import Fraction as F
import mpmath as mp
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'native-hyperbolic'
def run(opt):
    mp.mp.dps=75;owner=json.loads((RAW/f'{opt}-result.json').read_text());exe=Path(owner['executable']);input=Path(owner['input'])
    assert sha(exe)==owner['executable_sha256'] and sha(input)==owner['input_sha256']
    data=parse(input.read_bytes());group=data['frames'][-2:];d=1;x=F.from_float(.2)
    t0,t1=map(F.from_float,group[0]['time'][:2]);A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d]);C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    fraction=(x*C-A)/(B-x*D);ratio=(1-fraction)/(1+A/B);u=str(mp.sqrt(mp.mpf(ratio.numerator)/ratio.denominator))
    dest=RAW/('point02-'+opt);dest.mkdir(exist_ok=True)
    trial=command([exe,input,u,'20000','1','2','phi'],dest);assert trial['returncode']==0 and trial['seconds']<20,trial
    assert (dest/'own-component.bin').read_bytes()==input.read_bytes()
    r=dict(executable=str(exe),executable_sha256=sha(exe),input=str(input),input_sha256=sha(input),coordinate_squared_exact=str(ratio),trial=trial)
    (dest/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(trial['stdout'])
if __name__=='__main__':run(sys.argv[1])
