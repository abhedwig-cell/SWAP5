"""Neutral bounded observer of the first censored current-strict day."""
import argparse,json,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H


def source(raw):
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    additions=[('   real(8)::hybrid_snow_trial_guard\n','   integer,save::entry_count115=0,reject_count115=0\n'),
      ('!  reset some variables at the start of a new day\n', '''   if(t1900>=37264d0)then
      entry_count115=entry_count115+1
      write(*,'(a,i0,8(1x,es25.16e3))')'CURRENT115_ENTRY ',entry_count115,t1900,dt,pondm1,pond,q0,qtop,epd,reva
      call flush(6)
      if(entry_count115>64)error stop 'CURRENT115 bounded diagnostic entry censor'
   endif
'''),
      ('!  Convergence could not been reached\n', '''   if(t1900>=37264d0)then
      reject_count115=reject_count115+1
      write(*,'(a,3(1x,i0),2(1x,l1),10(1x,es25.16e3))')'CURRENT115_REJECT',reject_count115,numbit,NN,ftoph,fldtmin, &
       t1900,dt,budget_total,projected_water_residual(),hybrid_snow_soil_trial_residual(qbot),pondm1,pond,q0,qtop,maxval(abs(F(1:NN)))
      if(NN+1/=numnod.or.swbotb/=9)error stop 'CURRENT115 unexpected paired boundary diagnostic domain'
      write(*,'(a,9(1x,es25.16e3))')'CURRENT115_BOTTOM',t1900,dt,dt*sum(F(1:NN)), &
       (theta(NN+1)-thetm1(NN+1))*dz(NN+1),-dt*kmean(NN+1)*hgrad(NN+1),dt*qbot, &
       projected_water_residual(),theta(NN+1),h(NN+1)
      call flush(6)
      if(reject_count115>=12)error stop 'CURRENT115 bounded diagnostic rejection censor'
   endif
''')]
    body=raw;edits=[]
    for anchor,extra in additions:
        a=anchor.encode().replace(b'\n',nl);b=extra.encode().replace(b'\n',nl)
        assert body.count(a)==1
        body=body.replace(a,a+b,1);edits.append((a,b))
    inv=body
    for a,b in reversed(edits):assert inv.count(a+b)==1;inv=inv.replace(a+b,a,1)
    assert inv==raw
    return body,dict(parent_sha256=H(raw),generated_sha256=H(body),complete_observer_inverse_exact=True,
      insertions=[dict(anchor=a.decode(),addition=b.decode()) for a,b in edits],
      source_clock_observation_threshold=37264,entry_censor=65,rejection_censor=12,
      original_numeric_statements_changed=False,diagnostic_not_completion=True)


def observe(work,build,raw):
    assert not git('status','--porcelain')
    resume=(raw/'DAY9_OBSERVATION115.json').exists()
    if not resume:assert not list(build.iterdir()) and not list(raw.iterdir())
    parent=work/'science115-current-strict-seed-O2-v5';pr=work/'science115-current-strict-candidate-raw-v5'
    prior=json.loads((pr/'CURRENT_OBSERVATION115.json').read_bytes())
    assert prior['commands'][-1]['censored'] and prior['day_return_count']==8
    for name,sha in prior['actual_prelink_object_sha256'].items():assert H(Path(name).read_bytes())==sha
    body,inverse=source((parent/'headcalc.f90').read_bytes());(build/'headcalc.f90').write_bytes(body)
    q=dict(status='BEFORE_NEUTRAL_CURRENT_DAY9_OBSERVATION',actual_source=git('rev-parse','HEAD').decode().strip(),
      parent_report_sha256=H((pr/'CURRENT_OBSERVATION115.json').read_bytes()),observer_inverse=inverse,commands=[],
      production_default_selected=False,scientific_qualification=False,excluded_pair_actual_selections=0)
    if resume:
        resumed=json.loads((raw/'DAY9_OBSERVATION115.json').read_bytes())
        assert resumed['observer_inverse']==inverse and len(resumed['commands'])==1
        assert resumed['commands'][0]['returncode']==1
        resumed['actual_resume_source']=q['actual_source']
        resumed['operational_compile_refusal']='Original SDK module include preceded current generated modules; no link/model started. Current modules must precede original SDK.'
        resumed['operational_resume_refusal']='A diagnostic-report local variable shadowed the parent report before any resumed child; corrected without numerical changes.'
        q=resumed
    def save():(raw/'DAY9_OBSERVATION115.json').write_text(json.dumps(q,indent=2)+'\n')
    def command(argv,cwd,timeout,stdin=None):
        row=dict(argv=list(map(str,argv)),status='BEFORE_CHILD');q['commands'].append(row);save();start=time.perf_counter()
        try:
            p=subprocess.run(row['argv'],cwd=cwd,input=stdin,capture_output=True,timeout=timeout)
            out,err,rc,censored=p.stdout,p.stderr,p.returncode,False
        except subprocess.TimeoutExpired as e:out,err,rc,censored=e.stdout or b'',e.stderr or b'',None,True
        prefix=str(len(q['commands']))
        for suffix,data in [('stdout',out),('stderr',err)]:
            (raw/(prefix+'.'+suffix)).write_bytes(data);row[suffix]=dict(path=prefix+'.'+suffix,sha256=H(data),bytes=len(data))
        row.update(status='CHILD_CENSORED' if censored else 'CHILD_RETURNED',returncode=rc,censored=censored,seconds=time.perf_counter()-start);save();return rc,out,err
    flags=prior['parent_source_preflight']['compile_command_prefix'];compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe')
    q['compiler_sha256']=H(compiler.read_bytes());save()
    rc,_,_=command([compiler,'-I',parent,*flags[1:],'-c','headcalc.f90'],build,45);assert rc==0
    objects=[build/'headcalc.o' if Path(n).name=='headcalc.o' else Path(n) for n in prior['actual_prelink_object_sha256']]
    q['actual_prelink_object_sha256']={str(p):H(p.read_bytes()) for p in objects};save()
    lib=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider/build/ttutil-obj/libttutil.a');assert H(lib.read_bytes())==prior['ttutil_sha256']
    exe=build/'current-day9-observer115.exe';rc,_,_=command([compiler,'-o',exe,*objects,lib],build,45);assert rc==0
    case=raw/'original-case';case.mkdir()
    for p in (work/'science115-retained-input-cache-v1/case').rglob('*'):
        if p.is_file():dest=case/p.relative_to(work/'science115-retained-input-cache-v1/case');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
    stdin=(pr/'MODEL_STDIN115.txt').read_bytes();(raw/'MODEL_STDIN115.txt').write_bytes(stdin)
    q['executable_sha256']=H(exe.read_bytes());save()
    rc,out,err=command([exe,'./swap.swp'],case,30,stdin)
    q.update(status='BOUNDED_CURRENT_DAY9_OBSERVATION_RETAINED_NOT_SCIENCE_PASS',returncode=rc,
      day_returns=out.count(b'HYBRID_DAY_RETURN '),entries=out.count(b'CURRENT115_ENTRY '),rejections=out.count(b'CURRENT115_REJECT'))
    save();return q


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);a=p.parse_args();q=observe(a.work,a.build,a.raw)
    print(json.dumps({k:q[k] for k in ['status','returncode','day_returns','entries','rejections']}))
