"""Bounded affected-case observation of current strict generated donor sources.

This explicitly labelled test build is not a public provider/BUILD identity.
It preserves the real current strict sources and changes only HeadCalc through
current_source's complete inverse. No old periods or controls are replayed.
"""
import argparse, json, os, re, subprocess, time, traceback
from pathlib import Path
from tests.nomacro_science71.git_bytes import git, H
from tests.nomacro_science115.current_source import render
from tests.nomacro_science115.prepare import J

ROOT = Path(__file__).resolve().parents[2]


def observe(work, build, raw, resume_link=False):
    assert not git('status', '--porcelain')
    if not resume_link:
        assert not list(build.iterdir()) and not list(raw.iterdir())
    cache = work/'science115-retained-input-cache-v1'
    emitted = work/'science115-current-source-preflight-v1'
    pre = json.loads((ROOT/'integration/nomacro-science115/CURRENT_STRICT_SOURCE_PREFLIGHT_V1.json').read_bytes())['actual_production_source_emission']
    material = json.loads((cache/'MATERIALIZATION115.json').read_bytes())
    for name, sha in material['sdk_provider_files'].items():
        assert H((J/name).read_bytes()) == sha, name
    for name, row in material['retained_materialized'].items():
        assert H((cache/name).read_bytes()) == row['sha256'], name
    for name, sha in pre['generated'].items():
        assert H((emitted/name).read_bytes()) == sha, name
    # All actual emitter outputs, including providers separately compiled before
    # the patched list in daily_host.build. Bind exact extras as well.
    sources = {p.name: p.read_bytes() for p in emitted.glob('*.f90')}
    expected_extras = {'hybrid_step_budget.f90', 'snow_undrained_root_state.f90'}
    assert set(sources)-set(pre['generated']) == expected_extras
    # This emitted helper is literally embedded into macropore by the real
    # production emitter, not a second link unit.
    assert sources['macropore.f90'].replace(b'\r\n',b'\n').count(sources['snow_undrained_root_state.f90'].replace(b'\r\n',b'\n')) == 1
    body, inverse = render(sources['headcalc.f90'], (J/'build/swap-selected/headcalc.f90').read_bytes())
    q = dict(status='BEFORE_CURRENT_STRICT_CANDIDATE_OBSERVATION',
             actual_source=git('rev-parse', 'HEAD').decode().strip(),
             parent_source_preflight=pre, complete_numerical_inverse=inverse,
             actual_emitted_input_sha256={n: H(b) for n,b in sources.items()},
             original_input_materialization=material, commands=[],
             compiler_calls=0, link_calls=0, affected_model_children=0,
             default_production_selected=False, public_provider_BUILD_created=False,
             old_reference_periods_reexecuted=0, excluded_pair_actual_selections=0,
             science_qualified=False, whole_SWAP_energy_qualified=False)
    sources['headcalc.f90'] = body
    if resume_link:
        prior_bytes=(raw/'CURRENT_OBSERVATION115.json').read_bytes()
        prior=json.loads(prior_bytes)
        assert prior['status']=='CURRENT_STRICT_OBSERVATION_REFUSED_OR_FAILED_NOT_SCIENCE_PASS'
        assert prior['affected_model_children']==0 and prior['commands'][-1]['kind']=='link_calls'
        assert prior['commands'][-1]['returncode']==1
        assert prior['complete_numerical_inverse']==inverse
        assert prior['actual_emitted_input_sha256']==q['actual_emitted_input_sha256']
        for name,data in sources.items():assert (build/name).read_bytes()==data
        for name,sha in prior['actual_prelink_object_sha256'].items():assert H(Path(name).read_bytes())==sha
        (raw/'ORIGINAL_LINK_REFUSAL115.json').write_bytes(prior_bytes)
        prior['prior_operational_failures']=[dict(exception=prior.pop('exception'),report='ORIGINAL_LINK_REFUSAL115.json',sha256=H(prior_bytes),reason='Test harness linked a helper already literally embedded in macropore; zero model calls')]
        prior['actual_resume_source']=q['actual_source'];prior['status']='BEFORE_CURRENT_STRICT_LINK_RESUME'
        q=prior
    else:
        for name, data in sources.items():
            (build/name).write_bytes(data)
        (raw/'CURRENT_COMPLETE_INVERSE115.json').write_text(json.dumps(inverse,indent=2)+'\n')
    def save():
        (raw/'CURRENT_OBSERVATION115.json').write_text(json.dumps(q,indent=2)+'\n')
    compiler = Path('C:/msys64/ucrt64/bin/gfortran.exe')
    assert H(compiler.read_bytes()) == material['compiler']['sha256']
    def child(argv, cwd, kind, timeout, stdin=None):
        row = dict(kind=kind, argv=list(map(str,argv)), executable_sha256=H(compiler.read_bytes()) if kind!='affected_model_children' else H(Path(argv[0]).read_bytes()), status='BEFORE_CHILD')
        if stdin is not None:
            row['stdin_sha256']=H(stdin); (raw/'MODEL_STDIN115.txt').write_bytes(stdin)
        q['commands'].append(row); q[kind]+=1; save(); start=time.perf_counter()
        try:
            p=subprocess.run(row['argv'], cwd=cwd, input=stdin, capture_output=True, timeout=timeout)
            out,err,rc,censored=p.stdout,p.stderr,p.returncode,False
        except subprocess.TimeoutExpired as e:
            out,err,rc,censored=e.stdout or b'',e.stderr or b'',None,True
        prefix=str(len(q['commands']))
        for suffix,data in [('stdout',out),('stderr',err)]:
            (raw/(prefix+'.'+suffix)).write_bytes(data)
            row[suffix]=dict(path=prefix+'.'+suffix,bytes=len(data),sha256=H(data))
        row.update(status='CHILD_CENSORED' if censored else 'CHILD_RETURNED',returncode=rc,censored=censored,seconds=time.perf_counter()-start)
        save();return rc,out,err
    save()
    try:
        flags=pre['compile_command_prefix'][1:]
        order=['hybrid_step_budget.f90',*pre['generated']]
        if not resume_link:
            for name in order:
                rc,_,_=child([compiler,*flags,'-c',name],build,'compiler_calls',45)
                assert rc==0, ('compile refused',name)
        original_objects=sorted((J/'build/swap-obj').glob('*.o'))
        replacements={Path(n).with_suffix('.o').name for n in order}
        objects=[build/p.name if p.name in replacements else p for p in original_objects]
        extras=sorted(replacements-{p.name for p in original_objects})
        objects += [build/n for n in extras]
        assert len(original_objects)==63
        q['actual_prelink_object_sha256']={str(p):H(p.read_bytes()) for p in objects}
        lib=J/'build/ttutil-obj/libttutil.a';q['ttutil_sha256']=H(lib.read_bytes());save()
        exe=build/'current-strict-candidate115.exe'
        rc,_,_=child([compiler,'-o',exe,*objects,lib],build,'link_calls',45)
        assert rc==0, 'link refused'
        case=raw/'original-case';case.mkdir()
        for p in (cache/'case').rglob('*'):
            if p.is_file():
                dest=case/p.relative_to(cache/'case');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
        stdin=(''.join(f'{day} -1\n' for day in range(1,37))+'0 -1\n').encode()
        rc,out,err=child([exe,'./swap.swp'],case,'affected_model_children',30,stdin)
        q.update(status='CURRENT_STRICT_TEST_CANDIDATE_OBSERVED_NOT_SCIENCE_ADMISSION',
                 executable_sha256=H(exe.read_bytes()),
                 day_return_count=len(re.findall(rb'HYBRID_DAY_RETURN ',out)),
                 normal_completion=b'Swap normal completion!' in out,
                 signal_fpe=b'SIGFPE' in err,
                 predictor_events=out.count(b'SCIENCE115_GARDNER_RESIDUAL_SEED '),
                 nonfinite_rejections=out.count(b'SCIENCE115_NONFINITE_TRIAL_REJECTED '))
        q['actual_model_returncode']=rc
        q['model_output_inventory']={str(p.relative_to(case)):dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in case.rglob('*') if p.is_file()}
        save()
    except Exception:
        q['status']='CURRENT_STRICT_OBSERVATION_REFUSED_OR_FAILED_NOT_SCIENCE_PASS'
        q['exception']=traceback.format_exc();save();raise
    return q


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--resume-link',action='store_true');a=p.parse_args()
    q=observe(a.work,a.build,a.raw,a.resume_link)
    print(json.dumps({k:q[k] for k in ('status','compiler_calls','link_calls','affected_model_children','actual_model_returncode','day_return_count','normal_completion','predictor_events','nonfinite_rejections')}))
