"""Actual original-module redistribution witnesses, never a field trajectory.

Initial soil/grid/hydraulics come from the untouched registered Grassgrowth
input. A labelled one-centimetre pond sentinel tests preservation of an existing
store when no density or water content changes. It is not management input.
Only original SWAP initialization runs; the dynamic task is never called.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, time

R = Path(__file__).resolve().parents[2]
SHA = lambda b: hashlib.sha256(b).hexdigest()
ORIGINAL = '731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'


def diagnostic(raw):
    assert SHA(raw) == ORIGINAL
    declaration = b'   public :: DoTillage\r\n'
    contains = b'   contains\r\n'
    added = b'   public :: hybrid_tillage_pond_preservation_witness\r\n'
    body = '\r\n'.join([
        '   subroutine hybrid_tillage_pond_preservation_witness',
        '      use MOD_MvG, only: watcon',
        '      real(8) :: before_water, after_water, before_pond',
        '      integer :: node',
        '      ! A technical store sentinel, not a scientific management table.',
        '      MaxNumSoilCP=NumNod; MaxNumSoilHo=NumLay; iRedist=1',
        '      do node=1,NumNod',
        '         theta(node)=watcon(node,h(node))',
        '         if(theta(node)>ParamVG(2,layer(node))) error stop "non-oversaturated witness required"',
        '      end do',
        '      pond=1d0; before_pond=pond',
        '      before_water=pond+sum(theta(1:NumNod)*dz(1:NumNod))',
        '      call Adapt_WC_H(.false.)',
        '      after_water=pond+sum(theta(1:NumNod)*dz(1:NumNod))',
        "      write(*,'(a,4(1x,es26.17))') 'ORIGINAL_POND_WITNESS',before_pond,pond,before_water,after_water",
        '   end subroutine hybrid_tillage_pond_preservation_witness', '',
    ]).encode('cp1252') + b'\r\n'
    assert raw.count(declaration) == raw.count(contains) == 1
    result = raw.replace(declaration, declaration+added, 1).replace(contains, contains+body, 1)
    assert result.replace(declaration+added, declaration, 1).replace(contains+body, contains, 1) == raw
    return result


def driver():
    return '''program original_coupled_discovery
use MOD_tillage, only: hybrid_tillage_pond_preservation_witness
use MOD_arrays, only: fillen
use MOD_swap_base, only: swmacro, swtill
use swap_exchange, only: swap_input, swap_output
implicit none
interface
subroutine SWAP(iCaller,iTask,tstart_in,tend_in,swp_file,outfile,toswap,fromswap)
use MOD_arrays, only: fillen
use swap_exchange, only: swap_input,swap_output
integer,intent(in)::iCaller,iTask
real(8),intent(inout)::tstart_in,tend_in
character(len=fillen),intent(in),optional::swp_file,outfile
type(swap_input),intent(in),optional::toswap
type(swap_output),intent(out),optional::fromswap
end subroutine
end interface
real(8)::first,last
character(len=fillen)::filename
filename='swap.swp'
first=0d0;last=0d0
call SWAP(0,1,first,last,swp_file=filename)
if(swmacro/=0.or.swtill/=0)error stop 'Original inactive input required'
call hybrid_tillage_pond_preservation_witness
write(*,'(a)')'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED'
end program
'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--provider', type=Path, required=True)
    p.add_argument('--build-O0', type=Path, required=True)
    p.add_argument('--build-O2', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    git = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    prepared = json.loads((a.provider/'PREPARED.json').read_bytes())
    for name, digest in prepared['provider_files'].items():
        assert SHA((a.provider/name).read_bytes()) == digest
    compiler = Path(shutil.which('gfortran'))
    assert SHA(compiler.read_bytes()) == prepared['toolchain']['gfortran']['sha256']
    original = (a.provider/'build/swap-selected/tillage.f90').read_bytes()
    source = diagnostic(original)
    case = a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
    inputs = prepared['inputs']['HYBRID_GRASSGROWTH_WATER']
    for name, digest in inputs.items():
        raw = (case/name).read_bytes()
        assert SHA(raw) == digest
        assert raw.replace(b'\r\n',b'\n') == (R/'reference/swap-4.3.1/projects/2.grassgrowth'/name).read_bytes().replace(b'\r\n',b'\n')
    a.output.mkdir()
    report = dict(status='RUNNING_ORIGINAL_COMPONENT_DISCOVERY', actual_source=head,
        original_physical_source_sha256=SHA(original), diagnostic_source_sha256=SHA(source),
        diagnostic_exact_inverse=True, authentic_inputs=inputs,
        controller_sha256=SHA(Path(__file__).read_bytes()), provider_sha256=SHA((a.provider/'PREPARED.json').read_bytes()),
        compiler_sha256=SHA(compiler.read_bytes()), compiler_executions=0, link_executions=0,
        original_initialization_calls=0, dynamic_SWAP_calls=0, physical_model_days=0,
        sentinel_role='Technical existing pond store; not a management or field dataset', contexts=[])
    save = lambda: (a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    save()
    for opt in ('O0','O2'):
        root = getattr(a,'build_'+opt)
        assert root.is_dir() and not list(root.iterdir())
        build = root/'build';build.mkdir()
        work = root/'original-input-initialization';work.mkdir()
        for name in inputs:
            target=work/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((case/name).read_bytes())
        (build/'tillage.f90').write_bytes(source)
        (build/'driver.f90').write_text(driver(),encoding='utf8',newline='\n')
        commands=[]
        def run(command, kind, cwd=build):
            started=time.perf_counter()
            child=subprocess.run(list(map(str,command)),cwd=cwd,capture_output=True,timeout=60)
            stem='command-'+str(len(commands))
            (build/(stem+'.stdout')).write_bytes(child.stdout);(build/(stem+'.stderr')).write_bytes(child.stderr)
            commands.append(dict(command=list(map(str,command)),kind=kind,cwd=str(cwd),returncode=child.returncode,seconds=time.perf_counter()-started,stdout=stem+'.stdout',stderr=stem+'.stderr'))
            report[kind+'_executions']=report.get(kind+'_executions',0)+1;save()
            child.check_returncode();return child
        flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
        run([compiler,*flags,'-c','tillage.f90'],'compiler')
        run([compiler,*flags,'-c','driver.f90'],'compiler')
        objects=[build/'tillage.o' if v.name=='tillage.o' else v for v in sorted((a.provider/'build/swap-obj').glob('*.o')) if v.name!='swap_main.o']
        exe=build/('original-component.exe' if os.name=='nt' else 'original-component')
        run([compiler,'-fcheck=all','-o',exe,build/'driver.o',*objects,a.provider/'build/ttutil-obj/libttutil.a'],'link')
        child=run([exe],'original_initialization',work);report['original_initialization_calls']+=1
        witness=[line.split() for line in child.stdout.decode().splitlines() if line.startswith('ORIGINAL_POND_WITNESS')]
        assert len(witness)==1 and b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in child.stdout
        values=list(map(float,witness[0][1:]));assert len(values)==4
        before_pond,after_pond,before,after=values
        assert before_pond==1 and after_pond==0 and abs((before-after)-1)<1e-12
        report['contexts'].append(dict(optimization=opt,actual_source=head,original_pond_before=before_pond,original_pond_after=after_pond,weighted_total_water_before=before,weighted_total_water_after=after,original_store_disposal_witness=True,positive_physical_qualification=False))
        (build/'BUILD.json').write_text(json.dumps(dict(actual_source=head,executable_sha256=SHA(exe.read_bytes()),commands=commands,original_linked_objects={v.name:SHA(v.read_bytes()) for v in objects if v.parent!=build}),indent=2)+'\n',encoding='utf8')
        save();print(opt,'ACTUAL_ORIGINAL_POND_DISPOSAL_WITNESS_RETAINED',flush=True)
    report['status']='ACTUAL_ORIGINAL_MODULE_POND_DISPOSAL_WITNESS_BOTH_OPTIMIZATIONS_NO_DYNAMIC_PERIOD';save()


if __name__=='__main__':
    main()
