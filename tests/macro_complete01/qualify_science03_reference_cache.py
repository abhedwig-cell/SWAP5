"""Bounded common-reference observations; distinct physical point truth and exact recovery."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows,scalars
from run_science03_pooled_geometry_integral import quad
from qualify_science03_root_age_density import weighted
from qualify_science03_pooled_enclosure import actual
from audit_science03_pooled_stock_native import parse
ROOT=PREVIOUS.parent;RAW=ROOT/'reference-observation-cache'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    oracle={key:load(sorted(RAW.glob('oracle-'+key+'-*.json'))[-1]) for key in ('first','second','shifted','far')}
    for r in oracle.values():
        assert r['work']<=20000 and r['seconds']<20 and sha(RAW/('source-'+r['source_sha256']+'.py'))==r['source_sha256']
        assert r['input_sha256']==variants['O0']['input_sha256']
    prior=json.loads(actual('SCIENCE03_NATIVE_HYPERBOLIC_EVIDENCE.zip','qualification.json'))
    data=parse(Path(variants['O0']['input']).read_bytes());group=data['frames'][-2:];observations=[]
    for opt,r in variants.items():
        for e in r['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for mode,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            if mode=='init-budget':assert rows(trial['stdout'],'CACHE_INIT_REFUSED')[0][1:]==['2','8807','cache-init-budget'];continue
            if mode in ('budget','late'):
                t=rows(trial['stdout'],'CACHE_FIRST')[0];assert t[1:4]==(['2','194','9001'] if mode=='budget' else ['2','227','9034'])
                assert t[7:9]==['F','F'] and t[-1]==('root-reference-window' if mode=='budget' else 'root-point-law')
                assert not rows(trial['stdout'],'CACHE_FIRST_VALUE')
                assert rows(trial['stdout'],'CACHE_EXHAUSTED')[0][-3:]==['F','F','owner-check-budget'];continue
            uncached=mode=='uncached';guard=51 if mode=='guards' else 0
            assert rows(trial['stdout'],'CACHE_PREP')[0][1]==('8804' if uncached else '8807')
            for label in ('FIRST','SECOND','FAR'):
                prefix='CACHE_'+label;t=rows(trial['stdout'],prefix)[0]
                used,paid,source_work,cache_work=map(int,(t[2],t[3],t[4],t[6]))
                expected=dict(FIRST=(226,9030,197,0),SECOND=(226,9256,197,0),FAR=(320,9576,293,0)) if uncached else dict(FIRST=(227,9034,197,1),SECOND=(31,9065+guard,0,8),FAR=(323,9388+guard,293,3))
                assert (used,paid,source_work,cache_work)==expected[label] and t[1]=='1' and t[7]=='T' and t[-1]=='complete'
                assert t[8]==('T' if label=='SECOND' and not uncached else 'F')
                key='shifted' if mode=='shifted' and label=='SECOND' else label.lower();expected_truth=oracle[key]
                c=list(map(quad,rows(trial['stdout'],prefix+'_COORD')[0][1:]));assert c[10]==quad(expected_truth['coordinate'])
                for centre,radius,key2 in ((c[0],c[1],'height'),(c[2],c[3],'birth'),(c[4],c[5],'root'),(c[6],c[7],'derivative'),(c[8],c[9],'root_scale')):
                    assert abs(centre-mp.mpf(expected_truth[key2]))<=radius
                inc=rows(trial['stdout'],prefix+'_INCREMENT')[0];sigma=quad(inc[2]);assert abs(mp.mpf(float(inc[1]))-mp.mpf(expected_truth['increment']))<=sigma<=mp.mpf(float(2e-15))
                domain=expected_truth['domain'];nominal=mp.mpf(float(.5));diam=mp.mpf(10);deficit=mp.mpf(float(.405))-mp.mpf(group[0]['time'][3]);denom=mp.mpf(float(.405))-mp.mpf(float(.055))
                wall=4*nominal/diam*mp.sqrt(1-sum(map(mp.mpf,group[0]['capacity_end'])))
                q=[wall,mp.mpf(float(2.129973435840454)),mp.mpf(float(.7873493975544719)),deficit,denom,0,deficit+mp.mpf(expected_truth['increment']),mp.mpf(float(.33)),mp.mpf(float(.15)),nominal,mp.mpf(100 if mode=='darcy' else 1),diam,(mp.mpf(1) if domain==1 else mp.mpf(float(.5)))-mp.mpf(expected_truth['height'])-mp.mpf(float(-.2))]
                truth=[x*mp.mpf(expected_truth['root_scale']) for x in weighted(q,mp.mpf(expected_truth['root']),mp.mpf(expected_truth['derivative']))]
                v=rows(trial['stdout'],prefix+'_VALUE')[0];native=scalars(v[1:4]);bounds=list(map(quad,v[4:7]));diff=[abs(a-b) for a,b in zip(native,truth)]
                assert all(a<=b for a,b in zip(diff,bounds))
                if label=='SECOND' and not uncached:assert sigma==mp.mpf(float(sigma))
                observations.append(dict(opt=opt,mode=mode,point=label,work=used,total_work=paid,cache_work=cache_work,physical_errors=list(map(str,diff)),bounds=list(map(str,bounds))))
            if uncached:
                old=prior['variants'][opt]['runs']['phi']['stdout']
                for suffix,old_prefix in (('COORD','OWNED_COORD'),('INCREMENT','OWNED_INCREMENT'),('VALUE','OWNED_VALUE')):
                    assert rows(trial['stdout'],'CACHE_SECOND_'+suffix)[0][1:]==rows(old,old_prefix)[0][1:]
            else:
                first_sigma=quad(rows(trial['stdout'],'CACHE_FIRST_INCREMENT')[0][2]);second_sigma=quad(rows(trial['stdout'],'CACHE_SECOND_INCREMENT')[0][2]);assert second_sigma>first_sigma
        for label in ('phi-cold','budget-cold','late-cold'):assert r['runs'][label]['stdout']==r['runs']['phi']['stdout']
        shifted=rows(r['runs']['shifted']['stdout'],'CACHE_SECOND_COORD')[0];first=rows(r['runs']['shifted']['stdout'],'CACHE_FIRST_COORD')[0]
        assert quad(shifted[3])!=quad(first[3]) and abs(quad(shifted[3])-quad(first[3]))<quad(shifted[4])+quad(first[4])
        for p in Path(r['folder']).rglob('own-component.bin'):assert p.read_bytes()==Path(r['input']).read_bytes()
    assert all(variants['O0']['runs'][label]['stdout']==variants['O2']['runs'][label]['stdout'] for label in variants['O0']['runs'])
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_BOUNDED_SAME_OWNER_REFERENCE_CACHE_CROSS_DOMAIN_AND_SHIFTED_TIME_PASS_O0_O2',variants=variants,independent_oracles=oracle,observations=observations,
        cached_preparation_work=8807,uncached_preparation_work=8804,first_query_work=227,reused_query_work=31,uncached_second_query_work=226,
        reference_reuse_proof_work=8,far_query_work=323,three_query_total_work=9388,late_limit=9033,late_refusal_work=9034,init_limit=8806,init_refusal_work=8807,
        uncached_second_point_exact=True,foreign_views_refused_before_lookup=True,nearby_unequal_time_centres_qualified=True,
        native_source_component_exact=True,original_periods_launched=0,production_changed=False,current198_runtime_integration=False,
        scope='Original prescribed two-cell context; selected node1 common-reference observations shared across actual distinct domain points with paid interval error. Conditional real128 bounds, not formal IEEE proof or complete quadrature/field acceptance.',
        complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
