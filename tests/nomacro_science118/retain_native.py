"""Keep exact original native118 artifacts and independent actual-byte proofs."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.inspect import same
from tests.nomacro_science118.fresh_native import inspect
R=Path(__file__).resolve().parents[2]

def retain(http,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    ref='refs/heads/codex/nomacro-science118-native-state-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
    independent=json.loads((http/'INDEPENDENT_NATIVE118.json').read_bytes())
    assert independent['status']=='INDEPENDENT_ORIGINAL_NATIVE118_FOUR_PROFILES_PRIVATE_STATE_EXACT_COLD_AND_SENSIBLE_ENERGY_PASS'
    assert independent['positive_trials']==60 and independent['refused_trials']==44 and independent['thermal_prefixes']==32
    assert independent['accepted_commits']==56 and independent['refused_commits']==28 and independent['directed_cold_refusals']==60 and independent['directed_cold_accepted']==12
    files={};bodies={}
    def add(n,b):
        assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
    for p in sorted(http.rglob('*')):
        if p.is_file():add('original-http/'+p.relative_to(http).as_posix(),p.read_bytes())
    for prefix in ['src/process/mod_finite_tissue_state118.f90','tests/nomacro_science118','integration/nomacro-science118']:
        for n in git('ls-tree','-r','--name-only',actor,prefix).decode().splitlines():
            if '/RAW/' not in n:add('actual-source/'+n,git('cat-file','blob',actor+':'+n))
    pins=json.loads((R/'integration/nomacro-science118/CURRENT_CUSTODY_V1.json').read_bytes())
    mf=dict(schema='SCIENCE118_NATIVE_ORIGINAL_HTTP_PRIVATE_STATE_EXACT_COLD_AND_SENSIBLE_ENERGY_RAW_V1',actual_retention_source=actor,
            files=files,independent_native_read=independent,original_pre_fix_custody=pins['original_pre_fix118'],previous_actual117_recovery=pins['previous_actual117_recovery'],
            original_physics_compiles=0,original_model_periods_reexecuted=0,application_native_publication_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,root_task_active=True)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(mf,indent=2,allow_nan=False)+'\n')
        for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
    body=buf.getvalue();assert len(body)<32*1024*1024
    name='SCIENCE118_NATIVE_ORIGINAL_HTTP_PRIVATE_STATE_EXACT_COLD_AND_SENSIBLE_ENERGY_RAW_V1.zip';path='integration/nomacro-science118/RAW/'+name
    def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
    oid=g('hash-object','-w','--stdin',body=body).decode().strip();tree=g('mktree',body=('100644 blob '+oid+'\t'+name+'\n').encode()).decode().strip()
    for n in ['RAW','nomacro-science118','integration']:tree=g('mktree',body=('040000 tree '+tree+'\t'+n+'\n').encode()).decode().strip()
    args=['commit-tree',tree,'-p',actor]
    for p in sorted({p['data'] for p in pins.values()}):args+=['-p',p]
    data=g(*args,body=b'Retain exact original native118 Windows Ubuntu private state refusal cold integrity and sensible energy artifacts; original failure and admitted117 roles preserved\n').decode().strip();g('update-ref',ref,data,'0'*40)
    pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(body),sha256=H(body),logical_files=len(files),unique_bodies=len(bodies),actual_retention_source=actor,canonical_admitted=False,whole_SWAP_energy_qualified=False)
    a=RetainedArchive(pin)
    for n,r in files.items():b=a.read(n);assert len(b)==r['bytes'] and H(b)==r['sha256']
    for row in independent['original_custody']['original_HTTPs']:
        b=a.read('original-http/'+str(row['artifact'])+'.zip');assert H(b)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
        host='Windows' if 'windows' in row['name'] else 'Ubuntu'
        assert same(inspect(z.read,independent['original_custody']['actual_source'],host),independent['hosts'][host])
    pin['all_actual_Git_original_HTTP_and_reused_input_member_bytes_read_back']=True
    output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.http_directory,a.output)
