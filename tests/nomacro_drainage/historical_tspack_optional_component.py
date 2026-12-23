"""Direct original TSPACK API, optional-output and unchanged table controls."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,importlib.util,json,math,shutil,struct,subprocess,time
R=Path(__file__).resolve().parents[2];J=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
SHA=lambda b:hashlib.sha256(b).hexdigest()
POINTS=[-20.,-1.,-.5001,-.5,-.1,-.001,-1e-8,0.,1e-8,.001,.1,.189894240496395278,.5,.5001,1.,20.]


def math_driver():
    values=','.join(format(x,'.17e').replace('e','d') for x in POINTS)
    return '''program optional_component
use TSPACK, only: SNHCSH
use iso_fortran_env, only: int64
implicit none
real(8)::points('''+str(len(POINTS))+''')=['''+values+'''],x,sm,cm,cmm,cm2,cm3
integer::i
character(len=20)::mode
call get_command_argument(1,mode)
if(trim(mode)=='negative')then
  call SNHCSH(-1d0,coshm=cm)
  write(*,'(a,1x,z16.16)')'NEGATIVE_OPTIONAL',transfer(cm,0_int64)
  stop
end if
do i=1,size(points)
  x=points(i)
  call SNHCSH(x,sm,cm,cmm)
  write(*,'(a,4(1x,z16.16))')'FULL',transfer(x,0_int64),transfer(sm,0_int64),transfer(cm,0_int64),transfer(cmm,0_int64)
  if(trim(mode)=='full')cycle
  if(x<0d0)cycle
  call SNHCSH(x,sm,cm2)
  call SNHCSH(x,coshm=cm3)
  write(*,'(a,3(1x,z16.16))')'OPTIONAL',transfer(x,0_int64),transfer(cm2,0_int64),transfer(cm3,0_int64)
end do
end program
'''


def decode(raw):
    return [tuple(struct.unpack('>d',bytes.fromhex(v))[0] for v in line.split()[1:]) for line in raw.decode().splitlines() if line.startswith('FULL ')]


def main():
    p=argparse.ArgumentParser();p.add_argument('--build-O0',type=Path,required=True);p.add_argument('--build-O2',type=Path,required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--reference-work',type=Path,default=J);p.add_argument('--optimization',choices=['O0','O2']);a=p.parse_args();reference=a.reference_work
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    assert not a.output.exists();a.output.mkdir();patch=R/'reference/swap-4.3.1/patches/NOMACRO-TSPACK-OPTIONAL-COSH-01/source.py'
    spec=importlib.util.spec_from_file_location('explicit_proposed_tspack_optional_correction',patch);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    original=(reference/'build/swap-selected/sptabulated.f90').read_bytes();corrected=mod.source(original)
    source=subprocess.check_output(['git','show','bd9b3b2e74e93fccb8bbcc8b06822efcd740f349:integration/nomacro-coverage01/BLOCK_G_TABLE_COMPONENT_BASELINE_DRIVER.f90'],cwd=R).decode()
    source=source.replace('  use doTSPACK, only: IER','  use doTSPACK, only: IER, WK2, ICFLG')
    anchor="    write(*,*)'AFTER_ORIGINAL_PREPROCESS',flag,IER";assert source.count(anchor)==1
    source=source.replace(anchor,anchor+"\n    write(*,'(a,1x,i0,2(1x,es25.17e3),*(1x,i0))')'ACTUAL_CONVERGENCE',flag,WK2(1:2),ICFLG(1:n-1)\n    do i=1,n\n      write(*,'(a,2(1x,i0),4(1x,es25.17e3))')'ACTUAL_COEFFICIENT',flag,i,x(i),y(i),d(i),sigma(i)\n    end do")
    compiler=Path(shutil.which('gfortran'));prepared=json.loads((reference/'PREPARED.json').read_text());assert SHA(compiler.read_bytes())==prepared['toolchain']['gfortran']['sha256']
    authority=json.loads((a.inputs/'SOURCE.json').read_text());q=dict(status='RUNNING_DIRECT_ORIGINAL_OPTIONAL_COMPONENT_NOT_SCIENTIFIC_ADMISSION',actual_source=head,source_original_sha256=SHA(original),source_corrected_sha256=SHA(corrected),test_only_visibility_export='SNHCSH is originally private; one PUBLIC declaration exposes the same unchanged routine to the real component driver. No copied physical formula or replacement procedure.',model_executions=0,commands=[],contexts=[])
    def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    for opt,build in [('O0',a.build_O0),('O2',a.build_O2)]:
        if a.optimization and a.optimization!=opt:continue
        assert build.exists() and not list(build.iterdir());results={}
        for mode,raw in [('original',original),('corrected',corrected)]:
            ending=b'\r\n' if b'\r\n' in raw else b'\n'
            anchor=ending+b'module TSPACK'+ending+b'implicit none'+ending;assert raw.count(anchor)==1
            export=b'   public :: SNHCSH ! explicit component visibility only'+ending
            exposed=raw.replace(anchor,anchor+export,1)
            assert exposed.replace(export,b'',1)==raw
            b=build/mode;b.mkdir();(b/'sptabulated.f90').write_bytes(exposed);(b/'math.f90').write_text(math_driver());(b/'preprocess.f90').write_text(source)
            flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-I.','-I'+str(reference/'build/swap-obj')]
            for cmd in [[compiler,*flags,'-c','sptabulated.f90'],[compiler,*flags,'-c','math.f90'],[compiler,*flags,'-c','preprocess.f90'],[compiler,'-o',b/'math.exe','math.o','sptabulated.o'],[compiler,'-o',b/'preprocess.exe','preprocess.o','sptabulated.o']]:
                cmd=list(map(str,cmd));start=time.perf_counter();child=subprocess.run(cmd,cwd=b,capture_output=True,timeout=45);tag=str(len(q['commands']));(b/(tag+'.stdout')).write_bytes(child.stdout);(b/(tag+'.stderr')).write_bytes(child.stderr);q['commands'].append(dict(command=cmd,returncode=child.returncode,seconds=time.perf_counter()-start));save();child.check_returncode()
            results[mode]={}
            for route in ['full','positive','negative']:
                child=subprocess.run([str(b/'math.exe'),route],cwd=b,capture_output=True,timeout=5);results[mode][route]=child
                (b/(route+'.stdout')).write_bytes(child.stdout);(b/(route+'.stderr')).write_bytes(child.stderr)
                if mode=='corrected' or route!='negative':assert child.returncode==0
            if mode=='original':assert results[mode]['negative'].returncode!=0
            for name,v in authority['inputs'].items():
                if mode=='original' and name=='topsoil_sand_b2.csv':continue # prior unchanged censor retained, not repeated
                inp=a.inputs/name;assert SHA(inp.read_bytes())==v['sha256'];start=time.perf_counter()
                try:child=subprocess.run([str(b/'preprocess.exe'),str(inp)],cwd=b,capture_output=True,timeout=8);rc=child.returncode;out=child.stdout;err=child.stderr
                except subprocess.TimeoutExpired as failure:rc=None;out=failure.stdout or b'';err=failure.stderr or b''
                (b/(name+'.stdout')).write_bytes(out);(b/(name+'.stderr')).write_bytes(err)
                results[mode][name]=dict(returncode=rc,seconds=time.perf_counter()-start,stdout_sha256=SHA(out));print(opt,mode,name,rc,out.decode(errors='replace')[:180],flush=True)
        assert results['original']['full'].stdout==results['corrected']['full'].stdout
        max_error=0.
        for x,sm,cm,cmm in decode(results['corrected']['full'].stdout):
            with localcontext() as context:
                context.prec=100;z=Decimal.from_float(x);ep=z.exp();en=(-z).exp();expected=((ep-en)/2-z,(ep+en)/2-1,(ep+en)/2-1-z*z/2)
                for got,want in zip((sm,cm,cmm),expected):
                    error=abs(Decimal.from_float(got)-want);relative=float(error/abs(want)) if want else float(error);max_error=max(max_error,relative)
                    assert math.isfinite(got) and relative<=8e-15,(x,got,str(want),relative)
        full={line.split()[1]:line.split()[3] for line in results['corrected']['positive'].stdout.decode().splitlines() if line.startswith('FULL ')}
        assert results['corrected']['negative'].stdout.decode().split()[-1]==full['BFF0000000000000']
        original_wrong=[]
        for mode in ['original','corrected']:
            for line in results[mode]['positive'].stdout.decode().splitlines():
                if not line.startswith('OPTIONAL '):continue
                _,x,cm2,cm3=line.split()
                if mode=='corrected':assert cm2==cm3==full[x]
                elif cm2!=full[x] or cm3!=full[x]:original_wrong.append(x)
        assert original_wrong
        clean={mode:{key:value for key,value in values.items() if isinstance(value,dict)} for mode,values in results.items()}
        q['contexts'].append(dict(optimization=opt,exact_original_four_output_bytes_preserved=True,corrected_optional_matches_full_bits=True,original_optional_wrong_arguments=original_wrong,original_negative_optional_returncode=results['original']['negative'].returncode,corrected_negative_optional_returncode=results['corrected']['negative'].returncode,maximum_independent_decimal100_relative_error=max_error,preprocess=clean,physical_table_values_changed=False));save();print(opt,'OPTIONAL_OUTPUT_COMPONENT_PASS',max_error,flush=True)
    q['status']='ORIGINAL_OPTIONAL_OUTPUT_DEFECT_CORRECTION_COMPONENT_PASS_DEFAULT_TABLE_OBSERVATIONS_NOT_YET_FULL_QUALIFICATION';save()


if __name__=='__main__':main()
