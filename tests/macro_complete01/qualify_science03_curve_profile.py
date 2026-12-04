"""Full native sample cost and genuine refusal, with outer-error negative gate."""
import json,subprocess
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_point_source import rows
from qualify_science03_pooled_enclosure import actual
RAW=PREVIOUS.parent/'curve-source-profile'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    previous=json.loads(actual('SCIENCE03_CACHED_PROFILE_EVIDENCE.zip','qualification.json'))
    certified=json.loads(actual('SCIENCE03_CURRENT_CURVE_NATIVE_EVIDENCE.zip','raw/native-curve-packet/audit.json'))
    controls=[]
    for opt,r in variants.items():
        for field in ('source','object','executable','link_response','input'):assert sha(r[field])==r[field+'_sha256']
        assert sha(REPO/r['original_source'])==r['source_sha256']
        git=subprocess.check_output(['git','show',head+':'+r['original_source']],cwd=REPO)
        assert git.replace(b'\r\n',b'\n')==Path(r['source']).read_bytes().replace(b'\r\n',b'\n')
        for e in r['basis']['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for e in r['basis']['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        assert all(r[k]['returncode']==0 and r[k]['seconds']<20 for k in ('compile','link'))
        assert r['total_work']==10931 and r['external_visits']==35
        for label,t in r['runs'].items():
            assert t['returncode']==0 and t['seconds']<20
            assert (Path(r['folder'])/label/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
            late=label=='late';out=t['stdout'];result=rows(out,'PROFILE_RESULT')[0]
            assert rows(out,'PROFILE_PREP')[0][1:4]==['35','6775','6810']
            assert result[1:]==(['F','43','43','10931','10930'] if late else ['T','43','0','10931','20000'])
            points=rows(out,'PROFILE_POINT');assert len(points)==42
            assert all(p[5]=='1' and p[8]=='T' for p in points[:-1])
            if late:
                assert points[-1][-1]=='root-point-law' and points[-1][5]=='2' and points[-1][8]=='F'
                assert not rows(out,'PROFILE_ESTIMATE') and not rows(out,'PROFILE_GEOMETRY')
                continue
            assert points[-1][5]=='1' and points[-1][8]=='T'
            assert all(d[3]=='0' for d in rows(out,'PROFILE_DETAIL'))
            geometry=list(map(quad,rows(out,'PROFILE_GEOMETRY')[0][1:]))
            # A small coverage discrepancy still exceeds pointwise geometry
            # bounds: a sampled inner allowance is not an outer remainder.
            assert abs(geometry[1]-geometry[3])>geometry[5]
            if label in ('phi','darcy'):
                vals=list(map(quad,rows(out,'PROFILE_ESTIMATE')[0][1:]))
                old=list(map(quad,rows(previous['variants'][opt]['runs'][label]['stdout'],'PROFILE_ESTIMATE')[0][1:]))
                for d in range(2):assert abs(vals[d]-old[d])<=vals[4+d]+old[4+d]
                if label=='darcy':
                    reference=certified['variants'][opt]['direct']
                    errors=[abs(vals[d]-mp.mpf(reference['domain_values'][d])) for d in range(2)]
                    assert all(errors[d]>vals[4+d]+mp.mpf(reference['domain_allowances'][d]) for d in range(2))
                    controls.append(dict(opt=opt,fixed_profile_values=list(map(str,vals[:2])),certified_values=reference['domain_values'],differences=list(map(str,errors)),sampled_inner_allowances=list(map(str,vals[4:])),role='Negative outer/max-error control. Complete query availability does not admit a flux.'))
        assert r['runs']['fresh']['stdout']==r['runs']['phi']['stdout']
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    result=dict(status='SELECTED_FULL_NATIVE_SOURCE_SAMPLE_COST_PASS_OUTER_MAX_CERTIFICATE_OPEN_O0_O2',implementation=head,variants=variants,outer_negative_controls=controls,
        total_work=10931,queries=43,external_actual_source_visits=35,preparation_work=6775,query_work=4121,refused_limit=10930,
        previous_recorded_cost=16953,previous_metadata_cost=19,equal_endpoint_pricing_previous_cost=16969,equal_pricing_saved_visits=6038,
        scope='Original selected node1 both-domain fixed three-panel Gauss14 sampling, actual typed native source owner, controlled K1/K100 hydraulics. Each capacity and stock endpoint visit is separately charged. All43material queries, actual last-leaf refusal, no partial aggregate, exact native bytes and fresh cold recovery. Sampling cost/coverage only; no outer error, full native flux, source amount or physical-step admission.',
        all_selected_queries_available=True,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,source_amount_qualified=False,water_inventory_qualified=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False,
        next_action='Implement native analytic max partition and outer remainder under the same20000ledger; preserve one physical candidate and final same-state refresh, then amount/both-row/inventory/coupled/native/canonical/application gates.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],controls)
if __name__=='__main__':run()
