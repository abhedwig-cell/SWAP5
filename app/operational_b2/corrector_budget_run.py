"""Generated native control binding and real-trace work policy, no field run."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
import corrector_budget_patch as patch

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

MOCK_HEADER=''' subroutine generated_step(prior,er,ew,current,next_only,ports,feedback,clock_value,dt_value,repeat,failed,accepted)
  integer,intent(in)::prior
  real(real64),intent(in)::er,ew,clock_value,dt_value
  logical,intent(in)::current,next_only,ports,feedback
  logical,intent(out)::repeat,failed,accepted
  ! Producer-provenance booleans only. These stand-ins contain NO physical
  ! stocks, fluxes or ledgers; no native result is fabricated or admitted.
  type provenance_t
   logical::produced=.true.
   integer::status=0,marker=1
  end type
  type ports_t
   logical::observed=.true.,native_water_admitted=.true.
   real(real64)::seconds=0,qtop_mm=0,runoff_mm=0,reva_mm=0,epd_mm=0,native_liquid_input_mm=0
   real(real64)::phase_source_applied_mm=0,pond_begin_cm=0,pond_end_cm=0,soil_donor_c=0
  end type
  type projection_t
   real(real64)::free_liquid_mm=0,retained_liquid_mm=0,native_alias_error_mm=0
  end type
  type(provenance_t)::fresh,operational_result,r,operational_request
  type(ports_t)::operational_actual_ports
  type(projection_t)::operational_pond_projection
  real(real64),parameter::PE_MASS_LIMIT=1d-12
  integer,parameter::B2_ENERGY_OK=0
  real(real64)::dt,operational_clock,error_root,error_water,operational_pond_input_error,operational_pond_vapor_error
  real(real64)::operational_pond_source_error,operational_pond_view_error
  integer::operational_correctors,corrector_calls
  logical::available,operational_pond_native_match,operational_next_proposal_only,operational_pending
  logical::operational_actual_ports_ready,budget_current,budget_ports,budget_feedback,budget_continue
  failed=.false.;accepted=.false.;repeat=.false.;operational_pending=.false.
  operational_correctors=prior;corrector_calls=0;operational_clock=clock_value;dt=dt_value
  available=.true.;fresh%produced=current;fresh%marker=2
  error_root=er;error_water=ew;operational_pond_native_match=feedback;operational_next_proposal_only=next_only
  operational_actual_ports_ready=ports;operational_actual_ports%seconds=dt*86400d0
  operational_pond_input_error=0;operational_pond_vapor_error=0
  operational_pond_source_error=0;operational_pond_view_error=0
'''
MOCK_END='''  accepted=.not.repeat.and..not.failed
  if(repeat.and..not.operational_pending)error stop 'repeat without pending'
  if(failed.and.operational_result%marker/=1)error stop 'refused work published candidate'
 end subroutine
'''

def traces(work):
 result={}
 for cell,clock in [('bratislava_4840_2807',14896799.999999791),('kalmthout_3912_3140',15328799.999999791)]:
  case=work/'operational-b2-phase-rwu-ground-seed-six-controls'/cell/'ON';rows=[];next_flag=False
  for line in (case/'stdout.txt').open():
   if 'OPERATIONAL_SAME_S0_UNADMITTED_NEXT_BOUNDARY' in line:next_flag=True
   if 'OPERATIONAL_B2_PREDICT_CORRECT' in line:
    words=line.split();c=float(words[1]);row={'count':int(words[2]),'root':float(words[3]),'water':float(words[4]),'next':next_flag};next_flag=False
    if c==clock:rows.append(row)
   if rows and 'OPERATIONAL_POND_FEEDBACK' in line:
    words=line.split();rows[-1]['feedback']=words[-1]=='T' and all(abs(float(z))<=1e-12 for z in words[-5:-1])
  assert len(rows)==8 and [r['count'] for r in rows]==list(range(1,9))
  assert all(r['feedback'] and not r['next'] for r in rows[-2:])
  result[cell]={'clock':clock,'rows':rows,'stdout_sha256':sha(case/'stdout.txt')}
 # Source553 actual failure: check7 was NEXT; check8 is first matched CURRENT.
 case=work/'operational-b2-current-seed-adaptive-budget-six-controls'/'bratislava_4840_2807'/'ON'
 clock=15091199.999999791;rows=[];next_flag=False;selected=False
 for line in (case/'stdout.txt').open():
  if 'OPERATIONAL_SAME_S0_UNADMITTED_NEXT_BOUNDARY' in line:next_flag=True
  if 'OPERATIONAL_B2_PREDICT_CORRECT' in line:
   w=line.split();selected=float(w[1])==clock
   if selected:rows.append(dict(count=int(w[2]),root=float(w[3]),water=float(w[4]),next=next_flag))
   next_flag=False
  if selected and rows and 'OPERATIONAL_POND_FEEDBACK' in line:
   w=line.split();rows[-1]['feedback']=w[-1]=='T' and all(abs(float(z))<=1e-12 for z in w[-5:-1])
 assert len(rows)==8 and rows[6]['next'] and not rows[6]['feedback']
 assert not rows[7]['next'] and rows[7]['feedback']
 result['bratislava_553_bootstrap']={'clock':clock,'rows':rows,'stdout_sha256':sha(case/'stdout.txt')}
 return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--base',required=True,type=Path);ap.add_argument('--allocated',required=True,type=Path);ap.add_argument('--proof',required=True,type=Path)
 a=ap.parse_args();a.proof.mkdir(exist_ok=True);app=Path(__file__).resolve().parent;b=json.loads((a.base/'BUILD_OPERATIONAL.json').read_text())
 actual=traces(a.base.parent);commands={}
 for c in b['commands']:
  if '-c'in c and Path(c[c.index('-c')+1]).name.lower() in ['timecontrol.f90','native_dispatch.f90']:
   commands[Path(c[c.index('-c')+1]).name.lower()]=c
 objects=[Path(s.strip('"')) for s in (a.base/'link_objects.rsp').read_text().splitlines() if s.strip()]
 retained=[p for p in objects if p.name.lower() not in ['timecontrol.o','native_dispatch.o','swap_main.o']]
 retained_sha={str(p):sha(p) for p in retained};env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'NUMERICAL_WORK_CONTROL_ONLY_NO_PHYSICS_OR_FIELD_RUN','source_ref':b['source_ref'],'actual_trace_inputs':actual,
  'sources':{n:sha(app/n) for n in ['corrector_budget_patch.py','corrector_budget_run.py','corrector_budget_driver.f90','mod_operational_b2_corrector_budget.f90']},'runs':{}}
 for opt in ['O0','O2']:
  d=a.allocated/opt;d.mkdir(exist_ok=True);src=d/'source';src.mkdir(exist_ok=True)
  for n,c in commands.items():shutil.copyfile(Path(c[c.index('-c')+1]),src/n)
  shutil.copyfile(app/'mod_operational_b2_corrector_budget.f90',src/'mod_operational_b2_corrector_budget.f90')
  # DefaultFalse is literal source identity, not merely numerically similar.
  defaults={n:sha(src/n) for n in commands};patch.patch_dispatch(src/'native_dispatch.f90');patch.patch_timecontrol(src/'timecontrol.f90')
  assert defaults=={n:sha(src/n) for n in commands}
  compiler=b['compiler'];flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-I',str(d),'-I',str(a.base/'gnu'),'-J',str(d)]
  def run(cmd,label,mode='0'):
   child=dict(env,SWAP_OPERATIONAL_B2=mode)
   cp=subprocess.run(cmd,cwd=d,env=child,capture_output=True,timeout=180)
   (d/(label+'.stdout')).write_bytes(cp.stdout);(d/(label+'.stderr')).write_bytes(cp.stderr)
   if cp.returncode:raise RuntimeError((label,cp.returncode,cp.stdout[-1700:],cp.stderr[-2200:]))
  run([compiler,*flags,'-c',str(src/'mod_operational_b2_corrector_budget.f90')],'budget-compile')
  def native_compile(n):
   c=list(commands[n]);c[c.index('-O2')]='-'+opt;c[c.index('-c')+1]=str(src/n);c[c.index('-o')+1]=str(d/(Path(n).stem+'.o'));c[c.index('-J')+1]=str(d);c[1:1]=['-I',str(d)]
   run(c,n+'-compile')
  native_compile('timecontrol.f90');native_compile('native_dispatch.f90')
  patch.patch_dispatch(src/'native_dispatch.f90',enabled=True);patch.patch_timecontrol(src/'timecontrol.f90',enabled=True)
  dispatch=(src/'native_dispatch.f90').read_text();start=dispatch.index(' if(max(error_root,error_water)<=1d-8.');end=dispatch.index('\nend subroutine',start)
  body=dispatch[start:end]
  # Test-only refusal recording and success flag; decision/assignments remain
  # the literal generated production sequence, with no numerical formulas.
  body=body.replace("  error stop 'operationalB2 bounded native corrector did not converge'","  failed=.true.;return")
  body=body.replace('  operational_result=fresh;operational_request=r','  accepted=.true.\n  operational_result=fresh;operational_request=r',1)
  generated=MOCK_HEADER+body+'\n'+MOCK_END
  blocks=[]
  for name,t in actual.items():
   roots=','.join(repr(x['root'])+'d0' for x in t['rows']);waters=','.join(repr(x['water'])+'d0' for x in t['rows'])
   # Python exponent literals need Fortran D exponents, not e-5d0.
   roots=roots.replace('e','d').replace('d0d0','d0');waters=waters.replace('e','d').replace('d0d0','d0')
   roots=','.join(format(x['root'],'.17e').replace('e','d') for x in t['rows']);waters=','.join(format(x['water'],'.17e').replace('e','d') for x in t['rows'])
   current=','.join('.false.' if x['next'] else '.true.' for x in t['rows']);feedback=','.join('.true.' if x['feedback'] else '.false.' for x in t['rows'])
   blocks.append(f''' block
 real(real64),parameter::rr(8)=[{roots}],ww(8)=[{waters}]
 logical,parameter::cc(8)=[{current}],ff(8)=[{feedback}]
 integer::ii
 call reset_corrector_budget(.true.,100d0,.04d0)
 do ii=1,8
 call generated_step(ii-1,rr(ii),ww(ii),cc(ii),.not.cc(ii),.true.,ff(ii),100d0,.04d0,repeat_test,failed_test,accepted_test)
 if(.not.repeat_test.or.failed_test.or.accepted_test)error stop 'real trace work eligibility'
 enddo
 print *, 'REAL_TRACE_EXTENDS_AT8 {name}',rr(8),ww(8)
 end block''')
  driver=src/'driver.f90';driver.write_text((app/'corrector_budget_driver.f90').read_text().replace(' ! REAL_TRACE_TESTS','\n'.join(blocks)).replace(' ! GENERATED_STEP_SUBROUTINE',generated))
  rsp=d/'retained.rsp';rsp.write_text('\n'.join('"'+p.as_posix()+'"' for p in retained)+'\n')
  def link(name):run([compiler,*flags,str(driver),str(d/'mod_operational_b2_corrector_budget.o'),str(d/'timecontrol.o'),str(d/'native_dispatch.o'),'@'+str(rsp),'-o',str(d/(name+'.exe'))],name+'-link')
  link('reference');run([str(d/'reference.exe'),'OFF'],'reference-off');off=sha(d/'off.dat')
  native_compile('timecontrol.f90');native_compile('native_dispatch.f90');link('candidate')
  run([str(d/'candidate.exe'),'OFF'],'candidate-off');assert off==sha(d/'off.dat')
  run([str(d/'candidate.exe')],'candidate-chain',mode='1')
  assert retained_sha=={str(p):sha(p) for p in retained}
  report['runs'][opt]={'default_source_byteexact':True,'native_OFF_byteexact':True,'native_OFF_sha256':off,
   'stdout':(d/'candidate-chain.stdout').read_text(),'stdout_sha256':sha(d/'candidate-chain.stdout'),
   'generated_driver_sha256':sha(driver),'generated_native_sha256':{n:sha(src/n) for n in commands},
   'retained_objects_unchanged':len(retained)}
  (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 report['status']='PASS';report['actual_field_GO']=False
 (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'PASS','receipt':str(a.proof/'RECEIPT.json')}))
if __name__=='__main__':main()
