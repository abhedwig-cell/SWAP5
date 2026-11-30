"""Real original/corrected RIA module closure; no model timestep or fake provider."""
import argparse,hashlib,importlib.util,json,os,re,subprocess,sys,time
from pathlib import Path

R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for name in ['reference-work','build-root','input','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--','app','src','tools','tests','reference')
    a.output.mkdir();work=a.build_root;assert work.is_dir() and not any(work.iterdir())
    sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tools/solute')]
    import user_prepare
    user_prepare.validate(a.reference_work)
    original=a.reference_work/'build/swap-selected';obj=a.reference_work/'build/swap-obj';tt=a.reference_work/'build/ttutil-obj'
    patch=R/'reference/swap-4.3.1/patches/NOMACRO-IMPLICIT-RIA12-DERIVATIVE-01/source.py'
    spec=importlib.util.spec_from_file_location('explicit_ria12_component_patch',patch);correction=importlib.util.module_from_spec(spec);spec.loader.exec_module(correction)
    raw=(original/'MOD_RIA.f90').read_bytes();new=correction.source(raw,'MOD_RIA.f90')
    # Full exact original postimage inverse, including every unchanged procedure.
    manifest=json.loads(patch.with_name('manifest.json').read_text())['files']['MOD_RIA.f90']
    variants=[v for v in manifest['variants'] if v['original_sha256']==SHA(raw)];assert len(variants)==1
    edit=manifest['ordered_literal_edits'][0];before=edit['before'].encode();after=edit['after'].encode()
    if variants[0]['ending']=='CRLF':before=before.replace(b'\n',b'\r\n');after=after.replace(b'\n',b'\r\n')
    assert new.count(after)==1 and new.replace(after,before,1)==raw
    (work/'MOD_RIA.f90').write_bytes(new);(work/'original_MOD_RIA.f90').write_bytes(raw)
    base=(original/'swap_base.f90').read_bytes();(work/'swap_base.f90').write_bytes(base)
    errorraw=(original/'swapoutput.f90').read_bytes();fragment=re.search(rb'(?mi)^    subroutine swap_error \([^\r\n]*\r?\n.*?^    end[ \t]*\r?\n',errorraw,re.S)
    assert fragment and fragment[0].count(b'subroutine')==1
    (work/'original_swapoutput.f90').write_bytes(errorraw);(work/'swap_error.f90').write_bytes(fragment[0])
    drivers=['implicit_ria12_derivative_probe.f90','ria12_reference_probe.f90']
    for name in drivers:(work/name).write_bytes((R/'tests/nomacro_drainage'/name).read_bytes())
    providers=[obj/'variables.o',obj/'description.o'];library=tt/'libttutil.a'
    flags=['-'+a.optimization,'-ffree-line-length-none','-fallow-argument-mismatch','-finit-local-zero','-ffp-contract=off','-march=x86-64','-mtune=generic','-ffunction-sections','-fdata-sections','-fcheck=all']
    includes=['-J.','-I.','-I'+str(obj),'-I'+str(tt)]
    q=dict(status='RUNNING_ACTUAL_RIA12_COMPONENT',actual_source=head,optimization=a.optimization,original_RIA_raw_sha256=SHA(raw),corrected_RIA_raw_sha256=SHA(new),original_whole_module_inverse=True,original_PREPARED_sha256=SHA((a.reference_work/'PREPARED.json').read_bytes()),original_objects={str(f):SHA(f.read_bytes()) for f in [*providers,library]},actual_inputs_sha256=SHA((a.input/'swap.swp').read_bytes()),flags=flags,compiler=[],native=[],model_executions=0,model_days=0,canonical_admission=False)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    def run(command,label,timeout=60):
        started=time.perf_counter();child=subprocess.run(command,cwd=work,capture_output=True,timeout=timeout)
        for suffix,value in [('stdout',child.stdout),('stderr',child.stderr)]:
            (a.output/(label+'.'+suffix)).write_bytes(value)
        item=dict(command=command,returncode=child.returncode,seconds=time.perf_counter()-started,stdout_sha256=SHA(child.stdout),stderr_sha256=SHA(child.stderr))
        q['compiler' if command[0]=='gfortran' else 'native'].append(item);save();child.check_returncode();return child.stdout
    try:
        for name in ['swap_base','MOD_RIA','swap_error']:
            run(['gfortran',*flags,*includes,'-c',name+'.f90','-o',name+'.o'],'compile-'+name)
        suffix='.exe' if os.name=='nt' else ''
        programs={name:Path(name).stem+suffix for name in drivers}
        for name in drivers:
            run(['gfortran',*flags,*includes,'-c',name,'-o',name+'.o'],'compile-'+name)
            run(['gfortran',*flags,'-Wl,--gc-sections','swap_base.o','MOD_RIA.o','swap_error.o',name+'.o',*map(str,providers),str(library),'-o',programs[name]],'link-'+name)
        output=run([str(work/programs[drivers[0]]),str(a.input/'swap.swp')],'corrected-derivative')
        rows=[line.split() for line in output.decode().splitlines() if line.startswith('ACTUAL_RIA12_DERIVATIVE ')]
        assert len(rows)==430 and b'RIA12_ACTUAL_LIQUID_DERIVATIVE_COMPONENT_PASS' in output
        heads=sorted({float(row[5]) for row in rows})
        (work/'heads.txt').write_text(str(len(heads))+'\n'+''.join(format(v,'.17g')+'\n' for v in heads))
        corrected=run([str(work/programs[drivers[1]]),str(a.input/'swap.swp'),str(work/'heads.txt'),str(work/'corrected-parameters.bin')],'corrected-original-functions')
        # Same real original driver/inputs/providers, replace only complete RIA
        # module by its byte-exact original source and run fresh original oracle.
        run(['gfortran',*flags,*includes,'-c','original_MOD_RIA.f90','-o','original_MOD_RIA.o'],'compile-original-RIA')
        run(['gfortran',*flags,'-Wl,--gc-sections','swap_base.o','original_MOD_RIA.o','swap_error.o',drivers[1]+'.o',*map(str,providers),str(library),'-o','original-reference'+suffix],'link-original-reference')
        original_result=run([str(work/('original-reference'+suffix)),str(a.input/'swap.swp'),str(work/'heads.txt'),str(work/'original-parameters.bin')],'actual-original-functions')
        assert corrected==original_result
        assert (work/'corrected-parameters.bin').read_bytes()==(work/'original-parameters.bin').read_bytes()
        for name in drivers:assert (work/name).read_bytes()==(R/'tests/nomacro_drainage'/name).read_bytes()
        q.update(driver_output_naming='SOURCE_FILENAME_PRESERVED_DISTINCT_EXECUTABLE_STEM_V2',
                 executable_sha256={programs[name]:SHA((work/programs[name]).read_bytes()) for name in drivers})
        q.update(status='ACTUAL_RIA12_LIQUID_DERIVATIVE_COMPONENT_PASS_NOT_RUNTIME_QUALIFIED',queries=len(rows),actual_original_function_comparisons=len(heads)*2,original_retention_capacity_conductivity_stdout_exact=True,original_parameter_bytes_exact=True,derivative_component_relative_limit='2e-9',full_model_tolerances_changed=False,driver_raw_sha256={name:SHA((work/name).read_bytes()) for name in drivers},maximum_relative_error=output.decode().split('RIA12_ACTUAL_LIQUID_DERIVATIVE_COMPONENT_PASS')[-1].strip())
    except Exception as error:q.update(status='FAILED_ACTUAL_RIA12_COMPONENT_NOT_QUALIFIED',error=repr(error));raise
    finally:save()
    assert git('rev-parse','HEAD').decode().strip()==head
    print(q['status'],a.optimization,q['queries'],q['maximum_relative_error'],flush=True)


if __name__=='__main__':main()
