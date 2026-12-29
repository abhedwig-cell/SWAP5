"""Checkpoint corrected routing and wet leaf only; coupled prototype is untested."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def retain(work):
    prior=[('43048b4af78cc7972be1d42c50ad9bc1678ecdfe','integration/nomacro-energy22/RAW/ENERGY22_ORIGINAL_PARTITION_V1.zip','a3d7b289af0f4a13f7f2d4ff24f65733654b10869da0acfb92a0e57166e08588'),('270ba9a29f8a2e01aee7e7b5a6f7811b6f806b97','integration/nomacro-energy20/RAW/ENERGY20_LOCAL_CHECKPOINT01.zip','deb37fb876d90779d5d9bb6690503ede83bb4c108a59be937c5cac36aa8ab56b')]
    objects={}
    for data,path,pin in prior:
        body=git('cat-file','blob',data+':'+path);assert H(body)==pin
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            assert z.testzip() is None
            for name in z.namelist():
                if name.endswith(('.o','.mod')):objects.setdefault(H(z.read(name)),dict(data=data,path=path,member=name))
    members={};external={};context=[]
    for opt in ('O0','O2'):
        for label,dirname,subdir in [('partition','energy22-partition-fixed-'+opt+'-v1','probe'),('leaf','energy22-leaf-'+opt+'-v1','component')]:
            root=work/dirname/subdir;q=json.loads((root/'RESULT.json').read_bytes())
            if label=='partition':assert q['actual_source']=='9db2a20ccfc5857c9e4b75a177c5683801b0c6d0' and q['corrected_controls']==60 and q['old_closed_control_outputs_unchanged']==40 and not q['original_reference_42_cases_reexecuted']
            else:assert q['actual_source']=='c932df0e402fcf478e1b47ccc6faa8b4ea2648b2' and q['positive_controls']==8 and q['refusal_controls']==16 and q['full_input_result_retry_controls']==24 and q['old_compiled_coupled_cases']==20 and q['old_caller_objects_recompiled']==0
            assert not q['whole_energy22_qualified'] and not q['whole_SWAP_energy_qualified'] and not q['canonical_admitted'];context.append(dict(kind=label,optimization=opt,actual_source=q['actual_source']))
            for p in root.rglob('*'):
                if not p.is_file():continue
                name='local/'+opt+'/'+label+'/'+p.relative_to(root).as_posix();b=p.read_bytes()
                if p.suffix in ('.o','.mod') and H(b) in objects:external[name]=dict(bytes=len(b),sha256=H(b),retained=objects[H(b)])
                else:members[name]=b
    audit=work/'energy22-wet-canopy-contract-v1'
    for p in audit.iterdir():
        if p.is_file() and not p.name.startswith('download-'):members['audit/'+p.name]=p.read_bytes()
    for p in (ROOT/'tests/nomacro_energy22').iterdir():
        if p.is_file():members['method/'+p.name]=p.read_bytes()
    for p in (ROOT/'app/soil_energy22').iterdir():
        if p.is_file():members['model/'+p.name]=p.read_bytes()
    members['EXTERNAL_REUSED_COMPILER_BYTES.json']=(json.dumps(external,indent=2)+'\n').encode()
    manifest=dict(schema='SWAP5_ENERGY22_COMPONENT_CHECKPOINT01',retention_source=git('rev-parse','HEAD').decode().strip(),contexts=context,role='Actual two-guard routing correction and isolated wet-leaf controls with original compiled callers. Newly generated coupled20 prototype has only syntax/inverse checks; no coupled/native energy qualification is inferred.',unexecuted_coupled_prototype_sha256='d0f2b30ac709a355b2d7a9b131f2f0fe1ea2ee9168fd90e685f44774e399e191',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_energy22_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    body=out.getvalue();assert len(body)<15*1024**2
    spec=importlib.util.spec_from_file_location('energy22_component_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
    parent='43048b4af78cc7972be1d42c50ad9bc1678ecdfe';source=manifest['retention_source'];prefix='integration/nomacro-energy22/';custody=dict(bytes=len(body),sha256=H(body),members=len(members),external_compiler_files=len(external),actual_contexts=context,whole_energy22_qualified=False)
    stage=w.put_files(parent,{prefix+'RAW/ENERGY22_COMPONENT_CHECKPOINT01.zip':body,prefix+'COMPONENT_CUSTODY01.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy22-component-staging','Preserve actual corrected partition and isolated wet leaf controls with original byte identities')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve scoped E22 routing/leaf checkpoint without claiming unexecuted coupled or native qualification').decode().strip();actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY22_COMPONENT_CHECKPOINT01.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in manifest['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
    git('update-ref','refs/heads/codex/nomacro-energy22-data01',commit,parent);result=dict(data_commit=commit,**custody);(audit/'COMPONENT_CHECKPOINT01_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
