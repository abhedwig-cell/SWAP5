"""Current bounded joint71 native producer; original HTTP read is still required."""
import argparse,contextlib,io,json,os,platform,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fortran_build import closure
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science71.source_inverse import inverse
from tests.nomacro_science71.build_trajectory import main as trajectory
from tests.nomacro_science71.read_trajectory import main as read_trajectory
from tests.nomacro_science71.read_joint import main as read_joint
from tests.nomacro_science71.joint_fixture import decode
BASE='392723bf2973d6a72c8fe9c3d1bf4e4621d4551e'
NEW_MODULES=['src/process/mod_open_water_ports71.f90','src/process/mod_surface_water_observation71.f90','src/process/mod_surface_port_energy71.f90']

def preflight(output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    assert not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,actual)
    def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
    selected=json.loads((Path(__file__).parent/'SELECT_NATIVE71.json').read_bytes())
    assert selected['hosts']==['ubuntu-latest','windows-latest'] and selected['optimizations']==['O0','O2']
    assert selected['actual_distinct_compile_units_per_actor']==39 and selected['actual_OS_processes_per_actor']==6
    old=tree(BASE);now=tree(actual);changed=json.loads((Path(__file__).parent/'SOURCE_DERIVATION_V1.json').read_bytes())['files']
    assert len(changed)==3
    current=blobs(actual,changed)
    for path in changed:assert inverse(path,current[path])==git('show',BASE+':'+path)
    for path,value in old.items():
        if path not in changed:assert now.get(path)==value,('Changed admitted source',path)
        else:assert now[path].rsplit(' ',1)[0]==value.rsplit(' ',1)[0]
    added=sorted(set(now)-set(old))
    for path in added:assert path.startswith(('tests/nomacro_science71/','integration/nomacro-science71/')) or path in NEW_MODULES+['.github/workflows/nomacro-science71.yml'],path
    snapshots=set(added);custody={}
    for kind,name,target in [('joint','LOCAL_JOINT_CUSTODY.json','joint_driver71.f90'),('trajectory','LOCAL_TRAJECTORY_CUSTODY.json','trajectory_driver71.f90')]:
        pin=json.loads((ROOT/'integration/nomacro-science71'/name).read_bytes());archive=RetainedArchive(pin);result=archive.manifest['result']
        key='local_joint_surface_water_energy_transaction_qualified' if kind=='joint' else 'local_joint_multistep_process_cold_qualified'
        assert result[key] and not result['native_four_qualified'] and not result['whole_SWAP_energy_qualified']
        units,_=closure('tests/nomacro_science71/'+target);paths=[p.relative_to(ROOT).as_posix() for p in units]
        assert len(paths)==38 and set(result['models'])==set(paths)
        for path,body in blobs(actual,paths).items():assert H(body)==result['models'][path],('Changed locally qualified model',kind,path)
        # Actual accepted scientific/compiler/log bytes, including external CAS
        # rows, are read back; an old PASS label alone is insufficient.
        for path in archive.manifest['files']:archive.read(path)
        for path in ['tests/nomacro_science71/read_joint.py','tests/nomacro_science71/read_trajectory.py','tests/nomacro_science71/git_bytes.py']:
            if 'actual-source/'+path in archive.manifest['files']:
                assert archive.read('actual-source/'+path)==git('show',actual+':'+path)
        snapshots.update(paths);custody[kind]=pin
    output.mkdir(exist_ok=False);pins={}
    for path,body in blobs(actual,sorted(snapshots)).items():
        p=output/'SOURCE_SNAPSHOT'/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);pins[path]=H(body)
    result=dict(actual_source=actual,baseline=BASE,exact_three_opt_in_source_inverses=True,unchanged_admitted_entries=len(old)-3,old_closed_owners_executed=False,old_owner_HEAD_projected=False,qualified_local_models_exact=True,all_required_actual_local_Git_and_external_member_bytes_read=True,local_custody=custody,source_snapshot_sha256=pins,native_four_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'SOURCE71.json').write_text(json.dumps(result,indent=2)+'\n');return result

def joint_driver(output,opt,source_build):
    actual=git('rev-parse','HEAD').decode().strip();output.mkdir(exist_ok=False)
    original=json.loads((source_build/'BUILD.json').read_bytes());assert original['actual_source']==actual
    units,_=closure('tests/nomacro_science71/joint_driver71.f90');paths=[p.relative_to(ROOT).as_posix() for p in units]
    assert len(paths)==38;models={p:H(body) for p,body in blobs(actual,paths).items()}
    common=[f for f in original['flags'] if not f.startswith(('-J','-I'))];assert '-'+opt in common
    fc=Path(original['compiler']);assert H(fc.read_bytes())==original['compiler_sha256']
    flags=common+['-J'+str(output),'-I'+str(output)]
    for p in source_build.iterdir():
        if p.suffix.lower() in ['.mod','.smod']:shutil.copyfile(p,output/p.name)
    report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=original['compiler_sha256'],flags=flags,model_source_sha256=models,compiled_closure_files=38,reused_objects={},events=[],status='BUILDING',whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(argv,kind,stdin=None):
        start=time.monotonic();save()
        try:r=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60,input=stdin,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
        except subprocess.TimeoutExpired as e:
            (output/(kind+'.stdout')).write_bytes(e.stdout or b'');(output/(kind+'.stderr')).write_bytes(e.stderr or b'');report['events'].append(dict(kind=kind,command=list(map(str,argv)),status='CENSORED_TIMEOUT',timeout=60));report['status']='CENSORED_TIMEOUT';save();raise
        (output/(kind+'.stdout')).write_bytes(r.stdout);(output/(kind+'.stderr')).write_bytes(r.stderr)
        report['events'].append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-start))
        if r.returncode:report['status']='FAILED_'+kind
        save();r.check_returncode()
    objects=[];old_paths=list(original['model_source_sha256'])
    for i,(p,path) in enumerate(zip(units,paths)):
        if path.startswith('tests/'):
            obj=output/(str(i)+'.o');run([fc,*flags,'-c',p,'-o',obj],'compile'+str(i))
        else:
            assert original['model_source_sha256'][path]==models[path]
            obj=source_build/(str(old_paths.index(path))+'.o');assert obj.is_file()
            report['reused_objects'][path]=dict(object_sha256=H(obj.read_bytes()),source_sha256=models[path],current_native_producer=actual)
        objects.append(obj);save()
    assert len(report['reused_objects'])==37
    exe=output/'joint_surface71.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes())
    data,custody=decode(output)
    for n in [2,4]:run([exe,n],'model_N'+str(n),data)
    report.update(status='ACTUAL_JOINT_SURFACE71_EXECUTED_INDEPENDENT_READ_PENDING',actual_compiles=1,actual_links=1,actual_model_processes=2);save()

def main(output,opt,preflight_only=False):
    started=time.monotonic();source=preflight(output)
    if preflight_only:
        print(json.dumps(dict(status='CURRENT71_SOURCE_AND_ACTUAL_LOCAL_RAW_PREFLIGHT_ONLY',actual_source=source['actual_source'],compiler_executions=0,model_executions=0)));return
    trajectory(output/'trajectory',opt,False)
    joint_driver(output/'joint',opt,output/'trajectory')
    with contextlib.redirect_stdout(io.StringIO()):
        read_trajectory(output/'trajectory',output/'PRODUCER_TRAJECTORY_READ71.json')
        read_joint(output/'joint',output/'PRODUCER_JOINT_READ71.json')
    tr=json.loads((output/'PRODUCER_TRAJECTORY_READ71.json').read_bytes());jr=json.loads((output/'PRODUCER_JOINT_READ71.json').read_bytes())
    assert tr['local_joint_multistep_process_cold_qualified'] and jr['local_joint_water_thermal_transaction_qualified']
    assert tr['actual_accepted_steps']==28 and tr['actual_full_native_hot_process_cold_pairs']==12 and jr['positive_cases']==12
    assert tr['actual_headcalc_calls']==38 and jr['actual_native_headcalc_calls']==48
    assert not tr['native_four_qualified'] and not jr['native_four_qualified']
    result=dict(status='CURRENT_NATIVE_JOINT_SURFACE_ENERGY_AND_PROCESS_COLD_OBSERVED_ORIGINAL_HTTP_READ_PENDING',actual_source=source['actual_source'],optimization=opt,host=dict(platform=sys.platform,machine=platform.machine(),byteorder=sys.byteorder),actual_compiles=39,actual_links=2,actual_OS_processes=6,actual_accepted_steps=40,actual_headcalc_calls=86,actual_water_refusals=tr['actual_water_refusals'],actual_late_thermal_refusals=tr['actual_late_thermal_refusals']+jr['actual_late_thermal_refusals'],actual_forged_joint_frame_refusals=jr['actual_forged_joint_frame_refusals'],actual_process_cold_native_pairs=tr['actual_full_native_hot_process_cold_pairs'],measured_total_seconds=time.monotonic()-started,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,universal_private_rollback_qualified=False,excluded_pair_actual_selections=0)
    (output/'RESULT_NATIVE71.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
