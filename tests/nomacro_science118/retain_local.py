"""Keep exact corrected118 state/cold/energy bytes and original failure custody."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
R=Path(__file__).resolve().parents[2]

def retain(work,raw,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    ref='refs/heads/codex/nomacro-science118-local-state-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
    independent=json.loads((raw/'INDEPENDENT118.json').read_bytes());compatibility=json.loads((raw/'COMPATIBILITY118_V1.json').read_bytes())
    assert independent['positive_trials']==30 and independent['refused_trials']==22 and independent['thermal_prefixes']==16
    assert independent['accepted_commits']==28 and independent['refused_commits']==14 and independent['directed_cold_refusals']==30
    assert compatibility['only_new_CRC_function_and_immutable_table_changed'] and compatibility['original_O0_files_exact']==256
    pins=json.loads((R/'integration/nomacro-science118/CURRENT_CUSTODY_V1.json').read_bytes())
    original=RetainedArchive(pins['original_pre_fix118']);assert not original.manifest['new118_state_qualified'] and not original.manifest['canonical_admitted']
    files={};bodies={};physical={}
    def add(n,b,p=None):
        assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
        if p:physical[n]=p
    folders=[('raw',raw)]
    for opt in ['O0','O2']:folders.append(('products/'+opt,work/f'science118-state-{opt}-v2'))
    for prefix,folder in folders:
        for p in sorted(folder.rglob('*')):
            if p.is_file():add(prefix+'/'+p.relative_to(folder).as_posix(),p.read_bytes(),p)
    cache=work/'science118-retained-tissue117-inputs-v1';prepared=json.loads((cache/'PREPARED118.json').read_bytes());archives={}
    for n,row in prepared['materialized'].items():
        pin=row['pin'];key=(pin['data'],pin.get('path',pin.get('manifest_path')))
        if key not in archives:archives[key]=Archive(pin) if 'manifest_path' in pin else RetainedArchive(pin)
        b=archives[key].read(row['logical']);assert b==(cache/n).read_bytes() and H(b)==row['sha256']
    add('reused-input/PREPARED118.json',(cache/'PREPARED118.json').read_bytes(),cache/'PREPARED118.json')
    for prefix in ['src/process/mod_finite_tissue_state118.f90','tests/nomacro_science118','integration/nomacro-science118']:
        for n in git('ls-tree','-r','--name-only',actor,prefix).decode().splitlines():
            if '/RAW/' not in n:add('actual-source/'+n,git('cat-file','blob',actor+':'+n))
    mf=dict(schema='SCIENCE118_LOCAL_FIXED_PRIVATE_STATE_ATOMIC_REFUSAL_COLD_AND_SENSIBLE_ENERGY_RAW_V1',actual_retention_source=actor,
            files=files,actual_independent_read=independent,exact_original_compatibility=compatibility,unchanged_actual_input_members=prepared,
            original_pre_fix_custody=pins['original_pre_fix118'],previous_actual117_recovery=pins['previous_actual117_recovery'],
            actual_new_state_unit_compiles=2,actual_neutral_caller_unit_compiles=2,actual_links=2,actual_physical_caller_processes=42,
            original_physics_compiles=0,original_model_periods_reexecuted=0,selected_flags_and_fixed_energy_gates_unchanged=True,
            application_native_publication_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,root_task_active=True)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(mf,indent=2,allow_nan=False)+'\n')
        for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
    body=buf.getvalue();assert len(body)<32*1024*1024
    name='SCIENCE118_LOCAL_FIXED_PRIVATE_STATE_ATOMIC_REFUSAL_COLD_AND_SENSIBLE_ENERGY_RAW_V1.zip';path='integration/nomacro-science118/RAW/'+name
    def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
    oid=g('hash-object','-w','--stdin',body=body).decode().strip();tree=g('mktree',body=('100644 blob '+oid+'\t'+name+'\n').encode()).decode().strip()
    for n in ['RAW','nomacro-science118','integration']:tree=g('mktree',body=('040000 tree '+tree+'\t'+n+'\n').encode()).decode().strip()
    args=['commit-tree',tree]
    parents={actor,*[p['data'] for p in pins.values()],*[r['pin']['data'] for r in prepared['materialized'].values()]}
    for p in sorted(parents):args+=['-p',p]
    data=g(*args,body=b'Retain actual corrected118 private trial state cold bytes and sensible energy with exact original O2 failure and immutable117/19 inputs\n').decode().strip();g('update-ref',ref,data,'0'*40)
    pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(body),sha256=H(body),logical_files=len(files),unique_bodies=len(bodies),actual_retention_source=actor,canonical_admitted=False,whole_SWAP_energy_qualified=False)
    a=RetainedArchive(pin)
    for n,row in files.items():
        b=a.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256'];assert n not in physical or physical[n].read_bytes()==b
    pin['all_actual_Git_and_original_and_reused_input_member_bytes_read_back']=True
    output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.work,a.raw,a.output)
