"""Selected native spatial-enclosure qualification; no coupled/runtime admission."""
import hashlib,json,re,zipfile
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-native-enclosure'
def load(p):return json.loads(Path(p).read_text())
def actual(archive,label):
    p=RECORD/archive;assert sha(p)==load(p.with_name(archive.replace('_EVIDENCE.zip','_PRESERVATION.json')))['sha256']
    with zipfile.ZipFile(p) as z:
        row=next(r for r in json.loads(z.read('MANIFEST.json'))['files'] if r['path']==label)
        if 'archive' in row:
            owner=RECORD/row['archive'];assert sha(owner)==load(owner.with_name(owner.name.replace('_EVIDENCE.zip','_PRESERVATION.json')))['sha256']
            with zipfile.ZipFile(owner) as other:data=other.read(row['member'])
        else:data=z.read(row['member'])
        assert len(data)==row['size'] and hashlib.sha256(data).hexdigest()==row['sha256']
        return data
def rows(text,kind='ENCLOSED_NATIVE'):return [l.split() for l in text.splitlines() if l.startswith(kind+' ')]
def run():
    mp.mp.dps=90;variants={};observations=[];maximum_seconds=0
    previous=json.loads(actual('SCIENCE03_POOLED_ANALYTIC_GEOMETRY_EVIDENCE.zip','qualification.json'))
    source=REPO/'src/process/macropore/mod_macropore_pooled_reference_enclosure.f90';text=source.read_text();rules={}
    for name in ('gx','gw'):
        block=re.search(name+r'\(14\)=\[ &(.*?)\]',text,re.S).group(1)
        rules[name]=[quad(x) for x in re.findall(r'([-+\d.eE]+)_real128',block)]
        assert len(rules[name])==14
    moment_errors=[]
    for degree in range(28):
        value=mp.fsum(w*x**degree for x,w in zip(rules['gx'],rules['gw']))
        target=mp.mpf(0) if degree%2 else mp.mpf(2)/(degree+1)
        moment_errors.append(abs(value-target));assert abs(value-target)<mp.mpf('1e-32')
    assert all(w>0 for w in rules['gw']) and all(abs(x)<1 for x in rules['gx'])
    idealx,idealw=mp.gauss_quadrature(14,'legendre')
    assert max(abs(a-b) for a,b in zip(rules['gx'],idealx))<mp.mpf('1e-33')
    assert max(abs(a-b) for a,b in zip(rules['gw'],idealw))<mp.mpf('1e-33')
    for opt in ('O0','O2'):
        r=load(RAW/f'{opt}-result.json');variants[opt]=r
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
            assert sha(e['object'])==e['object_sha256']
        for mode,run in r['runs'].items():
            trial=run['trial'];assert trial['returncode']==0 and trial['seconds']<20
            maximum_seconds=max(maximum_seconds,trial['seconds'])
            assert sha(Path(r['folder'])/mode/'own-component.bin')==run['input_sha256']==sha(run['input'])
            if mode in ('base','cycle','calibrated'):
                assert run['cold']['stdout']==trial['stdout'] and run['cold']['returncode']==0 and run['cold']['seconds']<20
                for t in rows(trial['stdout']):
                    node,day,cap=map(int,t[1:4]);value=mp.mpf(float(t[4]));error=mp.mpf(float(t[5]));status,used,paid,panels,range_panels,depth=map(int,t[6:12])
                    oracle=load(ROOT/'pooled-reference'/f'oracle-{mode}-{day}.json');truth=mp.mpf(json.loads(oracle['stdout'])['value'])
                    difference=abs(value-truth)
                    assert difference<=error<=mp.mpf(float(2e-15))
                    assert status==1 and paid<=cap==20000 and panels<=256 and depth<=64 and t[-2:]==['T','T']
                    observations.append(dict(opt=opt,mode=mode,day=day,work=paid,panels=panels,error=str(difference),allowance=str(error),range_panels=range_panels,depth=depth))
            elif mode in ('work-refusal','panel-refusal'):
                for t in rows(trial['stdout']):
                    assert t[4:6]==['0.00000000000000000E+00','0.00000000000000000E+00'] and t[-2:]==['F','F']
                    if mode=='work-refusal':assert int(t[6])==2 and int(t[8])==int(t[3])+1==1001
                    else:assert int(t[6])==5 and int(t[9])==32
                direct=rows(r['runs']['calibrated']['trial']['stdout'])
                retry=rows(trial['stdout'],'ENCLOSED_RETRY');assert [t[1:] for t in retry]==[t[1:] for t in direct]
                assert run['cold_after_refusal']['returncode']==0 and run['cold_after_refusal']['stdout']==r['runs']['calibrated']['trial']['stdout']
            elif mode=='zero':
                assert all(t[4:6]==['0.00000000000000000E+00','0.00000000000000000E+00'] and int(t[6])==1 and t[-2:]==['T','T'] for t in rows(trial['stdout']))
        fixed=load(ROOT/'pooled-reference'/f'{opt}-result.json')
        assert all(t['stdout']==previous['variants'][opt]['native']['runs'][k]['stdout'] for k,t in fixed['runs'].items())
        disc=load(ROOT/'pooled-reference-disc'/f'{opt}-result.json')
        assert len(disc['independent_audit']['cases'])==25 and disc['independent_audit']['work']==800
    assert all(variants['O0']['runs'][k]['trial']['stdout']==variants['O2']['runs'][k]['trial']['stdout'] for k in variants['O0']['runs'])
    paths=load(ROOT/'pooled-contact-path/audit.json')
    column=load(ROOT/'pooled-enclosure-column/audit.json')
    assert column['status']=='SELECTED_TWO_CELL_NATIVE_REFERENCE_ONE_PAID_BUDGET_AND_INDEPENDENT_ORACLE_PASS_O0_O2'
    result=dict(status='SELECTED_NATIVE_SCHEMA3_SPATIAL_REFERENCE_ENCLOSURE_PASS_O0_O2',source_base_commit='064c4e35e8b2a0083b61f72652e8c224a360a6da',
        observations=observations,variants=variants,column=column,gauss14=dict(source_sha256=sha(source),maximum_moment_error=str(max(moment_errors)),degree=27,positive=True),
        coefficient_paths=paths,native_disc_controls=25,independent_complex_controls_per_variant=800,
        prior_fixed_rule_observations_exact=True,all_fresh_component_reads_exact=True,real_refusal_direct_retry_and_postrefusal_cold_exact=True,
        maximum_native_route_seconds=maximum_seconds,
        numerical_scope='Conditional real128/libquadmath analytic-disc/Gauss enclosure including inverse/time/S0/geometry, front-band and final-word uncertainty. Not formal IEEE/libm proof. One selected cell reference query includes its fresh preparation; no complete multi-cell coupled-proposal or batched-reference cost claim.',
        precursor='Actual first native Gauss16 calibrated endpoint refuses at20001with immutable owner. Its exact source/objects/output retained; final14point rule qualifies the same ideal-Gauss inequality under the unchanged gates.',
        owner_scope='Prescribed source-derived native component history, not an accepted coupled physical cycle; queried T is not committed to the history owner by this component.',
        native_outer_component_implemented=True,selected_two_cell_reference_query_budget_qualified=True,
        native_whole_coupled_proposal_qualified=False,coupled_exchange_implemented=False,
        schema3_FMR_restart_admitted=False,current198_runtime_integration=False,production_changed=False,
        original_model_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);print('maximum selected work',max(r['work'] for r in observations),'maximum native seconds',maximum_seconds)
if __name__=='__main__':run()
