"""Preserve actual E51 bytes once, including refused controls and compiler actors."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
PATH='integration/nomacro-energy51/RAW/ENERGY51_COMPONENT_LOCAL_RAW_V1.zip'
REF='refs/heads/codex/nomacro-energy51-component-data'
def retain(audit,builds,output):
    scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
    inventory={};payload={};actors={actor}
    def add(name,body):
        sha=H(body);inventory[name]=dict(bytes=len(body),sha256=sha,member='payload/'+sha);payload.setdefault(sha,body)
    for label,root in [('audit',audit),*[(f'build{i+1}',p)for i,p in enumerate(builds)]]:
        for path in sorted(root.rglob('*')):
            if path.is_file():add(label+'/'+path.relative_to(root).as_posix(),path.read_bytes())
        if label!='audit':actors.add(json.loads((root/'build/BUILD.json').read_bytes())['actual_source'])
    for path in git('ls-tree','-r','--name-only','HEAD','tests/nomacro_energy51','integration/nomacro-energy51','src/process/mod_partial_phase_soil51.f90').decode().splitlines():
        add('actual-source/'+path,git('cat-file','blob','HEAD:'+path))
    actors.update(['d801b394708','4a50ee3f850adaaf63262e2caffb024d3f2af86f'])
    resolved=sorted({git('rev-parse',a+'^{commit}').decode().strip()for a in actors})
    for a in resolved:add('actual-actors/'+a+'.commit',git('cat-file','commit',a))
    manifest=dict(schema='E51_ACTUAL_COMPONENT_B1_INHERITANCE_AND_REFUSAL_CUSTODY_V1',actual_storage_checkout=actor,source_scope=scope,accepted_original_products='4a50ee3f850adaaf63262e2caffb024d3f2af86f',original_paths=inventory,actual_source_actors=resolved,failed_execution_roles_retained=True,old_original_periods_reexecuted=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    archive=output/'ENERGY51_COMPONENT_LOCAL_RAW_V1.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for sha,body in sorted(payload.items()):z.writestr('payload/'+sha,body)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+chr(10))
    blob=archive.read_bytes();sha=H(blob)
    def verify(body):
        assert H(body)==sha
        with zipfile.ZipFile(io.BytesIO(body))as z:
            assert json.loads(z.read('MANIFEST.json'))==manifest
            for name in z.namelist():
                b=z.read(name)
                if name.startswith('payload/'):assert H(b)==name.split('/')[1]
            for row in inventory.values():
                b=z.read(row['member']);assert len(b)==row['bytes']and H(b)==row['sha256']
    verify(blob)
    # Read the unchanged originals again before publishing custody.
    for label,root in [('audit',audit),*[(f'build{i+1}',p)for i,p in enumerate(builds)]]:
        for p in root.rglob('*'):
            if p.is_file():assert H(p.read_bytes())==inventory[label+'/'+p.relative_to(root).as_posix()]['sha256']
    assert git('rev-parse','HEAD').decode().strip()==actor
    index=output/'git-index';env={**os.environ,'GIT_INDEX_FILE':str(index)}
    def command(*args,input=None):return subprocess.check_output(['git',*args],cwd=ROOT,env=env,input=input)
    command('read-tree','--empty');oid=command('hash-object','-w','--stdin',input=blob).decode().strip()
    command('update-index','--add','--cacheinfo','100644,'+oid+','+PATH)
    tree=command('write-tree').decode().strip();parents=[]
    for a in resolved:parents+=['-p',a]
    commit=command('commit-tree',tree,*parents,input=b'Retain actual E51 component source, products, inherited B1 and all first refusals\n').decode().strip()
    verify(git('cat-file','blob',commit+':'+PATH));command('update-ref',REF,commit)
    receipt=dict(status='ALL_ACTUAL_GIT_ARCHIVE_CRC_PAYLOAD_SHA_AND_ORIGINAL_PATH_BYTES_READ_BACK',data_commit=commit,ref=REF,path=PATH,sha256=sha,bytes=len(blob),original_paths=len(inventory),distinct_bodies=len(payload),actual_storage_checkout=actor,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'CUSTODY.json').write_text(json.dumps(receipt,indent=2)+chr(10));print(receipt);return receipt
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--build',type=pathlib.Path,action='append',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.audit,a.build,a.output)
