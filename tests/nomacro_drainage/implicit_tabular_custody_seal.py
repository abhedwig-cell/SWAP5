"""Retain actual stage19 runs, native attacks and compiler bytes once with hashes."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
SHA=lambda raw:hashlib.sha256(raw).hexdigest()


def seal(work,output):
    git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    evidence=work/'evidence';files={};profiles=[]
    def add_tree(root,prefix):
        assert root.is_dir() and not root.is_symlink(),root
        for path in sorted(root.rglob('*')):
            assert not path.is_symlink(),path
            if path.is_file():
                name=prefix+'/'+path.relative_to(root).as_posix();assert name not in files
                files[name]=path
    # These exact owned campaign roots include failed/refused early attempts.
    for path in sorted(evidence.iterdir()):
        if path.is_dir() and (path.name.startswith('implicit-tabular19-') or path.name=='historical-tabular-implicit19-inputs-v1'):
            add_tree(path,'observations/'+path.name)
            if (path/'RESULT.json').is_file():
                q=json.loads((path/'RESULT.json').read_text())
                profiles.append(dict(path=path.name,status=q['status'],actual_profile_source=q.get('actual_source'),
                                     actual_binary_producer=q.get('actual_binary_producer_source'),days=q.get('days')))
        elif path.is_file() and path.name.startswith('HISTORICAL_TABULAR_IMPLICIT_STATE19_') and path.suffix=='.json' and not path.name.endswith('_RAW_V1.json'):
            files['observations/'+path.name]=path
    for path in sorted(work.iterdir()):
        if path.is_dir() and (path.name.startswith('closure19-implicit-table-') or path.name.startswith('closure19-water-source-preservation-')):
            add_tree(path,'compiled/'+path.name)
    full=[q for q in profiles if q['days']==1096 and q['status']=='ACTUAL_ORIGINAL_IMPLICIT_TABULAR_PHYSICAL_NATIVE_COLD_PASS_NOT_CANONICALLY_ADMITTED']
    assert len(full)==4
    for opt in ('O0','O2'):
        q=json.loads((evidence/f'implicit-tabular19-native-controls-{opt}-v1/RESULT.json').read_text())
        assert q['genuine_own_positive_ready'] and len(q['refusals'])==19 and q['completed_model_days']==0
    members={}
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,path in sorted(files.items()):
            raw=path.read_bytes();members[name]=dict(bytes=len(raw),sha256=SHA(raw));z.writestr(name,raw)
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None and set(z.namelist())==set(members)
        for name,item in members.items():
            raw=z.read(name);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
    raw=output.read_bytes()
    record=dict(status='ORIGINAL_IMPLICIT_TABULAR_WINDOWS_FULL_NATIVE_COMPILER_FAILURE_BYTES_SEALED_NOT_ADMITTED',
                archive=output.name,bytes=len(raw),sha256=SHA(raw),parts=[dict(file=output.name,bytes=len(raw),sha256=SHA(raw))],
                members=members,actual_packaging_observer=head,actual_profile_roles=profiles,
                primary_full_contexts=4,primary_days=4384,exact_full_cold_windows=16,
                native_own_positives=2,compiled_native_refusals=38,original_bytes_normalized=False,
                original_producer_identities_rebound=False,canonical_admission=False,compiler_executions=0,model_executions=0)
    with output.with_suffix('.json').open('x',encoding='utf8') as f:json.dump(record,f,indent=2);f.write('\n')
    assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    print(record['status'],record['bytes'],record['sha256'],len(members),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();seal(a.work,a.output)
