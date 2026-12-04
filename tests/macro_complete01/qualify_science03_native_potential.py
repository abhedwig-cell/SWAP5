"""Complete native selected potential, actual shared ledger and preserved oracle."""
import json,re,subprocess
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_point_source import rows
from qualify_science03_pooled_enclosure import actual
RAW=PREVIOUS.parent/'native-complete-potential'
def load(p):return json.loads(Path(p).read_text())
def verify_source(e,head):
    assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
    assert sha(e['object'])==e['object_sha256']
    assert e['compile']['returncode']==0 and e['compile']['seconds']<20
    g=subprocess.check_output(['git','show',head+':'+e['original_source']],cwd=REPO)
    assert g.replace(b'\r\n',b'\n')==Path(e['source']).read_bytes().replace(b'\r\n',b'\n')
def run():
    mp.mp.dps=75;head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    oracle=json.loads(actual('SCIENCE03_CURRENT_CURVE_NATIVE_EVIDENCE.zip','raw/native-curve-packet/audit.json'))
    negative=json.loads(actual('SCIENCE03_CURVE_PROFILE_EVIDENCE.zip','qualification.json'))
    differences={};preservation={}
    for opt,r in variants.items():
        assert sha(r['input'])==r['input_sha256']=='15303af57cc704f899b58a796184f9be6281a47497e2a16215dbd13e0e346674'
        for field in ('executable','link_response'):assert sha(r[field])==r[field+'_sha256']
        for e in r['fresh_objects']:verify_source(e,head)
        for e in r['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        assert r['link']['returncode']==0 and r['link']['seconds']<20 and r['total_work']==19988
        for label,t in r['runs'].items():
            assert t['returncode']==0 and t['seconds']<20
            assert (Path(r['folder'])/label/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
            out=t['stdout'];assert rows(out,'POTENTIAL_PREP')[0][1]=='6069'
            if label=='guards':
                assert rows(out,'POTENTIAL_GUARDS')[0][1]=='6154'
                assert not rows(out,'POTENTIAL_VALUES') and not rows(out,'POTENTIAL_CLOCKS');continue
            assert rows(out,'POTENTIAL')[0][1:]==(['2','13919','19988','76','4','6','9771','F','potential-final-write'] if label=='late' else ['1','13919','19988','76','4','6','9771','T','potential-complete'])
            if label=='late':assert not rows(out,'POTENTIAL_VALUES') and not rows(out,'POTENTIAL_CLOCKS')
        assert r['runs']['fresh']['stdout']==r['runs']['direct']['stdout']
        t=r['runs']['direct']['stdout'];v=list(map(quad,rows(t,'POTENTIAL_VALUES')[0][1:]));clocks=list(map(lambda x:mp.mpf(float(x)),rows(t,'POTENTIAL_CLOCKS')[0][1:]))
        assert len(v)==4 and all(x>0 for x in v) and sum(v[2:])<=mp.mpf('2e-15')
        assert all(mp.mpf(0)<e<=mp.mpf(float(2e-15)) for e in clocks[2:])
        ref=oracle['variants'][opt]['direct'];assert ref['input_sha256']==r['input_sha256']
        d=[abs(v[i]-mp.mpf(ref['domain_values'][i])) for i in range(2)]
        assert all(d[i]<=v[2+i]+mp.mpf(ref['domain_allowances'][i]) for i in range(2))
        assert abs(clocks[0]-mp.mpf(ref['current_reference_centre']))<=clocks[2]+mp.mpf(ref['prepared_current_reference_allowance'])
        # Node2's current reference is separately qualified on the actual
        # original clipped prefix/window, not inferred from node1's curve.
        pub=json.loads(actual('SCIENCE03_REVERSAL_PUBLICATION_EVIDENCE.zip','qualification.json'))
        assert pub['input_sha256']==r['input_sha256']
        for i,check in enumerate(pub['checks']):
            assert abs(clocks[i]-mp.mpf(check['independent_value']))<=clocks[2+i]+mp.mpf(check['independent_estimated_error'])
        assert clocks[1]==mp.mpf(pub['checks'][1]['reference'])
        fixed=list(map(mp.mpf,negative['outer_negative_controls'][0]['fixed_profile_values']))
        assert all(abs(v[i]-fixed[i])>v[2+i]+mp.mpf(negative['outer_negative_controls'][0]['sampled_inner_allowances'][i]) for i in range(2))
        differences[opt]=dict(native_values=list(map(str,v[:2])),native_allowances=list(map(str,v[2:])),bounded_oracle_values=ref['domain_values'],differences=list(map(str,d)),current_reference=list(map(str,clocks)),fixed_rule_negative_differences=[str(abs(v[i]-fixed[i])) for i in range(2)])
        c=load(RAW/f'{opt}-default-curve.json');assert c['default_output_exact']
        assert c['old']['trial']['stdout']==c['new']['trial']['stdout']==c['new']['cold']['stdout']
        for e in c['new']['sources']:verify_source(e,head)
        assert rows(c['new']['trial']['stdout'],'CURVE_PREP')[0][1:]==['1','2876','34','28']
        assert rows(c['new']['trial']['stdout'],'CURVE_CONTROLS_PASS')[0][1]=='9520'
        p=load(RAW/f'{opt}-default-source.json');assert p['default_output_exact']
        for k,t in p['new']['runs'].items():assert t['stdout']==p['old']['runs'][k]['stdout'] and t['returncode']==0 and t['seconds']<20
        for e in p['new']['fresh_objects']:verify_source(e,head)
        preservation[opt]=dict(curve=c,source=p)
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    text=(REPO/'src/process/macropore/mod_macropore_pooled_potential_partition.f90').read_text();rules={}
    for name in ('gx','gw'):
        block=re.search(name+r'\(14\)=\[ &(.*?)\]',text,re.S).group(1)
        rules[name]=[quad(x) for x in re.findall(r'([-+\d.eE]+)_real128',block)]
        assert len(rules[name])==14
    assert all(w>0 for w in rules['gw']) and all(abs(x)<1 for x in rules['gx'])
    moments=[]
    for degree in range(28):
        error=abs(mp.fsum(w*x**degree for x,w in zip(rules['gx'],rules['gw']))-(0 if degree%2 else mp.mpf(2)/(degree+1)))
        assert error<mp.mpf('1e-32');moments.append(str(error))
    result=dict(status='SELECTED_COMPLETE_NATIVE_NODE1_POTENTIAL_AND_CLOCK_PACKET_PASS_O0_O2',implementation=head,variants=variants,comparison=differences,default_preservation=preservation,
        total_work=19988,preparation_work=6069,potential_work=13919,remaining_visits=12,regions=76,panels=4,panel_attempts=6,curve_work=9771,late_limit=19987,
        gauss14_moment_errors=moments,primitive_tail_allocation='2e-17; default2e-20unchanged; all propagated reference/flux criteria remain2e-15',
        scope='Original prescribed two-node/four-group component; complete node1 both-domain K100potential and both prepared current clocks. Shared native source/partition/analytic Darcy/old/max/Phi remainder under one20000ledger, native root-age physical leaf. Actual final-write refusal/no partial packet, immutable native words/fresh own-component recovery, exact default source/curve policies. Comparison uses previously preserved bounded hybrid and original-history evidence, not an unpriced fresh oracle joined to the19988route. Conditional real128/libquadmath analytic/ideal-Gauss guards, not formal IEEE proof.',
        selected_complete_native_potential_qualified=True,general_native_potential=False,source_amount_qualified=False,water_inventory_qualified=False,whole_coupled_source_qualified=False,native_reference_published=False,physical_step_committed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False,
        next_action='Map the selected actual native potential/current-clock packet into a same-state source-amount request and independent both-row water inventory. Measure complete cost;12remaining visits do not prove host/amount/coupled admission. All-node physical sources/general clipped histories and coupled/rollback/whole-native/canonical/day65/66/full/independent applications remain mandatory.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],differences)
if __name__=='__main__':run()
