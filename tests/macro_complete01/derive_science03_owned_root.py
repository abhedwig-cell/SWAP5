"""Independent physical map and original chronological window for owned roots."""
import json,sys,time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_point_source import rows
from audit_science03_pooled_stock_native import parse
from derive_science03_pooled_window import Window
ROOT=PREVIOUS.parent;RAW=ROOT/'owned-root-source'
def run(label):
    mp.mp.dps=75;r=json.loads((RAW/'O0-result.json').read_text());data=parse(Path(r['input']).read_bytes());group=data['frames'][-2:]
    trial=r['runs']['coordinate' if label.startswith('coordinate') else 'entry-domain1' if label=='entry-domain1' else 'phi']
    coord=list(map(quad,rows(trial['stdout'],'OWNED_COORD')[0][1:]));d=0 if label=='entry-domain1' else 1
    u=coord[10]
    if label=='coordinate-minus':u-=coord[11]
    if label=='coordinate-plus':u+=coord[11]
    t0,t1=map(F.from_float,group[0]['time'][:2]);span=t1-t0
    A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d]);C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    entry=t0 if A>=0 else t0-span*A/B
    def m(x):return mp.mpf(x.numerator)/x.denominator
    root_scale=mp.sqrt(m(t1-entry));root=root_scale*u;birth=m(t1)-root*root
    if label=='entry-domain1':birth=m(entry)
    f=(birth-m(t0))/m(span);height=(m(A)+f*m(B))/(m(C)+f*m(D));derivative=m(B*C-A*D)/(m(span)*(m(C)+f*m(D))**2)
    text=json.loads((ROOT/'pooled-reference/O0-result.json').read_text())['runs']['calibrated-8']['stdout'];o=Window(text)
    increment,estimate=o.full_window(birth,m(t1));result=dict(label=label,domain=d+1,coordinate=str(u),birth=str(birth),root=str(root),root_scale=str(root_scale),height=str(height),derivative=str(derivative),increment=str(increment),estimated_error=str(estimate),work=o.work,seconds=time.monotonic()-o.started,script_sha256=sha(__file__),input_sha256=sha(r['input']),original_periods_launched=0,full_macro_goal_achieved=False)
    assert o.work<=20000 and result['seconds']<20
    i=1
    while (RAW/f'oracle-{label}-{i:03d}.json').exists():i+=1
    (RAW/f'oracle-{label}-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n')
    (RAW/('source-'+sha(__file__)+'.py')).write_bytes(Path(__file__).read_bytes());print(json.dumps(result))
if __name__=='__main__':run(sys.argv[1])
