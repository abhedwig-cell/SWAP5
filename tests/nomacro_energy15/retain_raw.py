"""Retain original observations and their execution censor without a checkout."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SCIENCE='00344e96b2475cbbfb8e343774b4378e27d52542'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work,evidence):
    members={}
    for opt in ('O0','O2'):
        root=work/('energy15-'+opt+'-v1');assert (root/'qualified-v3/RESULT.json').is_file()
        for path in root.rglob('*'):
            if path.is_file():
                assert '__pycache__' not in path.parts
                members['local/'+opt+'/'+path.relative_to(root).as_posix()]=path.read_bytes()
    root=work/'energy15-surface-contract-v1'
    for path in root.iterdir():
        if path.is_file() and not path.name.startswith('download-'):members['audit/'+path.name]=path.read_bytes()
    for path in (ROOT/'tests/nomacro_energy15').iterdir():
        if path.suffix=='.py':members['method/'+path.name]=path.read_bytes()
    metadata=json.loads(members['audit/SCI_HTTP_METADATA_FINAL.json'])['artifacts'];assert len(metadata)==4
    for item in metadata:
        b=members['audit/'+str(item['id'])+'.zip'];assert H(b)==item['digest'].removeprefix('sha256:')
    manifest=dict(schema='SWAP5_ENERGY15_ORIGINAL_RAW_V1',original_source=SCIENCE,scientific_run=47951307239,
      scientific_workflow_conclusion='cancelled',successful_jobs=3,
      cancelled_Windows_O2_job=147089803631,complete_independently_qualified_HTTP_from_cancelled_job=16118292956,
      historical_model_periods=0,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())})
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    raw=out.getvalue();assert len(raw)<95*1024**2
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        for n,b in members.items():assert z.read(n)==b
    custody=dict(schema='SWAP5_ENERGY15_RAW_CUSTODY_V1',sha256=H(raw),bytes=len(raw),members=len(members),
      original_source=SCIENCE,scientific_run=47951307239,scientific_workflow_conclusion='cancelled',
      cancelled_job_complete_observation_role_retained=True,old_periods_repeated=0,
      whole_SWAP_energy_qualified=False,whole_scientific_equivalence='NOT_QUALIFIED')
    spec=importlib.util.spec_from_file_location('energy15_raw_writer',ROOT/'tests/nomacro_energy13/retain_raw.py')
    writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
    prefix='integration/nomacro-energy15/'
    stage=writer.put_files(SCIENCE,{prefix+'RAW/ENERGY15_RAW_V1.zip':raw,prefix+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},
      'refs/heads/codex/nomacro-energy15-raw-staging','Stage original bare soil energy observations and execution censors')
    tree=git('rev-parse',stage+'^{tree}').decode().strip()
    commit=git('commit-tree',tree,'-p',SCIENCE,'-p','9394576290c9062697425ef0f04a022cb8292e35',
      '-m','Retain original coupled bare soil energy HTTPs local controls and original cancelled lifecycle').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY15_RAW_V1.zip');assert actual==raw
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        for n,pin in manifest['files'].items():assert H(z.read(n))==pin['sha256']
    git('update-ref','refs/heads/codex/nomacro-energy15-data01',commit,'0'*40)
    evidence.mkdir(parents=True,exist_ok=True);(evidence/'ENERGY15_RAW_V1.zip').write_bytes(raw)
    result=dict(data_commit=commit,**custody);(evidence/'ENERGY15_RAW_CUSTODY.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True)
    a=p.parse_args();retain(a.work.resolve(),a.evidence.resolve())
