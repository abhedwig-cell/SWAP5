"""Qualify analytic Gamma substitution against actual sealed prior native values."""
import hashlib,json,shutil,zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-analytic-geometry';RAW.mkdir(exist_ok=True)
def load(p):return json.loads(Path(p).read_text())
def old_record(opt):
    archive=RECORD/'SCIENCE03_POOLED_REFERENCE_EVIDENCE.zip'
    assert sha(archive)==load(RECORD/'SCIENCE03_POOLED_REFERENCE_PRESERVATION.json')['sha256']
    with zipfile.ZipFile(archive) as z:
        row=next(r for r in json.loads(z.read('MANIFEST.json'))['files'] if r['path']==f'raw/pooled-reference/{opt}-result.json')
        if 'archive' in row:
            owner=RECORD/row['archive'];assert sha(owner)==load(owner.with_name(owner.name.replace('_EVIDENCE.zip','_PRESERVATION.json')))['sha256']
            with zipfile.ZipFile(owner) as other:data=other.read(row['member'])
        else:data=z.read(row['member'])
        assert hashlib.sha256(data).hexdigest()==row['sha256']
        return json.loads(data)
def observation(text):
    rows=[]
    for line in text.splitlines():
        t=line.split()
        if not t:continue
        if t[0]=='REFERENCE_POINT':rows.append(t[:6]+[t[7],t[11],t[12],t[13],t[14]])
        elif t[0]=='REFERENCE_FULL':rows.append(t[:4]+t[-2:])
        elif t[0]=='REFERENCE_COLUMN':rows.append([t[0],t[1],t[4],*t[-2:]])
    return rows
def run():
    number=1
    while (RAW/f'capture-{number:03d}').exists():number+=1
    dest=RAW/f'capture-{number:03d}';dest.mkdir();variants={};reductions={};sources={}
    for opt in ('O0','O2'):
        current=load(ROOT/'pooled-reference'/f'{opt}-result.json');old=old_record(opt)
        for e in current['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
            sources[e['original_source']]=e['source_sha256']
        gamma=load(ROOT/'pooled-geometry-integral'/f'{opt}-result.json')
        assert len(gamma['independent_audit'])==9 and gamma['trial']['returncode']==0
        for r in gamma['independent_audit']:
            if not r.get('refusal'):assert r['work']==1 and float(r['error'])<=float(r['allowance'])
            else:assert r['status']==3 and r['work']==9199 and r['panels']==256
        for key,t in current['runs'].items():
            before=old['runs'][key]
            assert t['returncode']==t['cold']['returncode']==0 and t['stdout']==t['cold']['stdout']
            assert observation(t['stdout'])==observation(before['stdout']),key
            assert t['component_sha256']==before['component_sha256']
            assert max(t['seconds'],t['cold']['seconds'])<20
            newcol=next(l.split() for l in t['stdout'].splitlines() if l.startswith('REFERENCE_COLUMN'))
            oldcol=next(l.split() for l in before['stdout'].splitlines() if l.startswith('REFERENCE_COLUMN'))
            assert int(newcol[2])<int(oldcol[2])<=20000
            reductions[opt+'-'+key]=dict(before=int(oldcol[2]),after=int(newcol[2]))
        variants[opt]=dict(native=current,gamma=gamma)
        shutil.copytree(current['folder'],dest/('native-'+opt));shutil.copytree(gamma['folder'],dest/('Gamma-'+opt))
    assert variants['O0']['gamma']['trial']['stdout']==variants['O2']['gamma']['trial']['stdout']
    assert all(variants['O0']['native']['runs'][k]['stdout']==variants['O2']['native']['runs'][k]['stdout'] for k in variants['O0']['native']['runs'])
    independent=load(ROOT/'pooled-reference/independent-audit.json')
    assert independent['point_allowances_contain_independent_error'] and len(independent['points'])==48
    (dest/'independent-audit.json').write_bytes((ROOT/'pooled-reference/independent-audit.json').read_bytes())
    for p in (ROOT/'pooled-reference').glob('oracle-*.json'):(dest/p.name).write_bytes(p.read_bytes())
    result=dict(status='SELECTED_ANALYTIC_GEOMETRY_NATIVE_REFERENCE_AND_FRESH_COMPONENT_COLD_PASS_O0_O2',
        source_base_commit='551601d5bb',sources=sources,variants=variants,column_work=reductions,independent=independent,
        preservation_comparison='Actual previous sealed native record bytes read and SHA256-checked; all selected references/events/components unchanged. Work and conditional allowances intentionally differ.',
        accounting='One actual closed-form material integral is paid even on analytic refusal. Gauss fallback retains spent work; near-closure panel refusal9199 versus old9198. Native source and preparation counters are not rescaled.',
        direct_controls=9,point_controls=48,outer_spatial_error_qualified=False,native_outer_enclosure_implemented=False,
        schema3_FMR_restart_admitted=False,current198_runtime_integration=False,production_changed=False,
        original_model_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);print(reductions['O0-calibrated-64'])
if __name__=='__main__':run()
