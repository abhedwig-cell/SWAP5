"""One original unrevalidated retry discriminator, no production model period."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import time
from render import render

ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()


def run(provider,cache,output,equations=False,reuse_wrapper_build=None):
    def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
    assert not git('status','--porcelain')
    source=git('rev-parse','HEAD').decode().strip()
    assert output.is_dir() and not list(output.iterdir())
    custody=json.loads((cache/'CACHE_CUSTODY.json').read_bytes())
    for name,pin in custody['files'].items():
        b=(cache/name).read_bytes()
        assert len(b)==pin['bytes'] and H(b)==pin['sha256'],name
    prepared=json.loads((provider/'PREPARED.json').read_bytes())
    compiler=Path(shutil.which('gfortran'))
    assert H(compiler.read_bytes())==prepared['toolchain']['gfortran']['sha256']
    original=json.loads((cache/'BUILD-original-head.json').read_bytes())
    reference=json.loads((cache/'reference54/BUILD.json').read_bytes())
    assert original['compiler_sha256']==reference['compiler_sha256']==H(compiler.read_bytes())
    assert original['original_PREPARED_sha256']==reference['original_PREPARED_sha256']==H((provider/'PREPARED.json').read_bytes())
    pins={}
    for name,pin in prepared['provider_files'].items():
        if name.endswith(('.o','.mod','.a')):
            assert H((provider/name).read_bytes())==pin,name
            pins[name]=pin
    assert pins==original['inherited_provider_files']==reference['inherited_provider_files']
    assert [r['exit_code']for r in original['executions'][:3]]==[0,0,0]
    assert H((cache/'headcalc.o').read_bytes())==reference['observed_head_reuse']['object_sha256']
    literal=(provider/'build/swap-selected/headcalc.f90').read_bytes().replace(b'\r\n',b'\n')
    observed=(cache/'headcalc.f90').read_bytes().replace(b'\r\n',b'\n')
    hook=b"      call science54_record('dirty-trial.bin')\n"
    assert observed.count(hook)==1 and observed.replace(hook,b'',1)==literal
    wrapper,edits=render((cache/'reference54/newton_wrapper.f90').read_text(encoding='utf8'))
    caller=output/'original_retry55.f90'
    caller.write_text(wrapper,encoding='utf8',newline='\n')
    case=output/'case';case.mkdir()
    inputs={}
    for p in (ROOT/'reference/swap-4.3.1/projects/1.hupselbrook').rglob('*'):
        if p.is_file():
            assert not p.is_symlink()
            relative=p.relative_to(ROOT/'reference/swap-4.3.1/projects/1.hupselbrook').as_posix()
            b=p.read_bytes();inputs[relative]=H(b)
            target=case/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
    assert inputs==reference['original_input_inventory'],'Original input identity changed'
    swp=case/'swap.swp';before=swp.read_bytes();after=before
    substitutions=[(b'SWCSV = 1',b'SWCSV = 0'),(b'TSTART = 2002-01-01',b'TSTART = 2004-01-01'),(b'SWIRFIX = 1',b'SWIRFIX = 0')]
    for old,new in substitutions:
        assert after.count(old)==1;after=after.replace(old,new,1)
    inverse=after
    for old,new in reversed(substitutions):
        assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
    assert inverse==before;swp.write_bytes(after)
    objects=sorted((provider/'build/swap-obj').glob('*.o'));assert len(objects)==63
    objects=[p for p in objects if p.name!='headcalc.o'];assert len(objects)==62
    build=dict(actual_source=source,compiler_sha256=H(compiler.read_bytes()),
        original_PREPARED_sha256=H((provider/'PREPARED.json').read_bytes()),
        inherited_provider_files=pins,inherited_original_O2_objects=62,
        accepted_original_observed_head_object_sha256=H((cache/'headcalc.o').read_bytes()),
        accepted_original_observed_head_build_source=original['actual_source'],
        original_head_numerical_body_inverse_exact=True,
        wrapper_sha256=H(caller.read_bytes()),qualification_caller_inverse_exact=True,
        qualification_caller_edits=edits,original_input_inventory=inputs,
        source55_input_edits_inverse_exact=True,
        source54_input_context_exact=True,
        cache_custody_sha256=H((cache/'CACHE_CUSTODY.json').read_bytes()),
        cache_original_locators=custody['files'],
        prospective_sha256=H((ROOT/'tests/nomacro_science55/PROSPECTIVE_ORIGINAL_RETRY_V1.json').read_bytes()),
        executions=[],accepted_model_intervals=0,accepted_model_days=0,
        excluded_pair_actual_selections=0)
    build['equation_observation_selected']=equations
    def execute(argv,label,cwd):
        start=time.monotonic()
        p=subprocess.run(list(map(str,argv)),cwd=cwd,capture_output=True,timeout=30)
        (output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr)
        build['executions'].append(dict(argv=list(map(str,argv)),label=label,exit_code=p.returncode,seconds=time.monotonic()-start))
        (output/'BUILD.json').write_bytes((json.dumps(build,indent=2)+'\n').encode())
        assert p.returncode==0,(label,p.stderr.decode(errors='replace')[-1000:])
    flags=['-O0','-cpp','-Dlinux','-finit-local-zero','-ffree-line-length-none',
           '-fallow-argument-mismatch','-ffp-contract=off','-march=x86-64','-mtune=generic']
    head_object=cache/'headcalc.o'
    caller_object=output/'original_retry55.o'
    if equations:
        assert reuse_wrapper_build is not None
        old=json.loads((reuse_wrapper_build/'BUILD.json').read_bytes())
        for key in ('compiler_sha256','inherited_provider_files','original_PREPARED_sha256','wrapper_sha256',
                    'original_input_inventory','cache_custody_sha256'):
            assert old[key]==build[key],key
        assert [x['exit_code']for x in old['executions']]==[0,0,0]
        caller_object=reuse_wrapper_build/'original_retry55.o'
        build['inherited_original55_caller']=dict(actual_source=old['actual_source'],
            original_BUILD_sha256=H((reuse_wrapper_build/'BUILD.json').read_bytes()),
            object_sha256=H(caller_object.read_bytes()))
        from equation_observer import render as observe
        head=output/'headcalc.f90'
        head.write_text(observe(observed.decode('cp1252')),encoding='cp1252',newline='\n')
        build['equation_observer']=dict(actual_observed_head_sha256=H(head.read_bytes()),
            original_cached_head_sha256=H((cache/'headcalc.f90').read_bytes()),
            complete_numerical_inverse_exact=True,
            pure_original_observer_source_sha256=H((ROOT/'tests/nomacro_science07/head_observer.py').read_bytes()),
            own_material_observer_source_sha256=H((ROOT/'tests/nomacro_science55/equation_observer.py').read_bytes()),
            selection_sha256=H((ROOT/'tests/nomacro_science55/EQUATION_OBSERVATION_SELECTION_V1.json').read_bytes()))
        execute([compiler,*flags,'-I',provider/'build/swap-obj','-I',provider/'build/ttutil-obj',
                 '-J',output,'-c',head],'compile-equation-observed-head',output)
        head_object=output/'headcalc.o'
    else:
        execute([compiler,*flags,'-I',provider/'build/swap-obj','-I',provider/'build/ttutil-obj',
                 '-J',output,'-c',caller],'compile-observer-caller',output)
    exe=output/'original-retry55.exe'
    execute([compiler,'-Wl,--wrap=headcalc_','-o',exe,*objects,head_object,
             caller_object,provider/'build/ttutil-obj/libttutil.a'],'link',output)
    execute([exe,'./swap.swp'],'component',case)
    actual_names=('accepted-origin','dirty-trial','original-refusal','caller-restored',
        'dirty-root-entering-retry','original-unrevalidated-retry','clean-direct-origin','clean-direct-result')
    images={name:(case/(name+'.bin')).read_bytes()for name in actual_names}
    for name,b in images.items():
        assert len(b)==3928 and struct.unpack_from('<q',b)[0]==34,name
    assert images['accepted-origin']==(cache/'reference54/accepted-origin.bin').read_bytes()
    assert images['dirty-root-entering-retry']==images['caller-restored']==images['original-refusal']
    refusal=(case/'actual-refusal.txt').read_text().split()
    retry=(case/'original-unrevalidated-retry.txt').read_text().split()
    direct=(case/'actual-retry.txt').read_text().split()
    assert refusal[0]=='T' and int(refusal[1])==2 and int(refusal[3])==1
    for marker in (retry,direct):
        assert marker[0]=='F' and float(marker[2])==.01/3 and int(marker[3])==30
    result=dict(status='ORIGINAL_UNREVALIDATED_RETRY_DISCRIMINATOR_EXECUTED_INDEPENDENT_READER_PENDING',
        actual_method_source=source,actual_binary_source=source,
        executable_sha256=H(exe.read_bytes()),
        original_actual_refusal=True,original_unrevalidated_retry_succeeded=True,
        old54_observed_origin_exact=True,
        fresh_clean_direct_origin_exact=images['clean-direct-origin']==images['accepted-origin'],
        fresh_clean_direct_matches_original54=images['clean-direct-result']==(cache/'reference54/clean-direct-result.bin').read_bytes(),
        unrevalidated_retry_matches_fresh_clean_direct=images['original-unrevalidated-retry']==images['clean-direct-result'],
        unrevalidated_retry_matches_original54_revalidated=images['original-unrevalidated-retry']==(cache/'reference54/revalidated-retry.bin').read_bytes(),
        actual_markers=dict(refusal=refusal,unrevalidated_retry=retry,clean_direct=direct),
        snapshots={n:dict(bytes=len(b),sha256=H(b))for n,b in images.items()},
        compiler_executions=2,component_processes=1,actual_original_HeadCalc_calls=3,
        accepted_model_intervals=0,accepted_model_days=0,
        manufactured_context_not_historical_or_field_validation=True,
        original_B1_heat_defect_established=False,production_repair_selected=False,
        whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        excluded_pair_actual_selections=0)
    if equations:
        for name,b in images.items():
            assert b==(reuse_wrapper_build/'case'/(name+'.bin')).read_bytes(),('Equation observer changed measured native state',name)
        result['equation_observer_full_native_image_inert']=True
        result['local_equation_observation_sha256']=H((case/'science07-richards.txt').read_bytes())
        result['material_observation_sha256']=H((case/'science55-material.txt').read_bytes())
        result['equation_observation_selected']=True
    (output/'RESULT.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in result.items()if k!='snapshots'}))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider',type=Path,required=True)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--equations',action='store_true')
    p.add_argument('--reuse-wrapper-build',type=Path)
    a=p.parse_args();run(a.provider,a.cache,a.output,a.equations,a.reuse_wrapper_build)
