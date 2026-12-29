"""Independent original-HTTP readback; never compile or execute a model.

Decimal matrix/inventory readers consume actual packets, not producer PASS flags.
Completed old Ubuntu groups keep their failed-job/native-zero role explicitly.
"""
import argparse,copy,hashlib,importlib.util,io,itertools,json,struct,subprocess,sys,zipfile,zlib
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
OLD='d4ec67033fae4d890c4c84071e82d4e01208dd44'
NEW='bac40f67f1f72abd9d478e37a68204c80b774694'
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={
16130449468:('Windows','O0',OLD,'2d766c3f211426dc238e43184b1b8e123a1191aa7724d34f733ff7b23094fc77'),
16131701520:('Windows','O2',OLD,'5a7047b9cec11b9c4b37274c6d0af4f0800a6c1f5a506f94e052f53d5e04c8a6'),
16130878613:('Ubuntu','O0',OLD,'00f79eaa6cee4a4cbb5488f11fb60787de386d25e1864d3993fafb3662f0e96a'),
16132180977:('Ubuntu','O2',OLD,'f6355d289f297a5d1c33f77b23f6ffdc47bc86e031125bd592a5d48480a6926a'),
16132808361:('Ubuntu','O0',NEW,'5d9099ba4e3f06527629bfe80381dfe68b2f4ff8719a4937a52ec67248d0fd1d'),
16133791361:('Ubuntu','O2',NEW,'a646cde1ef5a889d2dc5529ed0e6840802ce96563d11123ce113bb1fc206fbad')}
COMPILERS={'Windows':'529504042a6630c71ba022c55258f6ee99af068800eb5bfb69979b247e43a5b4','Ubuntu':'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}

def load(name):
    s=importlib.util.spec_from_file_location('http17_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def compact(rows):
    return dict(frames=len(rows),maximum_local_J_cm2=str(max(D(r['maximum_independent_soil_residual_J_cm2']) for r in rows)),maximum_pond_J_cm2=str(max(abs(D(r['independent_pond_residual_J_cm2'])) for r in rows)),maximum_combined_J_cm2=str(max(abs(D(r['independent_combined_J_cm2'])) for r in rows)))

def components(z):
    c=load('run');state=load('state');base='qualification/'
    cases=json.loads(z.read(base+'component/CASES.json'));rows=z.read(base+'component/run.stdout').decode().splitlines();at=0;direct={};reports=[]
    assert len(cases['scenarios'])==62
    for i,(name,request) in enumerate(cases['scenarios']):
        h=rows[at].split();at+=1;assert h[:2]==['CASE',str(i)]
        status=int(h[2]);produced=h[3]=='T';assert status==cases['negative_status'].get(name,0) and produced==(status==0)
        if produced:
            v=list(map(float,rows[at].split()));t=list(map(float,rows[at+1].split()));packet=rows[at:at+2];at+=2
            obs=c.oracle(request,t,v[0]);assert abs(D.from_float(v[1])-D(obs['pond_storage_change_J_cm2']))<D('1e-10')
            assert abs(v[3])<=1e-9 and abs(v[4])<=1e-9
            if name.startswith('retry-'):assert packet==direct[name[6:]]
            else:direct[name]=packet
            reports.append(obs)
    assert at==len(rows)
    steps=[r.split() for r in z.read(base+'state/run.stdout').decode().splitlines() if r.startswith('STEP')];assert len(steps)==6
    request=copy.deepcopy(c.cases()[0]['finite-heating']);request.update(pond0=0.,pond1=0.,pond_temperature0=0.)
    assert z.read(base+'state/native-0.bin')==state.encoded(0.,0.)
    for step,row in enumerate(steps,1):
        depth,temp,ts,storage,pond,combined,*soil=map(float,row[2:]);assert int(row[1])==step and depth==state.TARGET[step-1]
        assert z.read(base+f'state/native-{step}.bin')==state.encoded(depth,temp)
        assert temp==(0. if depth==0 else ts)
        request.update(pond1=depth,rain=state.RAIN[step-1],evaporation=state.EVAP[step-1],runoff=state.RUNOFF[step-1],radiation=40.,air_contact=2.,air_temperature=20.)
        request['water_face']=[request['pond0']-depth+request['rain']-request['evaporation']-request['runoff'],0.,0.,0.];c.old.close_water(request)
        c.oracle(request,soil,ts);assert abs(pond)<=1e-9 and abs(combined)<=1e-9
        request.update(pond0=depth,pond_temperature0=temp,temperature0=soil,water0=request['water1'][:])
    for i in range(1,33):assert z.read(base+f'state/valid-{i}.bin')==state.encoded(i*.013,7.+i*.379)
    assert b'POND_STATE_TRIAL_CODEC_ROLLBACK_AND_COLD_PASS' in z.read(base+'state/run.stdout')
    meteo=json.loads(z.read(base+'meteo/RESULT.json'));assert len(meteo['observations'])==8
    for r in meteo['observations']:assert r['bare']==r['original_bare'] and r['pond']==r['original_pond'] and r['default_ET_and_E16_query_bit_exact']
    water=json.loads(z.read(base+'water/RESULT.json'))['reports'][0];assert len(water['observations'])==10
    assert all(r['inputs_bit_exact'] and r['independent_100_digit_limits'] for r in water['observations'])
    return dict(actual_source=OLD,component_positive=22,component_refused=18,component_exact_retry=22,independent_matrix_rows=len(reports),evolving_state_steps=6,independent_valid_codec_cases=32,malformed_codec_refusals=8,meteo_contexts=8,water_policy_controls=10)

def native_read(z):
    native=load('native');rollback=load('rollback');base=zipfile.Path(z,'qualification/native/');result={}
    for kind in ('full','cold'):
        observations=native.observe(base/kind/'original');result[kind]=compact(observations)
    assert result['full']['frames']==19636 and result['cold']['frames']==5000
    def endpoint(kind,day):
        raw=(base/kind/f'accepted-column-1-day-{day}.zip').read_bytes()
        with zipfile.ZipFile(io.BytesIO(raw)) as checkpoint:
            assert checkpoint.testzip() is None
            return {n:checkpoint.read(n) for n in native.model.host.CHECKPOINT_FILES}
    assert endpoint('full',2)==endpoint('cold',2)
    full=endpoint('full',1)
    assert full['macro.bin'][:8]==b'S5EP1701'
    pond=full['macro.bin'][-28:];assert pond[:8]==b'S5PE1701' and zlib.crc32(pond[:24])==struct.unpack('<I',pond[24:])[0]
    start=next(native.frames(base/'full/original/energy08-trace.txt'))[0]+1
    primary=(f for f in native.frames(base/'full/original/energy08-trace.txt') if f[0]>=start-1e-8)
    assert all(a==b and a is not None for a,b in itertools.zip_longest(primary,native.frames(base/'cold/original/energy08-trace.txt')))
    with (base/'full/original/energy17-surface.txt').open() as a,(base/'cold/original/energy17-surface.txt').open() as b:
        assert all(x==y for x,y in itertools.zip_longest((r for r in a if float(r.split()[1])>=start-1e-8),b))
    rb=zipfile.Path(z,'qualification/rollback/');r=json.loads((rb/'RESULT.json').read_bytes());count=0
    for name in r['observations']:
        d=rb/name;rollback.observe(d)
        if name.startswith('refuse-'):
            for kind in ('PHYSICAL','INPUT'):assert (d/f'REFUSAL_{kind}_BEFORE.bin').read_bytes()==(d/f'REFUSAL_{kind}_AFTER.bin').read_bytes()
            assert (d/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()!=(d/'REFUSAL_PHYSICAL_BEFORE.bin').read_bytes()
            assert (d/'DIRECT_CONTROL_STATE.bin').read_bytes()==(d/'RETRY_STATE.bin').read_bytes();count+=1
    assert count==5
    result.update(full_result_end_macro_bin_exact=True,all_cold_packets_and_surface_suffix_exact=True,actual_original_B1_mutation_and_byte_restoration_controls=count,whole_SWAP_energy_qualified=False)
    return result

def read(path,output):
    aid=int(path.stem);host,opt,actor,sha=PINS[aid];assert H(path.read_bytes())==sha
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        source=json.loads(z.read('SOURCE.json'));assert source['actual_head']==actor
        for n in z.namelist():
            if n.endswith('RESULT.json'):
                record=json.loads(z.read(n));assert record.get('excluded_pair_actual_selections',0)==0 and not record.get('whole_SWAP_energy_qualified',False)
        result=dict(artifact=aid,HTTP_sha256=sha,HTTP_bytes=path.stat().st_size,host=host,optimization=opt,actual_source=actor)
        if actor==OLD:
            result['completed_components']=components(z)
            result['preservation_to_current']=load('preservation').check(z)
        if host=='Ubuntu' and actor==OLD:
            assert 'qualification/RESULT.json' not in z.namelist()
            assert not any(n.startswith('qualification/native/full/accepted-column-') for n in z.namelist())
            result.update(original_job_conclusion='failure',native_days_completed=0,role='COMPLETED_GROUPS_ONLY_ORIGINAL_NATIVE_PERMISSION_FAILURE_PRESERVED')
        else:
            build=json.loads(z.read('qualification/native/energy/BUILD.json'));assert build['actual_source']==actor and build['optimization']==opt and build['compiler_sha256']==COMPILERS[host]
            assert build['legacy_B1_sources_changed'] is False
            for p,pin in build['sources'].items():
                raw=subprocess.check_output(['git','cat-file','blob',actor+':'+p],cwd=ROOT)
                assert pin in (H(raw),H(raw.replace(b'\n',b'\r\n'))),(p,pin)
            result['native']=native_read(z)
            result.update(original_job_conclusion='success',role='COMPLETE_AFFECTED_NATIVE_POND_SCOPE')
            if actor==NEW:
                reused=json.loads(z.read('qualification/REUSED_GROUPS.json'));assert reused['original_source']==OLD and reused['original_conclusion']=='failure' and reused['old_native_days_completed']==0
                minimum=json.loads(z.read('qualification/minimum/RESULT.json'));assert minimum['accepted_physical_model_days']==minimum['accepted_thermal_frames']==0
                assert b'ENERGY17_UNCONVERGED_MINIMUM_STEP_REFUSED' in z.read('qualification/minimum/attempt/original/donor.stderr')
                result['minimum_exhaustion_refused_before_heat_or_day']=True
        result.update(status='INDEPENDENT_ORIGINAL_HTTP_READBACK_PASS',reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),reader_sha256=H(Path(__file__).read_bytes()),compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.artifact,a.output)
