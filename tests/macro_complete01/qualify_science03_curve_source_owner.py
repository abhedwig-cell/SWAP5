"""Same-owner native curve source: original-history checks and strict scope."""
import json,time,subprocess
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
from science03_original_node_oracle import OriginalNodeOracle
RAW=PREVIOUS.parent/'curve-source-owner'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    for opt,r in variants.items():
        assert r['preparation_work']==6775 and r['first_query_total']==6855
        assert sha(r['input'])==r['input_sha256']== '15303af57cc704f899b58a796184f9be6281a47497e2a16215dbd13e0e346674'
        for s in r['fresh_objects']:
            assert sha(REPO/s['original_source'])==s['source_sha256']==sha(s['source']) and sha(s['object'])==s['object_sha256']
            assert s['compile']['returncode']==0 and s['compile']['seconds']<20
            git=subprocess.check_output(['git','show',head+':'+s['original_source']],cwd=REPO)
            assert git.replace(b'\r\n',b'\n')==Path(s['source']).read_bytes().replace(b'\r\n',b'\n')
        for e in r['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for field in ('executable','link_response'):assert sha(r[field])==r[field+'_sha256']
        assert r['link']['returncode']==0 and r['link']['seconds']<20
        for label,t in r['runs'].items():
            assert t['returncode']==0 and t['seconds']<20
            assert (Path(r['folder'])/label/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
            assert int(rows(t['stdout'],'OWNER_TOTAL')[0][1])<=20000
        assert r['cold']['stdout']==r['runs']['points']['stdout'] and r['cold']['seconds']<20 and r['cold']['returncode']==0
        assert (Path(r['folder'])/'cold/own-component.bin').read_bytes()==Path(r['input']).read_bytes()
        failed=r['runs']['query-budget']['stdout'];direct=r['runs']['points']['stdout']
        assert rows(failed,'FIRST')[0][1:]==['2','80','6855','0','0','F','root-point-law']
        for suffix in ('_WIDE','_VALUE'):
            assert rows(failed,'FRESH_RETRY'+suffix)[0][1:]==rows(direct,'FIRST'+suffix)[0][1:]
        compat=load(RAW/f'{opt}-compatibility.json');assert compat['all_native_output_identical']
        for k,t in compat['new']['runs'].items():assert t['stdout']==compat['old']['runs'][k]['stdout'] and t['seconds']<20
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    source=PREVIOUS.parent/'pooled-reference/O0-result.json';text=load(source)['runs']['calibrated-8']['stdout']
    checks=[]
    # Separate complete selected routes: each carries its actually executed
    # native source prefix through that point plus both independent histories.
    for domain,index in ((0,2),(1,7)):
        started=time.monotonic();native=variants['O0']['runs']['points']['stdout']
        wr=list(map(quad,rows(native,'ROOT_WIDE')[index][1:]));vr=rows(native,'ROOT_VALUE')[index][1:]
        gap,ge,root,re,height,he=wr
        now=OriginalNodeOracle(text,1,mp.mpf(.98));birth=OriginalNodeOracle(text,1,mp.mpf(.98))
        ts,tr,sm,alpha,H,diam,p1,p2,M=now.cfg;group=now.groups[-1];f=group[0]
        A=sum(g['w0'][domain] for g in group)-group[1]['c0'][domain]
        B=sum(g['w1'][domain]-g['w0'][domain] for g in group)-(group[1]['c1'][domain]-group[1]['c0'][domain])
        C=f['c0'][domain];D=f['c1'][domain]-C
        entry=mp.mpf(3) if A>=0 else 3-A/B;R=mp.sqrt(4-entry)/2;b=4-R*R
        x=(A+B*(b-3))/(C+D*(b-3))
        assert abs(R-root)<=re and abs(x-height)<=he
        t4,e4=now.full(mp.mpf(4));tb,eb=birth.full(b);inc=t4-tb
        assert abs(inc-gap)<=ge+e4+eb
        deriv=H*(B*C-A*D)/(C+D*(b-3))**2;scale=mp.sqrt(4-entry)
        wall=4*(p1,p2)[domain]/diam*mp.sqrt(1-sum(f['c1']))
        theta=f['th1'];phi=wall*sm*((ts-theta+inc)/(ts-tr))**alpha*deriv*scale
        # GWL comes from the actual original column stocks/capacities.
        remainder=sum(g['w1'][domain] for g in group);gwl=mp.mpf(0)
        for g in reversed(group):
            if remainder>=g['c1'][domain]:remainder-=g['c1'][domain];gwl+=1
            else:gwl+=remainder/g['c1'][domain];break
        moisture=mp.mpf(float(.33))+(1-mp.mpf(float(.33)))*(1-((ts-theta)/(ts-tr))**alpha)
        # The physical request owns a binary64 head; its constructor rounds
        # GWL and subtracts the cell offset in that interface kind. An exact
        # stock-rational head is a different input, not a source-kernel oracle.
        supplied_head=mp.mpf(float(gwl)-1)
        darcy=2*R*deriv*scale*8*mp.mpf(float(.15))*(p1,p2)[domain]/diam**2*moisture*(supplied_head-x-mp.mpf(float(-.2)))
        native_phi,native_darcy=map(lambda z:mp.mpf(float(z)),vr[1:3]);pe,de=map(quad,vr[4:6])
        assert abs(phi-native_phi)<=pe and abs(darcy-native_darcy)<=de,dict(domain=domain,phi=str(phi),np=str(native_phi),pe=str(pe),darcy=str(darcy),nd=str(native_darcy),de=str(de),gwl=str(gwl),deriv=str(deriv),wall=str(wall))
        native_work=int(rows(native,'ROOT')[index][3]);work=native_work+now.work+birth.work+24
        seconds=time.monotonic()-started;assert work<=20000 and seconds<20
        checks.append(dict(domain=domain+1,coordinate='.5',increment=str(inc),reference_difference=str(abs(inc-gap)),native_reference_error=str(ge),independent_estimated_error=str(e4+eb),phi=str(phi),darcy=str(darcy),phi_difference=str(abs(phi-native_phi)),darcy_difference=str(abs(darcy-native_darcy)),whole_paid_work=work,seconds=seconds))
    result=dict(status='SELECTED_NATIVE_CURVE_SOURCE_OWNER_PASS_O0_O2',implementation=head,variants=variants,independent_original_history_checks=checks,source_record=str(source),source_record_sha256=sha(source),
        compatibility={o:load(RAW/f'{o}-compatibility.json') for o in ('O0','O2')},preparation_work=6775,first_query_total=6855,
        actual_prepare_limit=6774,actual_query_limit=6854,failed_and_fresh_total=13710,
        scope='Original prescribed two-node four-group component. Both current clocks reconstructed before availability. Explicit native node1 young height/root curve; exact zero/group-start and literal1e-400 positive increment; candidate/config/physical/budget guards, real refusal/fresh recovery and exact own-component cold bytes. Default cached root route output unchanged. Conditional real128/libquadmath analytic guards and independent original-history/tanh-sinh numerical checks, not formal IEEE proof.',
        native_owner_curve_qualified=True,complete_native_potential=False,native_reference_published=False,physical_step_committed=False,whole_coupled_source_qualified=False,amounts_inventory_qualified=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],checks)
if __name__=='__main__':run()
