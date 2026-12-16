"""Bounded native component tests for a previous-produced numerical J hint."""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]

def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('previous test hook',a[:90],s.count(a)))
 return s.replace(a,b,1)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

EXTRA=''' ! Independent numerical-hint controls, with genuine current-request solves.
 if(.not.again%operational_jacobian_available)error stop 'previous J not published after FULL'
 hint_origin=again
 do previous_case=1,6
  r%seconds=450;r%sw_down=420
  again=hint_origin;test_previous_work=0;test_probe_work=0;test_chord_work=0
  select case(previous_case)
  case(2)
   again%operational_jacobian_available=.false.
  case(3)
   again%operational_jacobian(1,1)=ieee_value(0d0,ieee_quiet_nan)
  case(4)
   again%operational_jacobian_key(1)=999
  case(5)
   again%operational_jacobian=0
  case(6)
   again%operational_jacobian=-again%operational_jacobian
  end select
  call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info,previous_surface=again)
  if(.not.ok.or..not.y%produced)error stop 'previous J current native solve refused'
  if(.not.ground%ledger%admissible.or..not.canopy%phase%ledger%admissible)error stop 'previous J E13'
  if(test_probe_work(3)==0.or.test_probe_work(3)/=test_probe_work(4))error stop 'previous J FULL missing'
  if(previous_case==1.and.test_previous_work(1)==0)error stop 'changed dt forcing hint unexercised'
  if(previous_case==4.and.test_previous_work(2)==0)error stop 'changed key hint not rejected'
  if(previous_case==5.and.test_previous_work(3)==0)error stop 'bad prior J not pivot-refreshed'
  if(previous_case==6.and.test_previous_work(4)==0)error stop 'prior J merit miss not refreshed'
  if(previous_case==2.or.previous_case==3)then
   if(test_previous_work(1)/=0)error stop 'missing/nonfinite J used'
  endif
  print *, 'PREVIOUS_CASE',previous_case,test_previous_work,test_chord_work,test_probe_work
  if(r%seconds/=450.or.r%sw_down/=420.or.c%water%liquid/=.1d0.or.c%water%temperature/=17) &
   error stop 'previous hint mutated current request/origin'
 enddo
 r%seconds=900;r%sw_down=400;again=hint_origin
'''

def instrument_shared(p):
 s=p.read_text();at=s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE')
 s=s[:at]+' integer,public,save::test_previous_work(4)=0\n'+s[at:]
 for name,i in [('ACCEPT',1),('REJECT',2)]:
  marker='! OPERATIONAL_PREVIOUS_J_'+name
  s=once(s,marker,marker+'\n     test_previous_work('+str(i)+')=test_previous_work('+str(i)+')+1')
 s=once(s,'    if(abs(pivot)<1d-12)then\n     if(chord_try)then\n',
  '    if(abs(pivot)<1d-12)then\n     if(chord_try)then\n      test_previous_work(3)=test_previous_work(3)+1\n')
 s=once(s,'   if(chord_try.and..not.chord_line_ok)then\n',
  '   if(chord_try.and..not.chord_line_ok)then\n    test_previous_work(4)=test_previous_work(4)+1\n')
 p.write_text(s,newline='\n')

def instrument_driver(p,phase1):
 phase1(p);s=p.read_text()
 s=once(s,' use iso_fortran_env,only:real64\n',' use iso_fortran_env,only:real64\n use ieee_arithmetic,only:ieee_value,ieee_quiet_nan\n')
 s=once(s,' type(b2_surface_result_t)::y,again\n',' type(b2_surface_result_t)::y,again,hint_origin\n')
 s=once(s,' integer::i\n',' integer::i,previous_case\n')
 s=s.replace(" r%operational_chord_newton=trim(chord_mode)=='chord'.or.trim(chord_mode)=='fallback'",
 " r%operational_chord_newton=.true.\n r%operational_previous_jacobian=trim(chord_mode)=='previous'")
 # Existing default controls are literal; only the enabled test adds new calls.
 s=once(s,' ! An unavailable hint is rejected as a numerical hint and enters the exact\n',
 " if(trim(chord_mode)=='previous')then\n"+EXTRA+" endif\n ! An unavailable hint is rejected as a numerical hint and enters the exact\n")
 p.write_text(s,newline='\n')

def build(out):
 q=load('phase1',ROOT/'app/operational_b2/tests/quasi_newton_run.py')
 oldload=q.load;olddriver=q.instrument_driver
 def hooked(name,path):
  m=oldload(name,path)
  if name=='owned_chord':
   old=m.patch_shared
   def patch(p):
    old(p);target=p.parent/'previous_jacobian_patch.py';shutil.copyfile(ROOT/'app/operational_b2/previous_jacobian_patch.py',target)
    load('previous_generator',target).patch_shared(p);instrument_shared(p)
   m.patch_shared=patch
  return m
 q.load=hooked;q.instrument_driver=lambda p:instrument_driver(p,olddriver)
 return q.build_first(out,'O0')

def run(o0,o2,proof):
 if proof.exists():raise ValueError('new protected proof root required')
 proof.mkdir();first=o0/('previous-'+proof.name);second=o2/('previous-'+proof.name)
 receipt=build(first);second.mkdir();shutil.copytree(first/'source',second/'source')
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'NATIVE_COMPONENT_ONLY_NOT_FULL_COLUMN','generator_sha256':sha(ROOT/'app/operational_b2/previous_jacobian_patch.py'),
  'sources':{p.name:sha(p) for p in (first/'source').glob('*.f90')},'results':{}}
 for opt,where in [('O0',first),('O2',second)]:
  command=[a.replace(str(first),str(where)) for a in receipt['command']]
  command=[('-'+opt) if a in ('-O0','-O2') else a for a in command]
  if opt=='O2':
   cp=subprocess.run(command,cwd=where,env=env,capture_output=True,timeout=240)
   (where/'compile.txt').write_bytes(cp.stdout+cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr[-4000:])
  report['results'][opt]={}
  for mode in ('reference','previous'):
   target=proof/(opt+'-'+mode);target.mkdir();start=time.perf_counter()
   cp=subprocess.run([str(where/'ground.exe'),mode],cwd=target,env=env,capture_output=True,timeout=120)
   (target/'stdout.txt').write_bytes(cp.stdout);(target/'stderr.txt').write_bytes(cp.stderr)
   if cp.returncode:raise RuntimeError((str(target),cp.returncode,cp.stdout[-2500:],cp.stderr[-1500:]))
   report['results'][opt][mode]={'seconds':time.perf_counter()-start,'physical_sha256':sha(target/'physical.dat'),
    'summary_sha256':sha(target/'summary.dat'),'cases':[x.strip() for x in cp.stdout.decode().splitlines() if 'PREVIOUS_CASE' in x]}
 (proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('allocated_O0','allocated_O2','new_protected_proof'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(run(a.allocated_O0,a.allocated_O2,a.new_protected_proof),indent=2))
