"""Frozen phase2 pre/post zero-work metadata proof; no field continuation."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('carry test hook',a[:90],s.count(a)))
 return s.replace(a,b,1)
def load(p):
 s=importlib.util.spec_from_file_location('carry',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

TRACE='''
 if(trim(chord_mode)=='previous')then
  print *, 'CARRY_ZERO_WORK',y%iterations,y%operational_jacobian_available, &
   test_chord_work(3)-carry_fd_before,test_probe_work(3)-carry_full_before
  if(y%iterations/=1.or.test_chord_work(3)/=carry_fd_before)error stop 'not a zero-work same-request solve'
  if(test_probe_work(3)<=carry_full_before)error stop 'zero-work FULL missing'
  if(.not.again%operational_jacobian_available)error stop 'input hint unavailable'
  if(trim(carry_expect)=='yes')then
   if(.not.y%operational_jacobian_available)error stop 'zero-work hint lost'
   if(any(transfer(y%operational_jacobian,[0_8],25)/=transfer(again%operational_jacobian,[0_8],25)).or. &
    any(y%operational_jacobian_key/=again%operational_jacobian_key))error stop 'zero-work raw hint changed'
  else
   if(y%operational_jacobian_available)error stop 'old phase2 metadata-loss counterexample absent'
  endif
 endif
'''

def run(donor0,donor2,out0,out2,proof):
 if proof.exists():raise ValueError('new protected proof root required')
 proof.mkdir();old=json.loads((donor0/'receipt.json').read_text())
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'COMPONENT_METADATA_CONTINUITY_ONLY','generator_sha256':sha(ROOT/'app/operational_b2/previous_jacobian_carry_patch.py'),'runs':{}}
 for opt,donor,out in [('O0',donor0,out0),('O2',donor2,out2)]:
  folder=out/('carry-'+proof.name);folder.mkdir();src=folder/'source';shutil.copytree(donor/'source',src)
  generator=src/'previous_jacobian_carry_patch.py';shutil.copyfile(ROOT/'app/operational_b2/previous_jacobian_carry_patch.py',generator)
  driver=src/'ground_one_newton_driver.f90';s=driver.read_text()
  s=once(s,' character(32)::chord_mode\n',' character(32)::chord_mode,carry_expect\n integer::carry_fd_before,carry_full_before\n')
  s=once(s,' call get_command_argument(1,chord_mode)\n',' call get_command_argument(1,chord_mode)\n call get_command_argument(2,carry_expect)\n')
  anchor=" if(.not.ok.or.any(y%temperature/=again%temperature))error stop 'coupled repeat'\n"
  s=once(s,anchor,anchor+' carry_fd_before=test_chord_work(3);carry_full_before=test_probe_work(3)\n')
  anchor=" if(.not.ground%ledger%admissible.or..not.canopy%phase%ledger%admissible)error stop 'hint native E13'\n"
  s=once(s,anchor,anchor+TRACE);driver.write_text(s,newline='\n')
  command=[a.replace(str(donor0),str(folder)) for a in old['command']]
  command=[('-'+opt) if a in ('-O0','-O2') else a for a in command];command[0]='C:/msys64/ucrt64/bin/gfortran.exe'
  # Native public types are unchanged: compile owner objects once per opt,
  # preserve the old Shared object, then replace ONLY its numerical body.
  obj=folder/'objects';obj.mkdir();compile_cmd=command[:-2]+['-c']
  start=time.perf_counter();cp=subprocess.run(compile_cmd,cwd=obj,env=env,capture_output=True,timeout=240)
  (folder/'compile.txt').write_bytes(cp.stdout+cp.stderr)
  if cp.returncode:raise RuntimeError(cp.stderr[-4000:])
  report['runs'][opt]={'source_sha256_before':{p.name:sha(p) for p in src.glob('*.f90')},'variants':{}}
  for variant in ('before','carry'):
   if variant=='carry':
    shutil.copyfile(obj/'mod_b2_shared_surface_energy.o',folder/'original_shared.o')
    load(generator).patch_shared(src/'mod_b2_shared_surface_energy.f90')
    flags=[a for a in command[1:] if a.startswith('-') and a!='-o']
    cp=subprocess.run([command[0],*flags,'-c',str(src/'mod_b2_shared_surface_energy.f90')],cwd=obj,env=env,capture_output=True,timeout=180)
    (folder/'carry_compile.txt').write_bytes(cp.stdout+cp.stderr)
    if cp.returncode:raise RuntimeError(cp.stderr[-4000:])
   exe=folder/(variant+'.exe');link=[command[0],*[str(p) for p in sorted(obj.glob('*.o'))],'-o',str(exe)]
   cp=subprocess.run(link,cwd=obj,env=env,capture_output=True,timeout=60)
   if cp.returncode:raise RuntimeError(cp.stderr[-4000:])
   report['runs'][opt]['variants'][variant]={'exe_sha256':sha(exe),'runs':{}}
   for mode in ('reference','previous'):
    target=proof/(opt+'-'+variant+'-'+mode);target.mkdir()
    cp=subprocess.run([str(exe),mode,'yes' if variant=='carry' else 'no'],cwd=target,env=env,capture_output=True,timeout=120)
    (target/'stdout.txt').write_bytes(cp.stdout);(target/'stderr.txt').write_bytes(cp.stderr)
    if cp.returncode:raise RuntimeError((str(target),cp.returncode,cp.stdout[-2500:],cp.stderr[-1800:]))
    trace=[l.strip() for l in cp.stdout.decode().splitlines() if 'CARRY_ZERO_WORK' in l]
    report['runs'][opt]['variants'][variant]['runs'][mode]={'physical_sha256':sha(target/'physical.dat'),'summary_sha256':sha(target/'summary.dat'),'trace':trace}
  for mode in ('reference','previous'):
   values=[report['runs'][opt]['variants'][v]['runs'][mode]['physical_sha256'] for v in ('before','carry')]
   if values[0]!=values[1]:raise RuntimeError(('metadata-only carry changed physical words',opt,mode))
  report['runs'][opt]['compile_run_s']=time.perf_counter()-start
  report['runs'][opt]['source_sha256_after']={p.name:sha(p) for p in src.glob('*.f90')}
 (proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('frozen_phase2_O0','frozen_phase2_O2','allocated_O0','allocated_O2','new_protected_proof'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(run(a.frozen_phase2_O0,a.frozen_phase2_O2,a.allocated_O0,a.allocated_O2,a.new_protected_proof),indent=2))
