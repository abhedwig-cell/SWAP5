"""Independent actual root/birth coordinates and chronological reference truth."""
import json,sys,time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
from audit_science03_pooled_stock_native import parse
from derive_science03_pooled_window import Window
ROOT=PREVIOUS.parent;RAW=ROOT/'reference-observation-cache'
def run(label):
    mp.mp.dps=75;owner=json.loads((RAW/'O0-result.json').read_text());data=parse(Path(owner['input']).read_bytes());group=data['frames'][-2:]
    prefix='CACHE_FIRST' if label=='first' else 'CACHE_FAR' if label=='far' else 'CACHE_SECOND'
    mode='shifted' if label=='shifted' else 'phi';t=rows(owner['runs'][mode]['stdout'],prefix+'_COORD')[0];u=quad(t[11]);d=0 if label=='first' else 1
    def m(x):return mp.mpf(x.numerator)/x.denominator
    t0,t1=map(F.from_float,group[0]['time'][:2]);span=t1-t0
    A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d]);C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    entry=t0 if A>=0 else t0-span*A/B;scale=mp.sqrt(m(t1-entry));root=scale*u;born=m(t1)-root*root
    fraction=(born-m(t0))/m(span);height=(m(A)+fraction*m(B))/(m(C)+fraction*m(D));derivative=m(B*C-A*D)/(m(span)*(m(C)+fraction*m(D))**2)
    record=ROOT/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];o=Window(text)
    value,estimate=o.full_window(born,m(t1));seconds=time.monotonic()-o.started
    assert o.work<=20000 and seconds<20
    r=dict(label=label,domain=d+1,coordinate=str(u),birth=str(born),root=str(root),root_scale=str(scale),height=str(height),derivative=str(derivative),increment=str(value),estimated_error=str(estimate),work=o.work,seconds=seconds,source_sha256=sha(__file__),input_sha256=sha(owner['input']),record_sha256=sha(record),original_periods_launched=0,full_macro_goal_achieved=False)
    i=1
    while (RAW/f'oracle-{label}-{i:03d}.json').exists():i+=1
    (RAW/f'oracle-{label}-{i:03d}.json').write_text(json.dumps(r,indent=2)+'\n');(RAW/('source-'+sha(__file__)+'.py')).write_bytes(Path(__file__).read_bytes());print(json.dumps(r))
if __name__=='__main__':run(sys.argv[1])
