"""Original Change_MvGpars cache/alias witness on authentic Grassgrowth init.

The first density1000 control is taken from the original module's TEST branch.
It is a technical component vector, not a dated management or field dataset.
The diagnostic injection has an exact byte inverse to the original module.
Only original SWAP initialization runs; the dynamic task is never called.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys, time

R = Path(__file__).resolve().parents[2]
SHA = lambda b: hashlib.sha256(b).hexdigest()
ORIGINAL = '731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'


def diagnostic(raw, expected=ORIGINAL):
    assert SHA(raw)==expected
    declaration=b'   public :: DoTillage\r\n';contains=b'   contains\r\n'
    added=b'   public :: hybrid_tillage_hydraulic_cache_witness\r\n'
    body=('\r\n'.join([
        '   subroutine hybrid_tillage_hydraulic_cache_witness(mode)',
        '      use MOD_MvG, only: calc_cofgen_extra, watcon',
        '      use variables, only: thetar, thetas, thetsl',
        '      integer,intent(in)::mode',
        '      real(8)::cache_error,alias_error,old_water,new_water,expected25',
        '      integer::node',
        '      if(mode/=1) error stop "diagnostic mode"',
        '      MaxNumSoilCP=NumNod;MaxNumSoilHo=NumLay;i_n_model=1',
        '      if(allocated(Rho_last)) deallocate(Rho_last)',
        '      allocate(Rho_last(NumLay));Rho_last=Bdens(1:NumLay)',
        '      if(any(Rho_last<=0d0)) error stop "undefined initial density"',
        '      ! Density1000 is the first original TEST value, not management data.',
        '      Bdens(1)=1000d0',
        '      call Change_MvGpars',
        '      cache_error=0d0;alias_error=0d0',
        '      do node=1,NumNod',
        '         expected25=CofGen(2,node)-CofGen(1,node)',
        '         cache_error=max(cache_error,abs(CofGen(25,node)-expected25))',
        '         alias_error=max(alias_error,abs(thetar(node)-CofGen(1,node)),abs(thetas(node)-CofGen(2,node)))',
        '      end do',
        '      alias_error=max(alias_error,maxval(abs(thetsl(1:NumLay)-ParamVG(2,1:NumLay))))',
        '      old_water=watcon(1,-100d0)',
        '      call calc_cofgen_extra(NumNod)',
        '      new_water=watcon(1,-100d0)',
        "      write(*,'(a,4(1x,es26.17))') 'TILLAGE_HYDRAULIC_WITNESS',cache_error,alias_error,old_water,new_water",
        '   end subroutine hybrid_tillage_hydraulic_cache_witness','',
    ])+'\r\n').encode('cp1252')
    assert raw.count(declaration)==raw.count(contains)==1
    result=raw.replace(declaration,declaration+added,1).replace(contains,contains+body,1)
    assert result.replace(declaration+added,declaration,1).replace(contains+body,contains,1)==raw
    return result


def driver():
    return '''program original_coupled_discovery
use MOD_tillage, only: hybrid_tillage_hydraulic_cache_witness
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
call hybrid_tillage_hydraulic_cache_witness(mode)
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
    original = (a.provider/'build/swap-selected/tillage.f90').read_bytes()
    if a.variant=='original':
        production=original
    else:
        sys.path.insert(0,str(R/'app/hybrid_water'))
        import original_tillage_water_reference as water
        production=water.reference(original)
        assert SHA(production)==water.REFERENCE_SHA
        water.source(original) # Exact structural/native namespace inverse, no old stream rebinding.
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
        sentinel_role='Original TEST density1000 cache/alias witness; not a management or field dataset', contexts=[])
    save = lambda: (a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    save()
    for opt in a.optimization:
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
        witness=[line.split() for line in child.stdout.decode().splitlines() if line.startswith('TILLAGE_HYDRAULIC_WITNESS')]
        assert len(witness)==1 and b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in child.stdout
        values=list(map(float,witness[0][1:]));assert len(values)==4
        cache_error,alias_error,old_water,new_water=values
        assert cache_error>0 and alias_error>0 and old_water!=new_water
        report['contexts'].append(dict(optimization=opt,actual_source=head,cache25_algebraic_residual=cache_error,hydraulic_alias_residual=alias_error,original_watcon_stale_cache=old_water,original_watcon_refreshed_cache=new_water,role='ORIGINAL_DEFECT_WITNESS',positive_field_or_management_qualification=False))
        (build/'BUILD.json').write_text(json.dumps(dict(actual_source=head,executable_sha256=SHA(exe.read_bytes()),commands=commands,original_linked_objects={v.name:SHA(v.read_bytes()) for v in objects if v.parent!=build}),indent=2)+'\n',encoding='utf8')
        save();print(opt,a.variant,'ACTUAL_ORIGINAL_HYDRAULIC_CACHE_ALIAS_DEFECT_RETAINED',flush=True)
    report['status']='ACTUAL_ORIGINAL_HYDRAULIC_CACHE_ALIAS_DEFECT_BOTH_OPTIMIZATIONS_NO_DYNAMIC_PERIOD';save()


if __name__=='__main__':
    main()
