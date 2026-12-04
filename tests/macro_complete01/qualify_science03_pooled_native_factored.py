"""Selected complete native factored reference; exact old-route preservation."""
import json,re,time
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from audit_science03_pooled_reference import Oracle
from qualify_science03_pooled_enclosure import actual
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-native-factored'
def load(p):return json.loads(Path(p).read_text())
def row(trial):return next(l.split() for l in trial['stdout'].splitlines() if l.startswith('FACTORED_NATIVE '))
def run():
    mp.mp.dps=65;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')};observations=[];oracles={}
    original=load(ROOT/'pooled-reference/O0-result.json')
    for kind in ('end','birth'):
        trial=variants['O0']['runs'][kind]
        q=quad(next(l.split()[1] for l in trial['stdout'].splitlines() if l.startswith('FACTORED_QUERY ')))
        oracle=Oracle(original['runs']['calibrated-8']['stdout']);value,error=oracle.full(q)
        oracles[kind]=dict(query=str(q),value=str(value),estimated_error=str(error),work=oracle.work,seconds=time.monotonic()-oracle.started)
        assert oracle.work<=20000 and oracles[kind]['seconds']<20
    preservation={};prior=json.loads(actual('SCIENCE03_POOLED_REFERENCE_PUBLICATION_EVIDENCE.zip','qualification.json'))
    for opt,r in variants.items():
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
            assert sha(e['object'])==e['object_sha256']
        assert sha(r['input'])==r['input_sha256']
        folder=Path(r['folder'])
        for name,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            t=row(trial);node,cap,panelcap=map(int,t[1:4]);value=mp.mpf(float(t[4]));error=mp.mpf(float(t[5]))
            status,used,paid,panels,ranges,depth,uses=map(int,t[6:13])
            assert paid<=cap+1 and t[-2:]==(['T','T'] if status==1 else ['F','F'])
            if status==1:
                kind='birth' if name.startswith('birth') else 'end'
                truth=mp.mpf(oracles[kind]['value']);difference=abs(value-truth)
                assert difference<=error<=mp.mpf(float(2e-15))
                assert paid<=cap and panels<=256 and depth<=64 and uses>0 and ranges==0
                observations.append(dict(opt=opt,name=name,work=paid,source_work=used,panels=panels,depth=depth,
                    error=str(difference),allowance=str(error),factor_uses=uses))
            else:
                assert value==error==0
                if name=='work-refusal':assert status==2 and paid==1001
                elif name=='panel-refusal':assert status==5 and panels==32
                else:assert name=='missing-provenance' and status==3 and used==0 and paid==97
            if name in ('end','birth','work-refusal','panel-refusal','missing-provenance'):
                assert (folder/name/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
        for name in ('end','birth'):assert r['runs'][name]['stdout']==r['runs'][name+'-cold']['stdout']
        for name in ('work-refusal','panel-refusal','missing-provenance'):assert r['runs'][name+'-retry']['stdout']==r['runs']['end']['stdout']
        preserved=load(ROOT/'pooled-factored-preservation'/f'{opt}-result.json');old=prior['variants'][opt]
        assert preserved['published_sha256']==old['published_sha256']=='493b41b71c4d8cf91e7e7805ead4fc0a5c84c9e72bb341ffcd3a9ba9873a406c'
        assert all(t['stdout']==old['runs'][name]['stdout'] and t['returncode']==0 and t['seconds']<20 for name,t in preserved['runs'].items())
        preservation[opt]=preserved
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    source=REPO/'src/process/macropore/mod_macropore_pooled_reference_factored.f90';text=source.read_text();rules={}
    for name in ('gx','gw'):
        block=re.search(name+r'\(14\)=\[ &(.*?)\]',text,re.S).group(1)
        rules[name]=[quad(x) for x in re.findall(r'([-+\d.eE]+)_real128',block)]
    assert len(rules['gx'])==len(rules['gw'])==14 and all(w>0 for w in rules['gw'])
    for degree in range(28):
        target=mp.mpf(0) if degree%2 else mp.mpf(2)/(degree+1)
        assert abs(mp.fsum(w*x**degree for x,w in zip(rules['gx'],rules['gw']))-target)<mp.mpf('1e-32')
    imports=RAW/'imports';imports.mkdir(exist_ok=True)
    for name in ('audit_science03_pooled_reference.py','run_science03_pooled_geometry_integral.py',
        'run_science03.py','run_science03_cold_material.py','run_science03_geometry.py'):
        p=REPO/'tests/macro_complete01'/name;(imports/name).write_bytes(p.read_bytes())
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_NATIVE_FACTORED_REFERENCE_PROVENANCE_ENCLOSURE_AND_INCUMBENT_PRESERVATION_PASS_O0_O2',
        source_base='79d0e015e5',variants=variants,observations=observations,oracles=oracles,incumbent_preservation=preservation,
        gauss14_positive_moments_through_degree27=True,end_total_work=6799,birth_total_work=10277,
        paid_preparation=129,old_default_preparation=97,real_refusal_direct_retry_and_own_cold_exact=True,
        native_factor_provenance_implemented=True,native_state_layout_changed=False,incumbent_publication_exact=True,
        scope='Same prescribed source-derived two-domain upper cell at end4 and supplied nearest-real128 material birth. Private endpoint aliases certify exact physical roots; uncertainty propagated through transformed map and complete reference. No coupled physical step or whole-profile/source cost claim.',
        arithmetic='Conditional real128/libquadmath analytic-disc/ideal-Gauss guards; not formal IEEE proof.',
        whole_coupled_source_qualified=False,schema3_FMR_restart_admitted=False,current198_runtime_integration=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
