"""Recover accepted70 compiler products; builders must still match each current source hash."""
import argparse,hashlib,io,json,shutil,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];DATA='dad6571334c38465be4f98424924263061081d1d';ARCHIVE='integration/nomacro-science70/RAW/SCIENCE70_LOCAL_DISTRIBUTED_WATER_ENERGY_V1.zip';SHA='cdba62d7a1a77932212ecaaa6366ffb12786a56763f693a2c2da0eb7a7128751'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(output):
    assert output.is_dir() and not list(output.iterdir())
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    raw=git('show',DATA+':'+ARCHIVE);assert H(raw)==SHA;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));assert mf['local_O0_O2_independently_qualified']
    fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve();compiler_sha=H(fc.read_bytes());files={};variants={}
    def member(name):
        row=mf['files'][name];body=z.read(row['member']);assert len(body)==row['bytes'] and H(body)==row['sha256'];return body,row
    def copy(name,target):
        body,row=member(name);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);assert target.read_bytes()==body
        files[target.relative_to(output).as_posix()]=dict(bytes=len(body),sha256=H(body),logical_member=name,body_member=row['member'])
    for opt in ['O0','O2']:
        prefix='science70-distributed-ports-'+opt+'-v1/compiled/zero/';body,_=member(prefix+'BUILD.json');build=json.loads(body)
        assert build['compiler_sha256']==compiler_sha and build['compiled_closure_files']==35 and all(e['returncode']==0 for e in build['events'])
        copy(prefix+'BUILD.json',output/opt/'ORIGINAL_BUILD.json');objects={}
        for index,(path,source_sha) in enumerate(build['canonical_compiled_model_source_sha256'].items()):
            if path.startswith('tests/'):continue
            name=str(index)+'.o';target=output/opt/name;copy(prefix+name,target)
            if path in build['reused_objects']:assert H(target.read_bytes())==build['reused_objects'][path]['object_sha256']
            else:
                events=[e for e in build['events'] if e['kind']=='compile' and e['command'][e['command'].index('-c')+1].replace('\\','/').endswith('/'+path)];assert len(events)==1 and Path(events[0]['command'][-1].replace('\\','/')).name==name
            assert H(git('show',build['actual_source']+':'+path))==source_sha
            objects[path]=dict(file=opt+'/'+name,source_sha256=source_sha,object_sha256=H(target.read_bytes()),original_source=build['actual_source'])
        assert len(objects)==34
        modules=[]
        for name in mf['files']:
            if name.startswith(prefix) and name.lower().endswith(('.mod','.smod')):
                target=output/opt/Path(name).name;copy(name,target);modules.append(target.relative_to(output).as_posix())
        variants[opt]=dict(original_source=build['actual_source'],flags=build['flags'],objects=objects,module_files=modules)
    result=dict(schema='SCIENCE71_ACCEPTED70_COMPILER_CACHE_V1',actual_materializer_source=actual,retained_data=DATA,retained_archive=ARCHIVE,retained_archive_sha256=SHA,retained_archive_blob=git('rev-parse',DATA+':'+ARCHIVE).decode().strip(),compiler=str(fc),compiler_sha256=compiler_sha,files=files,variants=variants,source_and_all_materialized_bytes_read_back=True,current_source_match_still_required_for_every_object=True,changed_units_recompiled_in_dependency_order=True,compiler_executions=0,model_executions=0,new_physical_qualification=False)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');(output/'MATERIALIZATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(status='EXACT_ACCEPTED70_COMPILER_CACHE_MATERIALIZED',objects_per_variant=34,files=len(files),compiler_executions=0,model_executions=0)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
