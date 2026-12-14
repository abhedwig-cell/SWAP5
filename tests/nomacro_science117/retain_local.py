"""Retain actual new finite-tissue observations and controlled reused artifacts."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
R=Path(__file__).resolve().parents[2]

def retain(work,raw,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    ref='refs/heads/codex/nomacro-science117-local-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
    main=json.loads((raw/'INDEPENDENT117_CURRENT.json').read_bytes());relax=json.loads((raw/'INDEPENDENT_RELAXATION117.json').read_bytes())
    assert main['accepted_scenarios']==20 and main['refused_scenarios']==52 and main['thermal_prefixes']==32
    assert relax['thermal_prefixes']==224
    files={};bodies={};physical={}
    def add(n,b,p=None):
        assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
        if p:physical[n]=p
    folders=[('raw',raw)]
    for opt in ['O0','O2']:
        folders.extend([('main-products/'+opt,work/f'science117-finite-tissue-{opt}-v1'),
                        ('relaxation-products/'+opt,work/f'science117-relaxation-{opt}-v1')])
    for prefix,folder in folders:
        for p in sorted(folder.rglob('*')):
            if p.is_file():add(prefix+'/'+p.relative_to(folder).as_posix(),p.read_bytes(),p)
    cache=work/'science117-retained-canopy-types-v1';prepared=json.loads((cache/'PREPARED117.json').read_bytes());old=Archive(prepared['retained'])
    for n,r in prepared['materialized'].items():assert old.read(r['logical'])==(cache/n).read_bytes()
    add('reused-input/PREPARED117.json',(cache/'PREPARED117.json').read_bytes(),cache/'PREPARED117.json')
    for prefix in ['src/process/mod_finite_canopy_tissue117.f90','tests/nomacro_science117','integration/nomacro-science117']:
        for n in git('ls-tree','-r','--name-only',actor,prefix).decode().splitlines():
            if '/RAW/' not in n:add('actual-source/'+n,git('cat-file','blob',actor+':'+n))
    mf=dict(schema='SCIENCE117_LOCAL_FINITE_TISSUE_THERMAL_STORAGE_MATERIAL_PORTS_AND_RELAXATION_RAW_V1',
            actual_retention_source=actor,files=files,unchanged_actual_input_members=prepared,
            actual_independent_main=main,actual_independent_relaxation=relax,
            original_unchanged_physics_compiles=0,actual_new_component_compiles=2,actual_neutral_caller_compiles=4,
            actual_links=4,actual_physical_caller_processes=4,original_model_periods_reexecuted=0,
            caloric_fixture_role='Explicit manufactured verification properties; no original field or calibration identity claimed',
            application_native_publication_qualified=False,whole_crop_or_frost_or_historical_equivalence_qualified=False,
            canonical_admitted=False,excluded_pair_actual_selections=0,root_task_active=True)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(mf,indent=2,allow_nan=False)+'\n')
        for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
    body=buf.getvalue();assert len(body)<32*1024*1024
    name='SCIENCE117_LOCAL_FINITE_TISSUE_STORAGE_MATERIAL_PORTS_AND_RELAXATION_RAW_V1.zip';path='integration/nomacro-science117/RAW/'+name
    def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
    oid=g('hash-object','-w','--stdin',body=body).decode().strip();tree=g('mktree',body=('100644 blob '+oid+'\t'+name+'\n').encode()).decode().strip()
    for n in ['RAW','nomacro-science117','integration']:tree=g('mktree',body=('040000 tree '+tree+'\t'+n+'\n').encode()).decode().strip()
    data=g('commit-tree',tree,'-p',actor,'-p',prepared['retained']['data'],'-p','5a52b7d959d3b7352b4b83be931174e776bed709',body=b'Retain actual local117 finite-tissue physical and transient first-law verification; original caloric and prior evidence roles preserved\n').decode().strip();g('update-ref',ref,data,'0'*40)
    pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(body),sha256=H(body),logical_files=len(files),unique_bodies=len(bodies),actual_retention_source=actor,canonical_admitted=False,whole_crop_or_frost_or_historical_equivalence_qualified=False)
    a=RetainedArchive(pin)
    for n,r in files.items():
        b=a.read(n);assert len(b)==r['bytes'] and H(b)==r['sha256'];assert n not in physical or physical[n].read_bytes()==b
    for n,r in prepared['materialized'].items():assert H(old.read(r['logical']))==r['sha256']
    pin['all_actual_Git_and_original_and_reused_input_member_bytes_read_back']=True
    output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.work,a.raw,a.output)
