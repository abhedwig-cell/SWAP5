"""Preserve local scientific outputs/failures once; bind exact reused dependencies."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def retain(work):
    audit=work/'energy21-original-canopy-contract-v1';members={};external={};repro={}
    original_data='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048';original_path='integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip'
    b=git('cat-file','blob',original_data+':'+original_path);assert H(b)=='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
    original=zipfile.ZipFile(io.BytesIO(b));assert original.testzip() is None
    provider_prefix='local/O2/process/provider/'
    for dirname,prefix in [(f'energy21-O2-v{i}',f'local/O2/v{i}') for i in range(1,7)]+[('energy21-original-canopy-contract-v1','audit')]:
        root=work/dirname
        for p in root.rglob('*'):
            if not p.is_file() or p.name.startswith('download-'):continue
            assert '__pycache__' not in p.parts
            relative=p.relative_to(root);name=prefix+'/'+relative.as_posix();body=p.read_bytes()
            parts=relative.parts
            if 'provider' in parts:
                # This exact local provider was recovered from accepted Git bytes.
                position=parts.index('provider');member=provider_prefix+'/'.join(parts[position+1:])
                assert original.read(member)==body,(p,member)
                external[name]=dict(data=original_data,path=original_path,member=member,bytes=len(body),sha256=H(body));continue
            if 'parent' in parts and p.suffix.lower() in ('.o','.mod','.exe','.dll','.so','.a'):
                # Reproducible compiler products; no parent model was executed.
                repro[name]=dict(bytes=len(body),sha256=H(body),recipe='Retained PARENT_COMMAND.json plus parent/BUILD.json and exact registered source commit; original provider pinned individually',role='Parent compiler product only, not a discarded model result');continue
            members[name]=body
    primary=json.loads(members['local/O2/v5/native-v1/RESULT.json'])
    observed=json.loads(members['local/O2/v5/native-v1/FINISH_READER_V2.json'])
    rollback=json.loads(members['local/O2/v6/rollback-v1/RESULT.json'])
    assert primary['observations']['full']['frames']==834 and primary['observations']['full']['actual_positive_root_frames']==313
    assert observed['reader_only_no_model_reexecution'] and observed['exact_surface_leaf_root_cold_suffix'] and observed['wrong_model_only_refusal']
    assert rollback['positive_contexts']==5 and rollback['managed_refusals']==10 and rollback['late_leaf_refusals']==2
    for p in (ROOT/'tests/nomacro_energy21').iterdir():
        if p.is_file():members['method/'+p.name]=p.read_bytes()
    for p in (ROOT/'app/soil_energy21').iterdir():
        if p.is_file():members['model/'+p.name]=p.read_bytes()
    members['EXTERNAL_REUSED_BYTES.json']=(json.dumps(external,indent=2)+'\n').encode()
    members['REPRODUCIBLE_PARENT_PRODUCTS.json']=(json.dumps(repro,indent=2)+'\n').encode()
    source=git('rev-parse','HEAD').decode().strip()
    roles=dict(v1='Successful original parent build; source LF/CRLF comparison assertion before new compiler/model work. Exact accepted compiled source/object pins remain mandatory after correction.',v2='Observed original readswap missing irrigation date, zero model steps. Separate actual five-positive/ten-refusal managed B1 driver passes on source0d9.',v3='Observed actual domain refusal2101 on first original thermal step; not an accepted trajectory or proof of a particular guard, because that mapper did not record individual guard inputs.',v4='Public reader refuses manufactured SWGERM0 structural selection before parent compilation/model execution. Refusal retained, never bypassed.',v5='Original SWGERM2 retained, labelled TSUMEMEOPT0 manufactured endpoint, SWIRFIX0 May control. Actual two-day trajectory834 steps/313 positive-root; native cold313 steps; complete external/local balances and full native bytes pass.',v6='Current reader/caller with unchanged actual v5 production objects. Actual five-positive/ten-refusal/two-late-leaf B1 thermal/input rollback and exact retries. No whole private water/crop rollback claim.')
    members['SCIENTIFIC_ROLES.json']=(json.dumps(roles,indent=2)+'\n').encode()
    mf=dict(schema='SWAP5_ENERGY21_LOCAL_SCIENTIFIC_CUSTODY01',retention_source=source,actual_primary_source=primary['actual_source'],actual_current_reader=observed['actual_source'],original_roles=roles,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    body=out.getvalue();assert len(body)<90*1024**2
    custody=dict(schema='SWAP5_ENERGY21_LOCAL_CUSTODY01',bytes=len(body),sha256=H(body),members=len(members),exact_external_original_provider_members=len(external),parent_reproducible_products=len(repro),retention_source=source,whole_SWAP_energy_qualified=False,canonical_admitted=False)
    spec=importlib.util.spec_from_file_location('energy21_git_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
    prefix='integration/nomacro-energy21/'
    stage=writer.put_files(source,{prefix+'RAW/ENERGY21_LOCAL_CHECKPOINT01.zip':body,prefix+'LOCAL_CUSTODY01.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy21-local-staging','Preserve actual local original crop complete energy and original refusal roles')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',source,'-p','f67305a2799d0a3f0f665da1647ae7bef9ada48c','-p',original_data,'-m','Retain exact E21 local science and original failed/setup roles; no global or canonical promotion').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY21_LOCAL_CHECKPOINT01.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
    git('update-ref','refs/heads/codex/nomacro-energy21-data01',commit,'0'*40)
    result=dict(data_commit=commit,**custody);(audit/'LOCAL_CHECKPOINT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
