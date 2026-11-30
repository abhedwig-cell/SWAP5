"""Actual original TSPACK workspace separation, minimum bounds and table controls."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,subprocess,time
R=Path(__file__).resolve().parents[2];J=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
SHA=lambda b:hashlib.sha256(b).hexdigest()


def patch(name,original):
    path=R/('reference/swap-4.3.1/patches/'+name+'/source.py')
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m.source(original)


def main():
    p=argparse.ArgumentParser()
    for name in ['build-O0','build-O2','prior-O0','prior-O2','inputs','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    assert not a.output.exists();a.output.mkdir();original=(J/'build/swap-selected/sptabulated.f90').read_bytes()
    preimage=patch('NOMACRO-TSPACK-OPTIONAL-COSH-01',original);corrected=patch('NOMACRO-TSPACK-WORKSPACE-01',preimage)
    q=dict(status='RUNNING_ORIGINAL_TSPACK_DISJOINT_WORKSPACE_COMPONENT',actual_source=head,original_source_sha256=SHA(original),optional_corrected_sha256=SHA(preimage),workspace_corrected_sha256=SHA(corrected),original_table_values_changed=False,tolerances_changed=False,model_executions=0,commands=[],contexts=[])
    def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    save();authority=json.loads((a.inputs/'SOURCE.json').read_text());compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert SHA(compiler.read_bytes())=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
    for opt,build,prior in [('O0',a.build_O0,a.prior_O0),('O2',a.build_O2,a.prior_O2)]:
        assert build.exists() and not list(build.iterdir());public=b'   public :: SNHCSH ! explicit component visibility only\r\n';anchor=b'\r\nmodule TSPACK\r\nimplicit none\r\n'
        assert corrected.count(anchor)==1;(build/'sptabulated.f90').write_bytes(corrected.replace(anchor,anchor+public,1))
        assert (prior/'sptabulated.f90').read_bytes().replace(public,b'',1)==preimage
        (build/'math.o').write_bytes((prior/'math.o').read_bytes());(build/'math.f90').write_bytes((prior/'math.f90').read_bytes())
        driver=(prior/'preprocess.f90').read_text();driver=driver.replace('  implicit none','  use TSPACK, only: TSPBI\n  use iso_fortran_env, only: int64\n  implicit none',1)
        driver=driver.replace('only: IER, WK2, ICFLG','only: IER, WK2, ICFLG, NCD, IENDC, IENDC_K, PER, B, BMAX')
        driver=driver.replace('  integer :: i, n, ios, flag','  integer :: i, n, ios, flag, min_lwk, min_end, min_ier\n  real(8) :: prior_d(matab), prior_sigma(matab), scratch(7*matab)')
        end='    flush(6)\n  end do';assert driver.count(end)==1
        added='''    prior_d=d; prior_sigma=sigma
    min_lwk=2*(n-1)
    min_end=IENDC_K
    if(flag==1)min_end=IENDC
    d=0d0; sigma=0d0
    if(flag==1)d(n)=1d-7
    call TSPBI(n,x,y,NCD,min_end,PER,B,BMAX,min_lwk,scratch(1:min_lwk),d,sigma,ICFLG,min_ier)
    if(min_ier<0)error stop 'Minimum workspace refused'
    if(any(transfer(d(1:n),[(0_int64,i=1,n)])/=transfer(prior_d(1:n),[(0_int64,i=1,n)]))) &
      error stop 'Minimum workspace changed derivative bytes'
    if(any(transfer(sigma(1:n-1),[(0_int64,i=1,n-1)])/=transfer(prior_sigma(1:n-1),[(0_int64,i=1,n-1)]))) &
      error stop 'Minimum workspace changed tension bytes'
    write(*,'(a,3(1x,i0),2(1x,es25.17e3))')'MINIMUM_WORKSPACE_EXACT',flag,min_lwk,min_ier,scratch(1:2)
'''
        driver=driver.replace(end,added+end,1);(build/'preprocess.f90').write_text(driver)
        flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-I.','-I'+str(J/'build/swap-obj')]
        for command in [[compiler,*flags,'-c','sptabulated.f90'],[compiler,*flags,'-c','preprocess.f90'],[compiler,'-o',build/'preprocess.exe','preprocess.o','sptabulated.o'],[compiler,'-o',build/'math.exe','math.o','sptabulated.o']]:
            command=list(map(str,command));start=time.perf_counter();child=subprocess.run(command,cwd=build,capture_output=True,timeout=45);tag=str(len(q['commands']));(build/(tag+'.stdout')).write_bytes(child.stdout);(build/(tag+'.stderr')).write_bytes(child.stderr);q['commands'].append(dict(command=command,returncode=child.returncode,seconds=time.perf_counter()-start));save();child.check_returncode()
        for mode in ['full','positive','negative']:
            child=subprocess.run([str(build/'math.exe'),mode],cwd=build,capture_output=True,timeout=5);assert child.returncode==0 and child.stdout==(prior/(mode+'.stdout')).read_bytes()
            (build/(mode+'.stdout')).write_bytes(child.stdout);(build/(mode+'.stderr')).write_bytes(child.stderr)
        observations=[]
        for name,v in authority['inputs'].items():
            path=a.inputs/name;assert SHA(path.read_bytes())==v['sha256'];start=time.perf_counter();child=subprocess.run([str(build/'preprocess.exe'),str(path)],cwd=build,capture_output=True,timeout=8)
            (build/(name+'.stdout')).write_bytes(child.stdout);(build/(name+'.stderr')).write_bytes(child.stderr)
            item=dict(input=name,returncode=child.returncode,seconds=time.perf_counter()-start,input_sha256=v['sha256'],stdout_sha256=SHA(child.stdout));observations.append(item);q['contexts'].append(dict(optimization=opt,**item));save();child.check_returncode()
            rows=[line for line in child.stdout.decode().splitlines() if line.startswith(('ACTUAL_CONVERGENCE','MINIMUM_WORKSPACE'))];assert len(rows)==4
            item['convergence_rows']=rows;assert sum(line.startswith('MINIMUM_WORKSPACE_EXACT') for line in rows)==2
            print(opt,name,*rows,sep='\n',flush=True)
        q['contexts'][-1]['original_hyperbolic_full_and_optional_bytes_unchanged']=True;save()
    q['status']='ORIGINAL_DEFAULT_TABLE_DISJOINT_WORKSPACE_AND_MINIMUM_BOUNDS_COMPONENT_PASS_NOT_FULL_PHYSICAL_QUALIFICATION';save()


if __name__=='__main__':main()
