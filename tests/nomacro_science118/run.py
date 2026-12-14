"""Compile only new state/caller; execute the directed current state/cold proof."""
import argparse,json,os,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science118.cold_fixtures import fixtures
R=Path(__file__).resolve().parents[2]

def run(work,raw,opt,build_name=None):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    cache=work/'science118-retained-tissue117-inputs-v1';out=work/(build_name or f'science118-state-{opt}-v1')
    assert out.is_dir() and not list(out.iterdir());base=raw/opt;base.mkdir()
    prepared=json.loads((cache/'PREPARED118.json').read_bytes());fc=Path(prepared['compiler']['path'])
    assert H(fc.read_bytes())==prepared['compiler']['sha256']
    dependencies={str(cache/n):r['sha256'] for n,r in prepared['materialized'].items()}
    assert len(dependencies)==8 and all(H(Path(p).read_bytes())==sha for p,sha in dependencies.items())
    source=['src/process/mod_finite_tissue_state118.f90','tests/nomacro_science118/driver.f90']
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic']
    exe=out/('tissue-state118.exe' if os.name=='nt' else 'tissue-state118')
    objects=[cache/opt/n for n in ['mod_finite_canopy_tissue117.o','mod_dry_canopy_energy19.o']]
    commands=[[str(fc),*flags,'-I',str(cache/opt),'-J',str(out),'-c',*[str(R/n) for n in source]],
              [str(fc),*flags,str(out/'mod_finite_tissue_state118.o'),str(out/'driver.o'),*[str(p) for p in objects],'-o',str(exe)]]
    q=dict(status='BEFORE_ACTUAL_NEW_STATE118_BUILD_AND_DIRECTED_CALLERS',actual_source=actor,opt=opt,compiler=prepared['compiler'],
           source_sha256={n:H((R/n).read_bytes()) for n in source},fixture_sha256=H((R/'tests/nomacro_science118/STATE_FIXTURE.json').read_bytes().replace(b'\r\n',b'\n')),
           actual_registered_build_name=out.name,retained_input_binding=prepared,unchanged_inputs_sha256=dependencies,events=[],cold_fixtures=[],original_physics_compiles=0,
           original_model_periods_reexecuted=0,application_native_publication_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    def save():(raw/('EXECUTION_'+opt+'118.json')).write_text(json.dumps(q,indent=2)+'\n')
    def child(label,argv,cwd,timeout):
        event=dict(label=label,argv=argv,cwd=str(cwd),status='BEFORE_CHILD');q['events'].append(event);save()
        if label=='link':event['actual_link_input_sha256']={str(p):H(p.read_bytes()) for p in [out/'mod_finite_tissue_state118.o',out/'driver.o',*objects]};save()
        with (base/(label+'.stdout')).open('wb') as stdout,(base/(label+'.stderr')).open('wb') as stderr:
            p=subprocess.Popen(argv,cwd=cwd,stdout=stdout,stderr=stderr);event['pid']=p.pid;save()
            try:code=p.wait(timeout=timeout)
            except subprocess.TimeoutExpired:p.kill();p.wait();event['status']='OWNED_CHILD_TIMED_OUT_AND_REAPED';save();raise
        event.update(status='CHILD_RETURNED',returncode=code);save();assert code==0,(label,code)
    save()
    for label,argv in zip(['compile','link'],commands):child(label,argv,out,120)
    q['actual_executable_sha256']=H(exe.read_bytes());save()
    for mode in ['warm','cold','omitted']:
        folder=base/mode;folder.mkdir();argv=[str(exe),mode]
        if mode!='warm':argv.append(str(base/'warm/STATE_ACCEPTED.bin'))
        child(mode,argv,folder,20)
    origin=base/'warm/STATE_ACCEPTED.bin';body=origin.read_bytes();q['actual_warm_checkpoint_sha256']=H(body);save()
    for name,b,expected in fixtures(body):
        folder=base/name;folder.mkdir();input_file=folder/'INPUT.bin';input_file.write_bytes(b)
        row=dict(name=name,bytes=len(b),sha256=H(b),expected_restore_status=expected,origin_sha256=H(body),actual_input=str(input_file))
        q['cold_fixtures'].append(row);save();child('restore-'+name,[str(exe),'restore',str(input_file),str(expected)],folder,20)
        assert input_file.read_bytes()==b
    assert origin.read_bytes()==body and all(H(Path(p).read_bytes())==sha for p,sha in dependencies.items())
    q.update(status='ACTUAL_NEW_STATE118_PRIVATE_TRIAL_COMMIT_COLD_AND_CORRUPTION_CALLERS_RETURNED',new_state_units_compiled=1,neutral_units_compiled=1,
             actual_links=1,actual_physical_caller_processes=len(q['events'])-2,actual_directed_cold_inputs=len(q['cold_fixtures']))
    assert q['actual_physical_caller_processes']==21 and q['actual_directed_cold_inputs']==18;save();print(json.dumps({k:q[k] for k in ['status','opt','actual_physical_caller_processes','actual_directed_cold_inputs']}));return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--build-name');a=p.parse_args();run(a.work,a.raw,a.opt,a.build_name)
