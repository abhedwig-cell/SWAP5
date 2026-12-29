"""Preserve actual original threshold failures before changing any wet route."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def retain(work):
    members={};reports={}
    for opt in ('O0','O2'):
        root=work/('energy22-partition-'+opt+'-v1')/'probe';report=json.loads((root/'RESULT.json').read_bytes())
        assert report['actual_source']=='37fa38252027e573fe9db3b8391056a75a113acf' and report['optimization']==opt
        assert report['original_controls']==42 and report['original_unclosed_partition_controls']==12 and report['original_closed_partition_controls']==30
        assert report['original_model_periods_executed']==report['production_legacy_units_recompiled']==0 and not report['whole_energy22_qualified'] and report['original_query_inverse']['complete_inverse']
        reports[opt]=report
        for p in root.rglob('*'):
            if p.is_file() and 'provider' not in p.relative_to(root).parts:members['local/'+opt+'/'+p.relative_to(root).as_posix()]=p.read_bytes()
    assert reports['O0']['compiler_sha256']==reports['O2']['compiler_sha256'] and reports['O0']['observations']==reports['O2']['observations']
    for p in (ROOT/'tests/nomacro_energy22').iterdir():
        if p.is_file():members['method/'+p.name]=p.read_bytes()
    audit=work/'energy22-wet-canopy-contract-v1'
    for p in audit.iterdir():
        if p.is_file() and not p.name.startswith('download-'):members['audit/'+p.name]=p.read_bytes()
    source=git('rev-parse','HEAD').decode().strip()
    manifest=dict(schema='SWAP5_ENERGY22_ORIGINAL_PARTITION_V1',retention_source=source,actual_probe_source='37fa38252027e573fe9db3b8391056a75a113acf',role='Actual original ProcessMeteoDT manufactured-upstream routing controls; original twelve unclosed cases per optimization remain negative scientific findings, never relabelled PASS or full field/model qualification',original_provider_retained_once=dict(data='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048',path='integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip',sha256='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90',members_pinned_in_each_actual_result=True),files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_energy22_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    body=out.getvalue();assert len(body)<10*1024**2
    spec=importlib.util.spec_from_file_location('energy22_original_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
    prefix='integration/nomacro-energy22/';custody=dict(bytes=len(body),sha256=H(body),members=len(members),original_probe_source=manifest['actual_probe_source'],original_defects_per_optimization=12,whole_energy22_qualified=False)
    stage=w.put_files(source,{prefix+'RAW/ENERGY22_ORIGINAL_PARTITION_V1.zip':body,prefix+'ORIGINAL_PARTITION_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy22-original-staging','Preserve actual original interception threshold water partition failures without relabelling')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',source,'-p','05712ea86de43802bd9845cb2b263f2cee167bc9','-m','Preserve actual original threshold negative controls and inherited admitted E21 custody').decode().strip();actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY22_ORIGINAL_PARTITION_V1.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in manifest['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
    git('update-ref','refs/heads/codex/nomacro-energy22-data01',commit,'0'*40);result=dict(data_commit=commit,**custody);(audit/'ORIGINAL_PARTITION_RAW_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
