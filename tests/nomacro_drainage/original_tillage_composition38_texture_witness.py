"""Original texture-reader selector dependency witness on authentic input.

After real Grassgrowth initialization, explicit negative memory canaries detect
whether the original private reader loads the existing authentic PSILT/PCLAY
table with heat disabled and SWTILL selected. No active event executes, no dates
or management parameters are manufactured, and original arrays/flags are restored.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys, time

R = Path(__file__).resolve().parents[2]
SHA = lambda b: hashlib.sha256(b).hexdigest()
ORIGINAL = '572f5e99fba692f31a5dc30a7bd438628c1afec37edf5423b7e30a7f5ce40424'


def diagnostic(raw, expected=ORIGINAL):
    assert SHA(raw)==expected
    declaration=b'   private :: read_soil_layer, read_texture_orgmat, calcgrid\r\n'
    contains=b'   contains\r\n'
    added=b'   public :: hybrid_original_texture_witness\r\n'
    body=('\r\n'.join([
      '   subroutine hybrid_original_texture_witness(mode)',
      '      use MOD_grid, only: NumLay',
      '      use MOD_texture_orgmat, only: psilt,pclay',
      '      integer,intent(in)::mode',
      '      integer::old_heat,old_calc,old_tillage',
      '      real(8)::original_silt(NumLay),original_clay(NumLay)',
      '      if(mode/=1)error stop "diagnostic role"',
      '      original_silt=psilt(1:NumLay);original_clay=pclay(1:NumLay)',
      '      if(any(original_silt<0d0).or.any(original_silt>1d0).or.any(original_clay<=0d0).or.any(original_clay>1d0))error stop "authentic initialized texture required"',
      '      old_heat=swhea;old_calc=swcalt;old_tillage=swtill',
      '      psilt(1:NumLay)=-12345d0;pclay(1:NumLay)=-67890d0',
      '      swhea=0;swcalt=1;swtill=1',
      "      write(*,'(a,3(1x,i0))')'TEXTURE_READER_FLAGS',swhea,swcalt,swtill",
      '      call read_texture_orgmat',
      "      write(*,'(a,*(1x,es26.17))')'TEXTURE_EXPECTED_SILT',original_silt",
      "      write(*,'(a,*(1x,es26.17))')'TEXTURE_EXPECTED_CLAY',original_clay",
      "      write(*,'(a,*(1x,es26.17))')'TEXTURE_ACTUAL_SILT',psilt(1:NumLay)",
      "      write(*,'(a,*(1x,es26.17))')'TEXTURE_ACTUAL_CLAY',pclay(1:NumLay)",
      '      psilt(1:NumLay)=original_silt;pclay(1:NumLay)=original_clay',
      '      swhea=old_heat;swcalt=old_calc;swtill=old_tillage',
      '   end subroutine hybrid_original_texture_witness','',
    ])+'\r\n').encode('cp1252')
    assert raw.count(declaration)==raw.count(contains)==1
    result=raw.replace(declaration,declaration+added,1).replace(contains,contains+body,1)
    assert result.replace(declaration+added,declaration,1).replace(contains+body,contains,1)==raw
    return result


def driver():
    return '''program original_coupled_discovery
use MOD_swap_base, only: hybrid_original_texture_witness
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
integer::mode
character(len=fillen)::filename
filename='swap.swp'
first=0d0;last=0d0
call SWAP(0,1,first,last,swp_file=filename)
if(swmacro/=0.or.swtill/=0)error stop 'Original inactive input required'
do mode=1,1
call hybrid_original_texture_witness(mode)
end do
write(*,'(a)')'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED'
end program
'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--provider', type=Path, required=True)
    p.add_argument('--build-O0', type=Path)
    p.add_argument('--build-O2', type=Path)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--variant', choices=('original',), default='original')
    p.add_argument('--optimization',nargs='+',choices=('O0','O2'),default=['O0','O2'])
    a = p.parse_args()
    assert len(a.optimization)==len(set(a.optimization))
    assert all(getattr(a,'build_'+opt) is not None for opt in a.optimization)
    git = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    prepared = json.loads((a.provider/'PREPARED.json').read_bytes())
    accepted='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
    if os.name=='posix':
        assert len(a.optimization)==1
        accepted={'O0':'0b1fa95b0a69410a7f8f0d5f57529008cbcaa7ffa438b51885d39c223d8d7912',
                  'O2':'0fd5720c4b481c295895006186120782c6804aa2996f1454c5a776d0b8d16cbb'}[a.optimization[0]]
    else:assert os.name=='nt'
    assert SHA((a.provider/'PREPARED.json').read_bytes())==accepted
    for name, digest in prepared['provider_files'].items():
        assert SHA((a.provider/name).read_bytes()) == digest
    compiler = Path(shutil.which('gfortran'))
    assert SHA(compiler.read_bytes()) == prepared['toolchain']['gfortran']['sha256']
    original = (a.provider/'build/swap-selected/swap_base.f90').read_bytes()
    assert a.variant=='original';production=original
    source = diagnostic(production,SHA(production))
    case = a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
    inputs = prepared['inputs']['HYBRID_GRASSGROWTH_WATER']
    for name, digest in inputs.items():
        raw = (case/name).read_bytes()
        assert SHA(raw) == digest
        assert raw.replace(b'\r\n',b'\n') == (R/'reference/swap-4.3.1/projects/2.grassgrowth'/name).read_bytes().replace(b'\r\n',b'\n')
    a.output.mkdir()
    report = dict(status='RUNNING_ORIGINAL_COMPONENT_DISCOVERY', actual_source=head,selected_optimizations=a.optimization,
        original_physical_source_sha256=SHA(original), production_physical_source_sha256=SHA(production),variant=a.variant, diagnostic_source_sha256=SHA(source),
        diagnostic_exact_inverse=True, authentic_inputs=inputs,
        controller_sha256=SHA(Path(__file__).read_bytes()), provider_sha256=SHA((a.provider/'PREPARED.json').read_bytes()),
        compiler_sha256=SHA(compiler.read_bytes()), compiler_executions=0, link_executions=0,
        original_initialization_calls=0, dynamic_SWAP_calls=0, physical_model_days=0,
        sentinel_role='Memory canary on original texture reader; selector control only, no management data', contexts=[])
    save = lambda: (a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    save()
    for opt in a.optimization:
        root = getattr(a,'build_'+opt)
        assert root.is_dir() and not list(root.iterdir())
        build = root/'build';build.mkdir()
        work = root/'original-input-initialization';work.mkdir()
        for name in inputs:
            target=work/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((case/name).read_bytes())
        (build/'swap_base.f90').write_bytes(source)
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
        run([compiler,*flags,'-c','swap_base.f90'],'compiler')
        run([compiler,*flags,'-c','driver.f90'],'compiler')
        objects=[build/'swap_base.o' if v.name=='swap_base.o' else v for v in sorted((a.provider/'build/swap-obj').glob('*.o')) if v.name!='swap_main.o']
        exe=build/('original-component.exe' if os.name=='nt' else 'original-component')
        run([compiler,'-fcheck=all','-o',exe,build/'driver.o',*objects,a.provider/'build/ttutil-obj/libttutil.a'],'link')
        child=run([exe],'original_initialization',work);report['original_initialization_calls']+=1
        lines=child.stdout.decode().splitlines()
        rows=lambda prefix:[list(map(float,v.split()[1:])) for v in lines if v.startswith(prefix+' ')]
        flags,=rows('TEXTURE_READER_FLAGS');assert flags==[0,1,1]
        silt,=rows('TEXTURE_EXPECTED_SILT');clay,=rows('TEXTURE_EXPECTED_CLAY')
        observed_silt,=rows('TEXTURE_ACTUAL_SILT');observed_clay,=rows('TEXTURE_ACTUAL_CLAY')
        assert len(silt)==len(clay)==len(observed_silt)==len(observed_clay)==5
        assert all(0<=v<=1 for v in silt) and all(0<v<=1 for v in clay)
        assert observed_silt==[-12345]*5 and observed_clay==[-67890]*5
        assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in child.stdout
        report['contexts'].append(dict(optimization=opt,actual_source=head,flags=flags,authentic_silt=silt,authentic_clay=clay,unread_silt_canary=observed_silt,unread_clay_canary=observed_clay,role='ORIGINAL_TEXTURE_READER_DEPENDENCY_WITNESS_NOT_ACTIVE_MANAGEMENT',original_input_files_unchanged=True,scientific_parameter_series_manufactured=False))
        (build/'BUILD.json').write_text(json.dumps(dict(actual_source=head,executable_sha256=SHA(exe.read_bytes()),commands=commands,original_linked_objects={v.name:SHA(v.read_bytes()) for v in objects if v.parent!=build}),indent=2)+'\n',encoding='utf8')
        save();print(opt,a.variant,'ACTUAL_ORIGINAL_TEXTURE_READER_DEPENDENCY_WITNESS_RETAINED',flush=True)
    report['status']='ACTUAL_ORIGINAL_TEXTURE_READER_DEPENDENCY_WITNESS_BOTH_OPTIMIZATIONS_NO_DYNAMIC_PERIOD';save()


if __name__=='__main__':
    main()
