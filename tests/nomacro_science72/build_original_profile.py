"""Small real joint72 driver; exact compatible core objects, measured commands."""
import argparse,json,os,platform,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'app/hybrid_water')]
from fortran_build import closure,MODULE
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science72.current_scope import check

def main(output,opt,preflight_only=False,variants=None,continuation=False,native_cache=False):
    scope=check();actual=scope['actual_head']
    selection=json.loads((Path(__file__).parent/'SELECT_ORIGINAL_PROFILE_V1.json').read_bytes())
    variants=variants or ['original'];assert len(variants)==len(set(variants)) and set(variants)<=set(selection['variants'])
    if native_cache:
        native_selection=json.loads((Path(__file__).parent/'SELECT_NATIVE72.json').read_bytes())
        assert native_selection['hosts']==['ubuntu-latest','windows-latest'] and native_selection['optimizations']==['O0','O2']
        assert variants==native_selection['variants']==['original'] and not continuation
        assert native_selection['actually_compiled_per_actor']==4 and native_selection['exact_compatible_prior_native_objects_per_actor']==35
        assert not native_selection['whole_SWAP_energy_qualified'] and native_selection['excluded_pair_actual_selections']==0
    units,imports=closure('tests/nomacro_science72/original_profile_driver72.f90')
    paths=[p.relative_to(ROOT).as_posix() for p in units]
    assert paths==selection['actual_compile_closure'] and len(paths)==39
    source=blobs(actual,paths);models={p:H(v) for p,v in source.items()}
    if not continuation:output.mkdir(parents=True,exist_ok=False)
    inputs={}
    for variant in selection['variants']:
        path='integration/nomacro-science72/INPUTS/profile513-'+variant+'.bits'
        body=git('show',actual+':'+path);pin=json.loads(git('show',actual+':'+path+'.json'))
        assert H(body)==pin['input_sha256']==selection['input_sha256'][variant]
        target=output/(variant+'.bits')
        if target.exists():assert target.read_bytes()==body
        else:target.write_bytes(body)
        inputs[variant]=pin
    if native_cache:
        from tests.nomacro_science72.native_cache import NativeCompilerArchive
        archive=NativeCompilerArchive(opt);pin=archive.pin;prefix='trajectory/'
    else:
        pin=json.loads((ROOT/'integration/nomacro-science71/LOCAL_JOINT_CUSTODY.json').read_bytes())
        archive=RetainedArchive(pin);prefix='science71-joint-surface-'+opt+('-v3' if opt=='O0' else '-v1')+'/compiled/'
        if opt=='O0':
            pin=json.loads((ROOT/'integration/nomacro-science72/FIRST_INNER64_REFUSAL_CUSTODY_V1.json').read_bytes())
            archive=RetainedArchive(pin);prefix='original-refused-build/compiled/'
    old=json.loads(archive.read(prefix+'BUILD.json'))
    owners={m.lower():p for p,body in source.items() for m in MODULE.findall(body.decode())}
    dependencies={p.relative_to(ROOT).as_posix():{owners[m] for m in imports[p] if m in owners} for p in units}
    changed={p for p in paths if old['model_source_sha256'].get(p)!=models[p]}
    while True:
        expanded=changed|{p for p,uses in dependencies.items() if uses&changed}
        if expanded==changed:break
        changed=expanded
    expected=selection['actually_compiled_source_files'] if native_cache else selection['compilation_by_optimization'][opt]
    assert sorted(changed)==expected and len(changed)==(4 if native_cache or opt=='O2' else 1)
    report=dict(status='PREFLIGHT_ONLY',actual_source=actual,scope=scope,host=dict(platform=sys.platform,machine=platform.machine()),optimization=opt,
                compiled_closure_files=39,model_source_sha256=models,actual_compilation_selected=sorted(changed),
                retained_compiler_custody=pin,inputs=inputs,events=[],reused_objects={},whole_SWAP_energy_qualified=False,
                original_B1_heat_defect_established=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    if continuation:
        report=json.loads((output/'BUILD.json').read_bytes())
        assert report['model_source_sha256']==models and report['optimization']==opt
        assert report['status']=='ACTUAL_ORIGINAL_PROFILE72_ROBIN_HOT_COLD_EXECUTED_INDEPENDENT_READ_PENDING'
        assert not set(variants)&set(report['completed_variants'])
        for event in report['events']:
            assert H((output/(event['kind']+'.stdout')).read_bytes())==event['stdout_sha256']
            assert H((output/(event['kind']+'.stderr')).read_bytes())==event['stderr_sha256']
    def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
    save()
    if preflight_only:print(f'PREFLIGHT_ONLY39_SOURCE{len(changed)}_COMPILES{39-len(changed)}_EXACT_REUSED');return
    compiler=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
    assert H(compiler.read_bytes())==old['compiler_sha256']
    common=[f for f in old['flags'] if not f.startswith(('-J','-I'))];assert '-'+opt in common
    flags=common+['-J'+str(output),'-I'+str(output)]
    env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
    runtime={name:H((compiler.parent/name).read_bytes()) for name in ['libgfortran-5.dll','libquadmath-0.dll','libgcc_s_seh-1.dll','libwinpthread-1.dll'] if (compiler.parent/name).is_file()}
    if continuation:assert report['adjacent_GNU_runtime_files']==runtime and report['compiler_sha256']==H(compiler.read_bytes())
    report.update(status='BUILDING',compiler=str(compiler),compiler_sha256=H(compiler.read_bytes()),flags=flags,adjacent_GNU_runtime_files=runtime)
    unchanged_modules={m.lower() for p,body in source.items() if p not in changed for m in MODULE.findall(body.decode())}
    if not continuation:
        for name in archive.manifest['files']:
            filename=Path(name).name
            if name.startswith(prefix) and filename.endswith(('.mod','.smod')) and filename.split('.')[0].split('@')[0] in unchanged_modules:
                (output/filename).write_bytes(archive.read(name))
    def run(argv,label,cwd,limit=60):
        begin=time.monotonic();save()
        try:
            result=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=limit)
            stdout,stderr=result.stdout,result.stderr
            event=dict(kind=label,command=list(map(str,argv)),working_directory=str(cwd),returncode=result.returncode,seconds=time.monotonic()-begin)
        except subprocess.TimeoutExpired as e:
            stdout,stderr=e.stdout or b'',e.stderr or b''
            event=dict(kind=label,command=list(map(str,argv)),working_directory=str(cwd),returncode=None,censored_timeout_seconds=limit,seconds=time.monotonic()-begin)
        (output/(label+'.stdout')).write_bytes(stdout);(output/(label+'.stderr')).write_bytes(stderr)
        event.update(stdout_sha256=H(stdout),stderr_sha256=H(stderr),actual_execution_actor=actual)
        report['events'].append(event)
        if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
        save();assert event['returncode']==0,event
    objects=[];old_paths=list(old['model_source_sha256'])
    for i,path in enumerate(paths if not continuation else []):
        assert H((ROOT/path).read_bytes().replace(b'\r\n',b'\n'))==models[path]
        obj=output/(str(i)+'.o')
        if path in changed:run([compiler,*flags,'-c',ROOT/path,'-o',obj],'compile'+str(i),output)
        else:
            member=prefix+str(old_paths.index(path))+'.o';body=archive.read(member);obj.write_bytes(body)
            report['reused_objects'][path]=dict(sha256=H(body),retained_logical_member=member,original_source=old['actual_source'])
            save()
        objects.append(obj)
    exe=output/'original_profile72.exe'
    if continuation:assert H(exe.read_bytes())==report['executable_sha256']
    else:
        run([compiler,*flags,*objects,'-o',exe],'link',output)
        report['executable_sha256']=H(exe.read_bytes());report['completed_variants']=[]
    for variant in variants:
        case=output/variant;case.mkdir();checkpoint=case/'checkpoint.bin'
        identity=[H(tag.encode()+b'\0'+(output/(variant+'.bits')).read_bytes()+b'\0'+json.dumps(models,sort_keys=True).encode()) for tag in ['JOINT72_PROFILE513','THERMAL72_PROFILE513','SOIL72_PROFILE513']]
        for mode in ['hot','cold']:
            cwd=case/mode;cwd.mkdir()
            run([exe,mode,output/(variant+'.bits'),checkpoint,*identity,case/'hot/accepted.bin','negative' if variant=='original' and mode=='hot' else 'none'],f'model_{variant}_{mode}',cwd,limit=selection['model_timeout_seconds'])
        assert (case/'hot/before.bin').read_bytes()==(case/'cold/before.bin').read_bytes()
        assert (case/'hot/accepted.bin').read_bytes()==(case/'cold/accepted.bin').read_bytes()==(case/'cold/terminal-cold.bin').read_bytes()
        report['completed_variants'].append(variant);save()
    (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=archive.pin,exact_member_locators=archive.read_rows),indent=2)+'\n')
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    report.update(status='ACTUAL_ORIGINAL_PROFILE72_ROBIN_HOT_COLD_EXECUTED_INDEPENDENT_READ_PENDING',actual_compiles=len(changed),actual_links=1,
                  actual_model_processes=2*len(report['completed_variants']),reused_exact_objects=len(report['reused_objects']),
                  current_original_profile_energy_qualified=False,runtime_robustness_qualified=False)
    save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','reused_exact_objects']}))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--optimization',choices=['O0','O2'],required=True);parser.add_argument('--preflight-only',action='store_true');parser.add_argument('--variants',nargs='+',choices=['original','hotter','colder','zero']);parser.add_argument('--continue-output',action='store_true');parser.add_argument('--native-original-cache',action='store_true')
    args=parser.parse_args();main(args.output.resolve(),args.optimization,args.preflight_only,args.variants,args.continue_output,args.native_original_cache)
