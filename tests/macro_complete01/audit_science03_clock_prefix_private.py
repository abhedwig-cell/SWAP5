"""Private opaque prefix: measured derivative identity, paid work, ledgers and native qualification."""
import json,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'clock-prefix-probe'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stderr'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label)]
def tree(folder):return {p.relative_to(folder).as_posix():sha(p) for p in Path(folder).rglob('*.bin')}
def groups(trial):
    out=[]
    for l in [x.split() for x in trial['stderr'].splitlines()]:
        if not l:continue
        if l[0]=='REFINE21_CONFIGURED':out.append(dict(configured=l,candidates=[],derivatives=[],sources=[]))
        elif l[0]=='REFINE21_CANDIDATE_BEGIN':out[-1]['candidates'].append(l)
        elif l[0]=='CLOCK26_DERIV':out[-1]['derivatives'].append(l)
        elif l[0]=='REFINE128_PROVIDER':out[-1]['sources'].append(l)
    return out
def run():
    contract=load(ROOT/'clock26-diagnostic/audit.json');profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));diag=load(ROOT/'clock-prefix-diagnostic'/(opt+'-result.json'))
        old=load(ROOT/'clock26-diagnostic'/(opt+'-result.json'));ledger=load(ROOT/'clock-prefix-ledgers'/(opt+'-result.json'))
        recovery=load(ROOT/'clock-prefix-recovery'/(opt+'-result.json'));trajectory=load(ROOT/'clock-prefix-trajectory'/(opt+'-result.json'))
        baseline=load(ROOT/'bounded-runtime-trajectory'/(opt+'-result.json'));ref=load(ROOT/'clock-prefix-reference'/(opt+'-result.json'))
        oldref=load(ROOT/'bounded-runtime-reference'/(opt+'-result.json'));build=r['build']
        assert build['complete'] and build['fresh_compilations']==198 and len(build['objects'])==198
        assert all(e['recipe']['returncode']==0 and e['recipe']['seconds']<e['compiler_preparation_timeout_seconds'] for e in build['objects'])
        assert rows(r['trial'],'REFINE_ADMISSION','stdout')[0][4:7]==['T','T','T']
        assert r['result_owner_sha256']=='22f1c3645ee49af88d0c0e7fde9a3d4d6f26d0318b3cbc1c66174251eed2d678'
        assert tree(r['folder'])=={k:v for k,v in tree(diag['folder']).items() if not k.startswith('point-')}
        assert ledger['all_prior_stdout_and_native_bytes_exact'] and ledger['trial']['stdout']==r['trial']['stdout']
        before=groups(old['trial']);after=groups(diag['trial']);assert len(before)==2 and len(after)==3
        for a,b in zip(before,after):
            assert int(b['configured'][3])-int(a['configured'][3])==606
            assert len(a['derivatives'])==len(b['derivatives'])==9
            for x,y,hx,hy in zip(a['derivatives'],b['derivatives'],a['candidates'],b['candidates']):
                assert x[1:5]==y[1:5] and hx[1:3]==hy[1:3] and hx[7:]==hy[7:]
                assert x[8:11]==y[8:11],'printed real128 prefix/global bounds changed'
                assert struct.pack('<d',float(x[10]))==struct.pack('<d',float(y[10])),'native real64 published bound changed'
                assert int(x[6])-int(x[5])==552 and int(y[6])-int(y[5])==56
                assert int(x[7])-int(x[6])==int(y[7])-int(y[6])==12
        physical=rows(ledger['trial'],'REFINE128_PHYSICAL');assert [int(a[3]) for a in physical]==[15067,16210,16501]
        temporal=rows(ledger['trial'],'REFINE128_TEMPORAL');assert len(temporal)==1 and float(temporal[0][3])<1
        ledgers=[]
        with localcontext() as c:
            c.prec=100;B=lambda v:D.from_float(float(v));F=B(.95)
            for data,a in zip(rows(ledger['trial'],'MATERIAL_INTERVAL_DIAGNOSTIC'),physical):
                assert data[1:3]==['0','1'];vals=list(map(B,data[3:]));begin,end=vals[:2];dt=end-begin
                assert B(a[1])==begin and B(a[2])==dt
                error=dt*B(a[4]);face=dt*F*(vals[7]-vals[6]-1)
                matrix=[F*(vals[8+i]-vals[4+i]) for i in range(2)]
                cell=[matrix[0]-face-dt*vals[14],matrix[1]+face-dt*vals[15]]
                cp=sum(vals[12+i]-vals[10+i] for i in range(2))-dt*(1-vals[14]-vals[15])
                total=sum(matrix)+sum(vals[12+i]-vals[10+i] for i in range(2))-dt
                assert max(map(abs,cell))+error<D('2e-15') and abs(cp)+error<D('2e-15') and abs(total)<D('2e-14')
                ledgers.append(dict(begin=str(begin),end=str(end),physical_work=int(a[3]),cell_cm=list(map(str,cell)),cp_cm=str(cp),inventory_cm=str(total),source_error_cm=str(error)))
        assert len(ledgers)==3 and rows(old['trial'],'MATERIAL_INTERVAL_DIAGNOSTIC')[:1]==rows(ledger['trial'],'MATERIAL_INTERVAL_DIAGNOSTIC')[:1]
        reject=rows(recovery['runs']['retry-reject-retry'],'FMR_SOURCE','stdout')
        assert reject[0][1:4]==['16501','9','vertical-reconstruction-budget'] and reject[1][1:4]==['16501','8','work-limit']
        assert recovery['retry_owner_sha256']==r['initial_owner_sha256']
        assert recovery['own18_sha256']==r['result_owner_sha256']
        assert recovery['own19_sha256']=='cebb872c2a074776f92ae8e60c657941879b3d93c91c7ca21c5c88e106ecfaae'
        assert trajectory['final_sha256'] is None and trajectory['refused_owner_sha256']==recovery['own19_sha256']
        folder=Path(trajectory['folder']);previous=Path(baseline['folder'])
        for i in range(1,26):assert (folder/'write'/f'step{i:03d}.bin').read_bytes()==(previous/'write'/f'step{i:03d}.bin').read_bytes()
        assert sha(folder/'write/step026.bin')==r['result_owner_sha256'] and sha(folder/'write/step027.bin')==recovery['own19_sha256']
        for mode,t in trajectory['runs'].items():
            assert len(rows(t,'ARRIVAL_FMR_STATE','stdout'))==(27 if mode=='write' else 26)
            assert rows(t,'FMR_SOURCE','stdout')[-1][1:5]==['20001','0','grown-prefix-contract','0']
        assert tree(ref['folder'])==tree(oldref['folder'])
        for t in (r['trial'],diag['trial'],old['trial'],ledger['trial'],*ref['runs'].values(),*recovery['runs'].values(),*trajectory['runs'].values()):
            assert t['seconds']<20 and not t.get('timed_out')
        profiles[opt]=dict(accepted26=r['result_owner_sha256'],own27=recovery['own19_sha256'],native=tree(r['folder']),
            derivative_groups=after,ledgers=ledgers,stable_inventory=inventory([ledger['trial']]),temporal=temporal,
            reference_native=tree(ref['folder']),recovery_native=tree(recovery['folder']),trajectory_native=tree(trajectory['folder']))
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_OPAQUE_CLOCK_PREFIX26_COMMIT27_NATIVE_RESTART_REFERENCES_AND_LEDGERS_PASS_128_REFUSES28',profiles=profiles,
        contract=contract['status'],
        implementation='Opaque real128past-cohort sum/earliest/found, prepared and charged once per physicalproposal through original exact history-prefix construction. Query uses original full-word prefix binding, paidlookup, then original currentcohort/inheritedseed/globalpad. Unsupported/mismatched context falls back with spentwork retained; exhaustion remains refusal. Only existingpolicy2 prepares it. No accepted/native-state change; no productionintegration.',
        measured='Original18sourcepoints match new first18matrix tuples and printed real128prefix/global bounds; the complete published real64bound is byteexact.552oldscan units become56binding/lookup units per query;606preparation units are paid once, net3858saved over9calls. Printed real128equality does not prove113-bit wordidentity; that explicit word-level check remains with negative binding/budget tests.',
        host='Original26now commits with full/halfwork15067/16210/16501; all3independent actualtheta+macrostock cell/CP/inventory gates pass with sourceerror, plus stable-retention inventory. Actualtemporal1.0009040997198751e-4within unchangedfixturetol1only. Forced16500real16501vertical-reconstructionrefusal; same/direct/ownrefusal-filecold halfretryalso genuinelyrefuses16501after8sources, exactaccepted25owner. Original20000own26cold27nativeexact.',
        trajectory='First25original nativeowners retained;26and27match isolated/native qualification; selected128accepts27then refuses28 beforeRichards with reported20001/source0/grown-prefix-contract/material-arrival-composition. Exact paid-preparation versus contract cause not yet diagnosed; no complete128or time/historyadmission claim. All actual incumbentS7/own15/no-macro/16policy0/16policy2/32policy2/64policy2nativefiles exact.',
        next='Before integration: explicit113-bit cache-copy proof, negative full-word/config/lineage/revision/time/frame binding, unsupported-family and construction/lookup exhaustion tests, plus remaining policy1control on new ABI. Then integrate only if qualified and diagnose sameoriginal28arrival-preparation/contract refusal. Generalprocess/grid/canonical/originalday65/66/full481/finalcold/independentapplication remainopen.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (ROOT/'clock-prefix-private/audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
