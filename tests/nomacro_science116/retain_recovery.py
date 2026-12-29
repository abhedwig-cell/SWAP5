"""Byte-faithful central custody of actual local coupled refusal/recovery."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive

R=Path(__file__).resolve().parents[2]

def retain(work,raw,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    ref='refs/heads/codex/nomacro-science116-real-coupled-local-data-v1'
    assert not git('for-each-ref','--format=%(refname)',ref)
    observed=json.loads((raw/'INDEPENDENT_RECOVERY116.json').read_bytes())
    assert observed['status']=='INDEPENDENT_REAL_WARM_CDE_ABORT_RECOVERY_ENERGY_NATIVE_AND_ORIGINAL112_BYTE_PRESERVATION_PASS'
    assert set(observed['contexts'])=={'O0','O2'}
    files={};bodies={};physical={}
    def add(n,b,p=None):
        assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
        if p:physical[n]=p
    for prefix,base in [('actual-raw',raw),*[(opt+'-observer-build',work/f'science116-rejected-thermal-observer-{opt}-v1') for opt in ['O0','O2']]]:
        for p in sorted(base.rglob('*')):
            if p.is_file():add(prefix+'/'+p.relative_to(base).as_posix(),p.read_bytes(),p)
    for prefix in ['app/coupled_recovery116','tests/nomacro_science116','integration/nomacro-science116']:
        for name in git('ls-tree','-r','--name-only',actor,prefix).decode().splitlines():
            if '/RAW/' not in name:add('actual-source/'+name,git('cat-file','blob',actor+':'+name))
    mf=dict(schema='SCIENCE116_REAL_COUPLED_LOCAL_REFUSAL_RECOVERY_RAW_V1',actual_retention_source=actor,
            files=files,independent_read=observed,
            role='Original warm manufactured N34 CDE1 day1 origins reused literally. Two clean suffixes, two managed thermal refusals followed by same-kernel abort and clean native worker replacement/direct retry, two omitted-native-restore controls. All original/default physics, B1 and prior sealed roles unchanged. Local engineering/scientific verification only, not canonical or independent dual-host qualification.',
            actual_clean_real_workers=2,actual_recovery_real_workers=4,actual_omission_real_workers=4,
            actual_new_kernel_children=6,actual_observer_bridge_compiles=2,actual_observer_links=2,
            old_original_periods_reexecuted=0,new_accepted_suffix_days=4,excluded_pair_actual_selections=0,
            same_legacy_worker_private_heap_restored=False,whole_SWAP_energy_qualified=False,
            historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,root_task_active=True,
            build_preflight_notes='Three build-only attempts stopped before any compiler: original case-sensitive object-map lookup, then absent crop replacement map key; final binding uses the explicit original_crop_object_sha256. Source/parent materializations were rechecked exactly; no model selected by those attempts.')
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(mf,indent=2,allow_nan=False)+'\n')
        for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
    body=buf.getvalue();assert len(body)<32*1024*1024
    name='SCIENCE116_REAL_COUPLED_LOCAL_REFUSAL_RECOVERY_RAW_V1.zip';dest='integration/nomacro-science116/RAW/'+name
    def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
    oid=g('hash-object','-w','--stdin',body=body).decode().strip()
    tree=g('mktree',body=('100644 blob '+oid+'\t'+name+'\n').encode()).decode().strip()
    for folder in ['RAW','nomacro-science116','integration']:tree=g('mktree',body=('040000 tree '+tree+'\t'+folder+'\n').encode()).decode().strip()
    data=g('commit-tree',tree,'-p',actor,'-p','83bb37de5b605770b682e8ac57b4f1490d3af796',
           '-p','1688d5eed12b2794a6b8f0663a9df221a588fc45',body=b'Retain actual local coupled warm CDE thermal refusal native recovery and discriminating omission controls\n').decode().strip()
    g('update-ref',ref,data,'0'*40)
    pin=dict(data=data,ref=ref,path=dest,blob=oid,bytes=len(body),sha256=H(body),logical_files=len(files),unique_bodies=len(bodies),actual_retention_source=actor)
    archive=RetainedArchive(pin)
    for n,r in files.items():
        b=archive.read(n);assert len(b)==r['bytes'] and H(b)==r['sha256']
        assert n not in physical or physical[n].read_bytes()==b
    pin.update(all_actual_Git_and_original_member_bytes_read_back=True,canonical_admitted=False,whole_SWAP_energy_qualified=False,root_task_active=True)
    output.write_text(json.dumps(pin,indent=2)+'\n');print(json.dumps(pin))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.work,a.raw,a.output)
