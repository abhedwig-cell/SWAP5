"""Only new finite-tissue unit and caller compile; affected physical trials."""
import argparse,json,os,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
R=Path(__file__).resolve().parents[2]

def run(work,raw,opt):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    cache=work/'science117-retained-canopy-types-v1';out=work/f'science117-finite-tissue-{opt}-v1'
    assert not list(out.iterdir());prepared=json.loads((cache/'PREPARED117.json').read_bytes())
    fc=Path(prepared['compiler']['path']);assert H(fc.read_bytes())==prepared['compiler']['sha256']
    inputs={}
    for n,r in prepared['materialized'].items():
        p=cache/n;assert H(p.read_bytes())==r['sha256'];inputs[str(p)]=r['sha256']
    source=['src/process/mod_finite_canopy_tissue117.f90','tests/nomacro_science117/driver.f90']
    fixture=H((R/'tests/nomacro_science117/PHYSICAL_FIXTURE.json').read_bytes().replace(b'\r\n',b'\n'))
    assert fixture.encode() in (R/source[1]).read_bytes()
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic']
    exe=out/('finite-tissue117.exe' if os.name=='nt' else 'finite-tissue117')
    commands=[ [str(fc),*flags,'-I',str(cache/opt),'-J',str(out),'-c',*[str(R/n) for n in source]],
       [str(fc),*flags,str(out/'mod_finite_canopy_tissue117.o'),str(out/'driver.o'),str(cache/opt/'mod_dry_canopy_energy19.o'),'-o',str(exe)],
       [str(exe)] ]
    q=dict(status='BEFORE_ACTUAL_FINITE_TISSUE117_COMPILE_AND_PHYSICAL_CALLER',actual_source=actor,opt=opt,
           compiler=prepared['compiler'],retained_input_binding=prepared,source_sha256={n:H((R/n).read_bytes()) for n in source},
           fixture_sha256=fixture,unchanged_inputs_sha256=inputs,events=[],legacy_or_unchanged_physics_units_compiled=0,
           whole_crop_or_frost_or_historical_equivalence_qualified=False,excluded_pair_actual_selections=0)
    def save():(raw/('EXECUTION_'+opt+'117.json')).write_text(json.dumps(q,indent=2)+'\n')
    save()
    model_raw=raw/opt;model_raw.mkdir(exist_ok=False)
    for i,argv in enumerate(commands):
        directory=out if i<2 else model_raw
        event=dict(argv=argv,cwd=str(directory),status='BEFORE_PROCESS');q['events'].append(event);save()
        with (raw/(opt+f'-{i}.stdout')).open('wb') as stdout,(raw/(opt+f'-{i}.stderr')).open('wb') as stderr:
            p=subprocess.Popen(argv,cwd=directory,stdout=stdout,stderr=stderr);event['pid']=p.pid;save();code=p.wait(timeout=120 if i<2 else 20)
        event.update(status='PROCESS_RETURNED',returncode=code);save();assert code==0,(opt,i,code)
        if i==1:q['actual_executable_sha256']=H(exe.read_bytes());save()
    q.update(status='ACTUAL_NEW_FINITE_TISSUE117_COMPONENT_AND_AFFECTED_PHYSICAL_CALLER_RETURNED',
             new_units_compiled=2,actual_links=1,actual_physical_caller_processes=1,original_model_periods_reexecuted=0)
    save();print(json.dumps({k:q[k] for k in ['status','opt','new_units_compiled','actual_physical_caller_processes']}))
    return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.work,a.raw,a.opt)
