"""Preserve actual local interface builds, packets and independent read once."""
import argparse,hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REF='refs/heads/codex/nomacro-science56-binding-local-v2-data'
DEST='integration/nomacro-science56/RAW/SOIL_PHASE_WATER_AND_PORT_BINDING_LOCAL_RAW_V2.zip'
H=lambda b:hashlib.sha256(b).hexdigest()


def retain(work,output):
    def git(*args,body=None,env=None):return subprocess.check_output(['git',*args],cwd=ROOT,input=body,env=env)
    assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip()
    assert output.is_dir()and not list(output.iterdir())
    files={};bodies={}
    def add(name,b):
        h=H(b);files[name]=dict(bytes=len(b),sha256=h,member='bodies/'+h);bodies[h]=b
    folders=['science56-soil-phase-binding-O0-v2','science56-soil-phase-binding-O2-v2','science56-independent-binding-read-v2']
    for folder in folders:
        for p in sorted((work/folder).rglob('*')):
            if p.is_file():
                assert not p.is_symlink();add(p.relative_to(work).as_posix(),p.read_bytes())
    for base in ('tests/nomacro_science56','integration/nomacro-science56'):
        for p in sorted((ROOT/base).glob('*')):
            if p.is_file():add('methods/'+p.relative_to(ROOT).as_posix(),p.read_bytes())
    for name in ('src/process/mod_phase_energy13.f90','src/process/mod_soil_phase_inventory_binding56.f90',
                 'tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/driver.py'):
        add('actual-source-images/'+name,(ROOT/name).read_bytes())
    report=json.loads((work/'science56-independent-binding-read-v2/INDEPENDENT_V1.json').read_bytes())
    assert report['status']=='INDEPENDENT_LOCAL_CALORIC_HYDRAULIC_WATER_AND_PORT_BINDING_READ_PASS'
    assert all(v['two_valid_bound_caloric_observations']and v['twelve_actual_coupling_refusals']for v in report['variants'])
    manifest=dict(role='LOCAL_COMPLETE_WATER_PORT_CALORIC_INTERFACE_NOT_SOIL_PHASE_MODEL_OR_CANONICAL_ADMISSION',
      prior_endpoint_only_data='5211bbc51878b44b52825bdc6029b9dba6bbcd5c',actual_storage_source=actual,actual_compiled_source='299e11d991e646b6264ba42e8ba87d0b1cfe8abf',
      actual_independent_reader=report['actual_reader_source'],
      original_roles={folders[0]:'Actual GNU16.2 O0 interface/control calls and all input byte snapshots',
                      folders[1]:'Same declared local contexts under actual GNU16.2 O2, no model periods',
                      folders[2]:'Fresh independent 100-digit caloric and hydraulic endpoint readback'},
      component_processes=28,binding_calls=84,compiler_link_commands=2,model_executions=0,
      actual_soil_phase_state_producer_qualified=False,soil_freezing_curve_qualified=False,
      whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
      canonical_admitted=False,excluded_pair_actual_selections=0,files=files)
    raw=io.BytesIO()
    with zipfile.ZipFile(raw,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for h,b in sorted(bodies.items()):z.writestr('bodies/'+h,b)
    data=raw.getvalue();(output/'RAW.zip').write_bytes(data)
    env={**os.environ,'GIT_INDEX_FILE':str(output/'retained.index')};git('read-tree','--empty',env=env)
    oid=git('hash-object','-w','--stdin',body=data).decode().strip();git('update-index','--add','--cacheinfo','100644,'+oid+','+DEST,env=env)
    tree=git('write-tree',env=env).decode().strip()
    assert subprocess.run(['git','show-ref','--verify','--quiet',REF],cwd=ROOT).returncode==1
    commit=git('commit-tree',tree,'-p',actual,'-p','5211bbc51878b44b52825bdc6029b9dba6bbcd5c',
      body=b'Retain actual local full water/port caloric binding evidence without a soil phase model claim\n').decode().strip()
    git('update-ref',REF,commit,'0'*40);retained=git('show',commit+':'+DEST);assert retained==data
    with zipfile.ZipFile(io.BytesIO(retained))as z:
        assert z.testzip()is None
        for name,row in files.items():
            b=z.read(row['member']);assert len(b)==row['bytes']and H(b)==row['sha256'],name
    receipt=dict(data=commit,ref=REF,path=DEST,bytes=len(data),sha256=H(data),actual_storage_source=actual,
      logical_files=len(files),unique_bodies=len(bodies),all_actual_Git_bytes_and_members_read_back=True,
      canonical_admitted=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'CUSTODY.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();retain(a.work,a.output)
