"""Observe original TSPACK inner iteration; never substitutes PCHIP or a PASS."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess,time
R=Path(__file__).resolve().parents[2]
J=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
SHA=lambda b:hashlib.sha256(b).hexdigest()


def observed(original):
    text=original.decode('cp1252');insertions=[]
    for name in ['SIG0','SIG1','SIG2']:
        low=text.index('      real(8) FUNCTION '+name+' ');high=text.index('      END FUNCTION',low)
        body=text[low:high];matches=list(re.finditer(r'(?mi)^.*NIT = NIT \+ 1[^\r\n]*\r?\n',body));assert len(matches)==1
        position=low+matches[0].end()
        addition=("      if(NIT>=128.or..not.(abs(SIG)<=huge(SIG)).or..not.(abs(F)<=huge(F)))then\r\n"
          "        write(*,'(a,1x,i0,8(1x,es25.17e3))')'TSPACK_ORIGINAL_"+name+"_OBSERVER',NIT,SIG,F,X1,X2,Y1,Y2,Y1P,Y2P\r\n"
          "        flush(6)\r\n        error stop 'Original TSPACK observed inner iteration censored, not qualified'\r\n      end if\r\n")
        insertions.append((position,addition))
    result=text
    for position,addition in sorted(insertions,reverse=True):result=result[:position]+addition+result[position:]
    inverse=result
    for position,addition in insertions:assert inverse.count(addition)==1;inverse=inverse.replace(addition,'',1)
    assert inverse==text
    return result.encode('cp1252')


def main():
    p=argparse.ArgumentParser();p.add_argument('--build-O0',type=Path,required=True);p.add_argument('--build-O2',type=Path,required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    assert not a.output.exists();a.output.mkdir();original=(J/'build/swap-selected/sptabulated.f90').read_bytes()
    assert SHA(original)=='bd7c58107c866580b0a30fd4ff2fa9aa022ab9aa970e87ce6886ba99e44a94b9'
    generated=observed(original);driver=subprocess.check_output(['git','show','bd9b3b2e74e93fccb8bbcc8b06822efcd740f349:integration/nomacro-coverage01/BLOCK_G_TABLE_COMPONENT_BASELINE_DRIVER.f90'],cwd=R)
    authority=json.loads((a.inputs/'SOURCE.json').read_text());compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert SHA(compiler.read_bytes())=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
    q=dict(status='RUNNING_ORIGINAL_TSPACK_PROGRESS_OBSERVER_NOT_SCIENTIFIC_QUALIFICATION',actual_source=head,original_source_sha256=SHA(original),observed_source_sha256=SHA(generated),input_authority=authority,compiler_executions=0,model_executions=0,commands=[],observations=[])
    def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    for opt,build in [('O0',a.build_O0),('O2',a.build_O2)]:
        assert build.exists() and not list(build.iterdir());(build/'sptabulated.f90').write_bytes(generated);(build/'driver.f90').write_bytes(driver)
        flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-I.','-I'+str(J/'build/swap-obj')]
        for command in [[str(compiler),*flags,'-c','sptabulated.f90'],[str(compiler),*flags,'-c','driver.f90'],[str(compiler),'-o',str(build/'observer.exe'),'driver.o','sptabulated.o']]:
            started=time.perf_counter();child=subprocess.run(command,cwd=build,capture_output=True,timeout=45);index=str(len(q['commands']));(build/(index+'.stdout')).write_bytes(child.stdout);(build/(index+'.stderr')).write_bytes(child.stderr)
            q['commands'].append(dict(command=command,returncode=child.returncode,seconds=time.perf_counter()-started));q['compiler_executions']+=1;save();child.check_returncode()
        for name,item in authority['inputs'].items():
            path=a.inputs/name;assert SHA(path.read_bytes())==item['sha256'];started=time.perf_counter()
            try:child=subprocess.run([str(build/'observer.exe'),str(path)],cwd=build,capture_output=True,timeout=8);rc=child.returncode;out=child.stdout;err=child.stderr;censored=False
            except subprocess.TimeoutExpired as failure:rc=None;out=failure.stdout or b'';err=failure.stderr or b'';censored=True
            stem=opt+'-'+Path(name).stem;(a.output/(stem+'.stdout')).write_bytes(out);(a.output/(stem+'.stderr')).write_bytes(err)
            q['observations'].append(dict(optimization=opt,input=name,input_sha256=item['sha256'],executable_sha256=SHA((build/'observer.exe').read_bytes()),returncode=rc,censored_at8seconds=censored,seconds=time.perf_counter()-started,stdout=out.decode(errors='replace'),stderr=err.decode(errors='replace')));save()
            print(opt,name,rc,censored,out.decode(errors='replace')[-900:],flush=True)
    q['status']='ORIGINAL_TSPACK_PROGRESS_OBSERVATIONS_RETAINED_NO_COMPLETION_CLAIM';save()


if __name__=='__main__':main()
