"""Model2-only texture read and active-layer ratio domain component controls.

Run the real original Grassgrowth initialization. Technical model selectors,
memory canaries and explicit invalid-domain controls never form management data.
No active event or dynamic model task executes. Other original process equations,
the corrected hydraulic reference and original weighted branch remain unchanged.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys, time

R = Path(__file__).resolve().parents[2]
SHA = lambda b: hashlib.sha256(b).hexdigest()
ORIGINAL = '731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'


def diagnostic(raw, expected=ORIGINAL):
    assert SHA(raw)==expected
    declaration=b'   public :: DoTillage\r\n';contains=b'   contains\r\n'
    added=b'   public :: hybrid_tillage_texture_component_witness\r\n'
    body=('\r\n'.join([
      '   subroutine hybrid_tillage_texture_component_witness(mode)',
      '      use MOD_arrays, only: iun_min2,iun_max2',
      '      use MOD_swap_base, only: unit_err,swhea,swcalt',
      '      use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan',
      '      integer,intent(in)::mode',
      '      integer::u,getun2,model,j,old_heat,old_calc',
      '      real(8)::original_silt(NumLay),original_clay(NumLay)',
      '      logical::checks(7)',
      '      if(mode/=1.or.NumLay<2)error stop "component dimensions"',
      '      original_silt=psilt(1:NumLay);original_clay=pclay(1:NumLay)',
      '      if(any(original_clay<=0d0))error stop "authentic initial positive clay required"',
      '      old_heat=swhea;old_calc=swcalt;swhea=0;swcalt=1',
      '      u=getun2(iun_min2,iun_max2,2)',
      '      call RDinit(u,unit_err,swpfilnam)',
      '      MaxNumSoilHo=NumLay',
      '      do model=1,3',
      '         i_n_model=model',
      '         psilt(1:NumLay)=-12345d0;pclay(1:NumLay)=-67890d0',
      '         call Read_Tillage_Model2_Texture',
      "         write(*,'(a,1x,i0,*(1x,es26.17))')'TILLAGE_TEXTURE_CONTEXT',model,psilt(1:NumLay),pclay(1:NumLay)",
      '         if(.not.Tillage_Model2_Texture_Ready())error stop "valid model profile refused"',
      '      end do',
      '      i_n_model=2;call Read_Tillage_Model2_Texture',
      '      checks(1)=Tillage_Model2_Texture_Ready()',
      '      pclay(1)=0d0;checks(2)=Tillage_Model2_Texture_Ready();pclay(1)=original_clay(1)',
      '      psilt(1)=ieee_value(0d0,ieee_quiet_nan);checks(3)=Tillage_Model2_Texture_Ready();psilt(1)=original_silt(1)',
      '      pclay(1)=1.1d0;checks(4)=Tillage_Model2_Texture_Ready();pclay(1)=original_clay(1)',
      '      MaxNumSoilHo=1;pclay(NumLay)=0d0;checks(5)=Tillage_Model2_Texture_Ready()',
      '      MaxNumSoilHo=NumLay;pclay(1)=0d0',
      '      i_n_model=1;checks(6)=Tillage_Model2_Texture_Ready()',
      '      i_n_model=3;checks(7)=Tillage_Model2_Texture_Ready()',
      "      write(*,'(a,*(1x,i0))')'TILLAGE_TEXTURE_DOMAIN',(merge(1,0,checks(j)),j=1,7)",
      "      write(*,'(a,*(1x,es26.17))')'TILLAGE_TEXTURE_AUTHENTIC',original_silt,original_clay",
      '      psilt(1:NumLay)=original_silt;pclay(1:NumLay)=original_clay',
      '      swhea=old_heat;swcalt=old_calc;close(u)',
      '   end subroutine hybrid_tillage_texture_component_witness','',
    ])+'\r\n').encode('cp1252')
    assert raw.count(declaration)==raw.count(contains)==1
    result=raw.replace(declaration,declaration+added,1).replace(contains,contains+body,1)
    assert result.replace(declaration+added,declaration,1).replace(contains+body,contains,1)==raw
    return result


def driver():
    return '''program original_coupled_discovery
use MOD_tillage, only: hybrid_tillage_texture_component_witness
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
call hybrid_tillage_texture_component_witness(mode)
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
    p.add_argument('--variant', choices=('texture-reference',), default='texture-reference')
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
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import original_tillage_texture_reference as texture
    production=texture.reference(original)
    texture.source(original) # Exact namespace/source inverse, never an old native rebind.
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
        sentinel_role='Model selectors and invalid-domain controls; no management dataset', contexts=[])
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
        lines=child.stdout.decode().splitlines()
        rows=lambda prefix:[list(map(float,v.split()[1:])) for v in lines if v.startswith(prefix+' ')]
        authentic,=rows('TILLAGE_TEXTURE_AUTHENTIC');assert len(authentic)==10
        contexts=rows('TILLAGE_TEXTURE_CONTEXT');assert len(contexts)==3
        for row in contexts:
            model=int(row[0]);values=row[1:];assert len(values)==10
            if model==2:assert values==authentic
            else:assert model in [1,3] and values==[-12345]*5+[-67890]*5
        domain,=rows('TILLAGE_TEXTURE_DOMAIN');assert domain==[1,0,0,0,1,1,1]
        assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in child.stdout
        report['contexts'].append(dict(optimization=opt,actual_source=head,authentic_silt=authentic[:5],authentic_clay=authentic[5:],model_reader_contexts=contexts,domain_checks=domain,role='MODEL2_ONLY_AUTHENTIC_TEXTURE_READ_AND_ACTIVE_LAYER_DOMAIN_COMPONENT',unused_models_do_not_require_texture=True,untouched_deep_zero_clay_not_refused=True,active_management_or_field_qualification=False))
        (build/'BUILD.json').write_text(json.dumps(dict(actual_source=head,executable_sha256=SHA(exe.read_bytes()),commands=commands,original_linked_objects={v.name:SHA(v.read_bytes()) for v in objects if v.parent!=build}),indent=2)+'\n',encoding='utf8')
        save();print(opt,a.variant,'ACTUAL_MODEL2_TEXTURE_READER_AND_DOMAIN_COMPONENT_RETAINED',flush=True)
    report['status']='ACTUAL_MODEL2_TEXTURE_READER_AND_DOMAIN_COMPONENT_BOTH_OPTIMIZATIONS_NO_DYNAMIC_PERIOD';save()


if __name__=='__main__':
    main()
