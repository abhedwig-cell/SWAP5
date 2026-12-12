"""Retain original local pond observations, including failed experiments, once."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
    members={}
    for dirname,prefix in [('energy17-O0-v1','local/O0'),('energy17-O2-v1','local/O2'),('energy17-pond-contract-v1','audit')]:
        for path in (work/dirname).rglob('*'):
            if path.is_file():
                assert '__pycache__' not in path.parts
                members[prefix+'/'+path.relative_to(work/dirname).as_posix()]=path.read_bytes()
    for opt in ('O0','O2'):
        for sub in ('step-v4','state-v4','meteo-v1'):
            q=json.loads(members['local/'+opt+'/'+sub+'/RESULT.json']);assert q['excluded_pair_actual_selections']==0
    for path in (ROOT/'tests/nomacro_energy17').iterdir():
        if path.is_file():members['method/'+path.name]=path.read_bytes()
    manifest=dict(schema='SWAP5_ENERGY17_LOCAL_CHECKPOINT01',role='Original local observations only; incomplete E17 actual native/portable/admission scope; all failures and CRC timeouts preserved',actual_source=git('rev-parse','HEAD').decode().strip(),baseline='4881f3a5eb56626963c5e108d02fd968b4c7e4df',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},scientific_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    body=out.getvalue();assert len(body)<50*1024**2
    custody=dict(schema='SWAP5_ENERGY17_LOCAL_CHECKPOINT_CUSTODY01',sha256=H(body),bytes=len(body),members=len(members),original_observations_only=True,full_work_unit_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
    parent=manifest['actual_source'];prefix='integration/nomacro-energy17/'
    stage=w.put_files(parent,{prefix+'RAW/ENERGY17_LOCAL_CHECKPOINT01.zip':body,prefix+'LOCAL_CHECKPOINT_CUSTODY01.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy17-local-staging','Stage original local pond energy observations and failure roles')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p','b15c2e3ee589b7137a8676d6edcdbbfd29bb0d5d','-m','Retain local pond energy state weather observations and original failed CRC source objects').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY17_LOCAL_CHECKPOINT01.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in manifest['files'].items():assert H(z.read(n))==pin['sha256']
    git('update-ref','refs/heads/codex/nomacro-energy17-data01',commit,'0'*40)
    result=dict(data_commit=commit,**custody);(work/'evidence/ENERGY17_LOCAL_CHECKPOINT01.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
