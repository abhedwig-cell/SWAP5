"""Audit the paid past-reference memo against unchanged physical/native controls."""
import json,zlib
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
from audit_science03_time_refine import inventory,endpoint
ROOT=PREVIOUS.parent;RAW=ROOT/'current-reference-integrated20'
def load(p):return json.loads(Path(p).read_text())
def files(folder):
    result={}
    for p in Path(folder).rglob('*.bin'):
        data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little'),str(p)
        result[p.relative_to(folder).as_posix()]=sha(p)
    return result
def successful(runs):
    assert all(r['returncode']==0 and r['seconds']<20 for r in runs)
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));old=load(ROOT/'past-begin-integrated20'/(opt+'-result.json'))
        assert r['steps']==32 and all(x['returncode']!=0 and x['seconds']<20 for x in r['runs'])
        f=files(Path(r['folder']));oldf=files(Path(old['folder']))
        for mode in ('write','read'):
            for step in range(1 if mode=='write' else 2,6):
                for suffix in ('.bin','-before.bin','-after.bin'):
                    key=f'{mode}/step{step:03d}'+suffix
                    assert f[key]==oldf[key],key
            for p in (Path(r['folder'])/mode).glob('step*-before.bin'):
                assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
            assert f[mode+'/refusal-owner.bin']==f['write/step005.bin']
        for step in range(2,6):assert f[f'write/step{step:03d}.bin']==f[f'read/step{step:03d}.bin']
        work=[int(l.split()[1]) for l in r['runs'][0]['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')]
        assert work==[9365,10369,14184,16364,18455,20001]
        rows=inventory(r['runs']);assert len(rows)==27
        normal=load(ROOT/'current-reference-integrated19'/(opt+'-result.json'));successful(normal['runs'])
        normalf=files(Path(normal['folder']));normalold=load(ROOT/'locator-integrated19/audit.json')['profiles'][opt]
        assert {k:v for k,v in normalf.items() if k!='checkpoint.bin'}==normalold['files']
        assert normalf['checkpoint.bin']==normalf['write/step001.bin']
        assert inventory(normal['runs'])==normalold['inventory']
        assert endpoint(normal)==normalold['endpoint']
        assert normal['final_sha256']=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
        controls={}
        for action,key in [('static-cold','raw/grown-interval/legacy-FMR/'),('grown-cold','raw/grown-cold/')]:
            c=load(RAW/action/(opt+'-result.json'));successful(c['runs'])
            base=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',key+opt+'-result.json'))
            controls[action]={k:c[k] for k in ('checkpoint_sha256','direct_sha256','restored_sha256')}
            assert all(c[k]==base[k] for k in controls[action])
        phase=load(RAW/'phase-retry'/(opt+'-result.json'));successful(phase['runs'])
        assert phase['status']=='REFINE_TRUE_PHASE_REFUSAL_ROLLBACK_SMALLER_RETRY_EXACT'
        phaseold=json.loads(sealed('SCIENCE03_LOWER_BOUND_INTEGRATED_EVIDENCE.zip','raw/phase/'+opt+'-result.json'))
        assert phase['retry_sha256']==phaseold['retry_sha256']
        active=load(RAW/'active-control'/(opt+'-result.json'));successful([active['native']])
        baseline=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
        physical=lambda s:[l for l in s.splitlines() if l.lstrip().startswith(('FMR_MATERIAL_PASS','FMR_MATERIAL_STATE','FMR_NATIVE_COEFF','FMR_FRAME','SOURCE_CHECK','FMR_MACRO_FREE_CONTROL_PASS'))]
        assert physical(active['native']['stdout'])==physical(baseline['native']['stdout'])
        point=load(ROOT/'current-reference-points20'/(opt+'-result.json'));successful([point['native']])
        assert point['source_checkpoint_sha256']==f['write/step004.bin']
        plines=[l.split() for l in point['native']['stdout'].splitlines()]
        pwork=[list(map(int,t[1:])) for t in plines if t[0]=='CURRENT_POINT_WORK']
        assert pwork==[[1,129,160,820,764,5589],[2,129,160,700,644,9694],[3,142,175,720,657,14125]]
        pfields=[t[2:] for t in plines if t[0]=='PAST_POINT_PHYSICS'];assert len(pfields)==3 and all(len(t)==13 for t in pfields)
        assert 'CURRENT_POINT_GLUE_GUARDS_PASS' in point['native']['stdout']
        unit=load(ROOT/'current-reference-receipt20'/(opt+'-result.json'));successful([unit['native']])
        assert 'CURRENT_RECEIPT_EXTRA_GUARDS_PASS' in unit['native']['stdout']
        assert 'CURRENT_RECEIPT_UNIT_PASS        12171          32' in unit['native']['stdout']
        retry=load(RAW/'sixth-retry'/(opt+'-result.json'));successful(retry['runs'])
        assert retry['status']=='SIXTH_WORK_REFUSAL_ROLLBACK_AND_DIRECT_HALF_RETRY_EXACT' and retry['half_retry_accepted']
        for trial in retry['runs']:
            for before in Path(trial['argv'][-1]).glob('step*-before.bin'):
                assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
                assert sha(before)==retry['source_checkpoint_sha256']==f['write/step005.bin']
        assert retry['retry_sha256']!=retry['source_checkpoint_sha256']
        retry_inventory=inventory(retry['runs']);assert len(retry_inventory)==6
        for trial in retry['runs']:
            sources=[t.split() for t in trial['stdout'].splitlines() if t.lstrip().startswith('FMR_SOURCE')]
            assert sources[-1][1:3]==['17411','12']
        assert f==oldf and rows==inventory(old['runs'])
        actual=[]
        for l in r['runs'][0]['stderr'].splitlines():
            t=l.split()
            if t and t[0]=='MATERIAL_INTERVAL_DIAGNOSTIC' and float(t[3])>=1+4*2**-20:actual.append(t)
        assert len(actual)==3
        # Native J follows14 state/time fields after the diagnostic tag/two flags.
        for t,fields in zip(actual,pfields):assert float(t[17])==float(fields[1]),(t,fields)
        profiles[opt]=dict(sixth_smaller_retry_sha256=retry['retry_sha256'],sixth_retry_inventory=retry_inventory,files=f,work=work,inventory=rows,normal_final_sha256=normal['final_sha256'],controls=controls,
            phase_retry_sha256=phase['retry_sha256'],active_physical=physical(active['native']['stdout']),
            active_work_lines=[l for l in active['native']['stdout'].splitlines() if l.lstrip().startswith(('FMR_SOURCE','FMR_REFUSAL'))],
            point_physical=pfields,point_work=pwork,point_aggregate_work=14125,
            model_seconds=[x['seconds'] for x in r['runs']+normal['runs']+phase['runs']+retry['runs']]+[active['native']['seconds'],point['native']['seconds']])
    for k in profiles['O0']:
        if k!='model_seconds':assert profiles['O0'][k]==profiles['O2'][k],k
    result=dict(status='CURRENT_REFERENCE_RECEIPT_COUPLED_PHYSICAL_NATIVE_GUARDS_AND_TRUE_SIXTH_ROLLBACK_ACCEPTED_HALF_RETRY_QUALIFIED',profiles=profiles,
        scope='DefaultOFFfixedtwo-cellnativefamily. Optional builder executes all original active rawreferencequeries in one fullypaid atomic batch, retaining exactmaximumreferenceuncertainty. GP consumes once only after exactfullhistory/config/node/query/tolerance/indices/paidprefixbinding; unavailable/mismatch pays originalfreshfallback, exhausted budget refuses. All original current source,physicalsupport,contact/head/stock/geometry/derivative/closure/sourceerror/mass/phase/nativeguards retained.',
        proof='Originalsame32stepcontext still5accepts then6thfullrefuses20001. Allnativepackets and27physicalinventories exacttooriginalpastbeginmemo.16stepfixedendpointandnativefinalunchanged. Static/grown/phase/directretry/active/macrofreecontrols pass. Fresh optional actualbuilder versus originalbuilder completecandidate andmaxreferenceerrorbitsexact. Three actualGPpoints retain13physicalfields; sourceonlygluenegatives prove paidfreshfallback, originalpublishedreferenceguard after alteredcommonreference, andtruebindingbudgetpropagation withoutfallback. Standalone32binding/extra/multiactivecontrols repeated withfinalABI.',
        improvement='Sameoriginalsixthfull20001refusal, exactownerrollback; one predeclaredhalf2^-21retry nowaccepts17411work,12reportedsourceevaluations andmatchesdirectsmallerretry completenativebytes O0/O2. Sixnewcompletefull/fineintervalinventories independentlypassDecimal80. Originalearlierphase-refusal/smallerretrycontrolalso retained. Firstshortproposal costs150extraoverprecedingcacheversion; fifthwork18905to18455. No raises/resets/relaxedphysicsgates.',
        limitations='Uniform32fixedendpoint/contact/historyconvergence stillnotachieved. Independentnewfullfluxoracleforthe newly acceptedhalfcontext is not claimed; currentreceipt is exactrawqueryreuse andallphysicalintegralsstayfresh.16stepclosurestilloutsidecontinuumcomparison. Fulloriginalday66rootUNKNOWN,fieldbridge/grid/options/topology/dynamicgeometry/canonical/applicationgatesopen; RouteC/fullmigrationnotcomplete.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('new owner',profiles['O0']['files']['write/step005.bin'])
if __name__=='__main__':run()
