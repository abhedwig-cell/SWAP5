"""Frozen native component proof; no full-column/campaign execution.

Reuses the existing native one-Newton component producer through bounded hooks.
Only owned frozen copies receive the new generator or test instrumentation.
"""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]

def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('test hook',a[:90],s.count(a)))
 return s.replace(a,b,1)

TEST_DECL=' integer,public,save::test_chord_work(4)=0\n logical,public,save::test_chord_bad_pivot=.false.\n'

def instrument_shared(path):
 s=path.read_text();at=s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE')
 s=s[:at]+TEST_DECL+s[at:]
 for name,i in [('BASE_REUSE',1),('J_REUSE',2),('FD_BUILD',3),('REFRESH',4)]:
  marker='! OPERATIONAL_CHORD_'+name
  # REFRESH deliberately occurs at both pivot and one-merit failure.
  s=s.replace(marker,marker+'\n    test_chord_work('+str(i)+')=test_chord_work('+str(i)+')+1')
 s=once(s,'    a(:,1:5)=chord_jraw\n','''    a(:,1:5)=chord_jraw
    ! Test-only corruption: force the ORIGINAL pivot guard then fresh-FD fallback.
    if(test_chord_bad_pivot)then
     a(:,1:5)=0;test_chord_bad_pivot=.false.
    endif
''')
 path.write_text(s,newline='\n')

def instrument_driver(path):
 s=path.read_text();s=once(s,' integer::i\n',' integer::i\n character(32)::chord_mode\n')
 s=once(s,' use mod_b2_shared_surface_energy\n',
  ' use mod_operational_b2_shared_profile,only:profile_calls,profile_ticks,profile_events\n use mod_b2_shared_surface_energy\n')
 s=once(s,' p%phase%available=.true.', ''' call get_command_argument(1,chord_mode)
 r%operational_chord_newton=trim(chord_mode)=='chord'.or.trim(chord_mode)=='fallback'
 test_chord_bad_pivot=trim(chord_mode)=='fallback'
 open(92,file='summary.dat',access='stream',form='unformatted',status='new')
 p%phase%available=.true.''')
 lines=[]
 for line in s.splitlines():
  if 'call trial_operational_ground_one_newton(' in line:
   lines.append(" r%operational_chord_newton=trim(chord_mode)=='chord'.or.trim(chord_mode)=='fallback'")
   lines.append(" test_chord_bad_pivot=trim(chord_mode)=='fallback'")
  if line.strip().startswith('r=b2_surface_request_t()'):
   lines+=[' write(*,*)"BARE_COMPONENT_END"', ' call print_operational_shared_work()',
    ' profile_calls=0;profile_ticks=0;profile_events=0;test_chord_work=0;test_probe_work=0']
  if line.strip()=='r%sw_down=1d8':
   lines+=[' write(*,*)"CHORD_POSITIVE_WORK base_reused J_reused FD_builds refreshes",test_chord_work',
           ' call print_operational_shared_work()']
  lines.append(line)
  if 'call trial_operational_ground_one_newton(' in line:
   lines+=[' if(y%produced)write(92)y%temperature,y%node_q,y%residual,y%soil_mm,y%interception_mm,y%dew_mm, &',
    '  y%transpiration_mm,y%potential_transpiration_mm,y%g,y%rn,y%h,y%le, &',
    '  ground%candidate%water%liquid,ground%candidate%water%ice,ground%candidate%water%temperature, &',
    '  canopy%phase%candidate%water%liquid,canopy%phase%candidate%water%ice,canopy%phase%candidate%water%temperature']
 s='\n'.join(lines)+'\n'
 s=once(s,'end program', ''' close(92)
 write(*,*)'CHORD_WORK base_reused J_reused FD_builds refreshes',test_chord_work
end program''')
 path.write_text(s,newline='\n')

def build_first(out,opt):
 base=load('native_component_harness',ROOT/'app/operational_b2/tests/ground_one_newton_run.py')
 original_load=base.load
 def hooked(name,path):
  m=original_load(name,path)
  if name=='shared_probe':
   original=m.patch_shared
   def patch(p):
    original(p)
    (out/'shared_before_chord.f90').write_bytes(p.read_bytes())
    target=p.parent/'quasi_newton_patch.py';shutil.copyfile(ROOT/'app/operational_b2/quasi_newton_patch.py',target)
    load('owned_chord',target).patch_shared(p);instrument_shared(p)
   m.patch_shared=patch
  if name=='profile':
   original=m.patch_shared
   def profile(p):
    original(p);instrument_driver(p.parent/'ground_one_newton_driver.f90')
   m.patch_shared=profile
  return m
 base.load=hooked
 base.run(out,opt,numerical=True,profile=True)
 # An old-algorithm baseline: only the new default-OFF request field and test
 # telemetry declarations are added to the saved pre-chord source.
 s=(out/'shared_before_chord.f90').read_text()
 s=once(s,'  logical::operational_constitutive_probes=.false.\n',
  '  logical::operational_constitutive_probes=.false.\n  logical::operational_chord_newton=.false.\n')
 at=s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE');s=s[:at]+TEST_DECL+s[at:]
 s=s[:s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE')]+\
  ' integer,public,save::test_probe_work(4)=0\n'+s[s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE'):]
 s=once(s,'   call evaluate_native_impl(r,coordinate,view,root_environment,topology,dry_branch,air_branch,transfer_geometry,probe)',
  '   test_probe_work(1)=test_probe_work(1)+1\n   call evaluate_native_impl(r,coordinate,view,root_environment,topology,dry_branch,air_branch,transfer_geometry,probe)')
 s=once(s,'   if(probe%numerical_available.and.view%status==B2_ENERGY_OK)return',
  '   if(probe%numerical_available.and.view%status==B2_ENERGY_OK)then\n    test_probe_work(2)=test_probe_work(2)+1\n    return\n   endif')
 s=once(s,'   if(base_probe%numerical_available.and.norm<1d-5)then',
  '   if(base_probe%numerical_available.and.norm<1d-5)then\n    test_probe_work(3)=test_probe_work(3)+1')
 s=once(s,'    base=full_phase_check;base_probe=operational_surface_probe_t()',
  '    test_probe_work(4)=test_probe_work(4)+1\n    base=full_phase_check;base_probe=operational_surface_probe_t()')
 baseline=out/'source/mod_b2_shared_surface_energy_original_fd.f90';baseline.write_text(s,newline='\n')
 load('owned_baseline_profile',out/'source/profile_callback_patch.py').patch_shared(baseline)
 return json.loads((out/'receipt.json').read_text())

def run_child(exe,where,mode,env):
 where.mkdir();t=time.perf_counter();cp=subprocess.run([str(exe),mode],cwd=where,env=env,capture_output=True,timeout=120)
 (where/'stdout.txt').write_bytes(cp.stdout);(where/'stderr.txt').write_bytes(cp.stderr)
 require=cp.returncode==0
 if not require:raise RuntimeError((str(where),cp.returncode,cp.stdout[-2000:],cp.stderr[-1000:]))
 lines=cp.stdout.decode().splitlines();work={}
 for line in lines:
  words=line.split()
  if words and words[0] in ('CHORD_WORK','CHORD_POSITIVE_WORK'):work[words[0]]=[int(x) for x in words[-4:]]
  if words and words[0]=='evaluate_inclusive':work.setdefault('evaluate_counts',[]).append(int(words[1]))
  if words and words[0]=='OPERATIONAL_SHARED_EVENTS':work.setdefault('newton_FD_line_counts',[]).append([int(x) for x in words[-4:]])
 return dict(returncode=cp.returncode,seconds=time.perf_counter()-t,
   physical_sha256=sha(where/'physical.dat'),summary_sha256=sha(where/'summary.dat'),work=work)

def run(out0,out2,proof):
 if proof.exists():raise ValueError('new protected proof root required')
 proof.mkdir();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 # Existing harness creates a NEW child, never overwrites a previous image.
 name='candidate-'+proof.name
 r0=build_first(out0/name,'O0');first=out0/name
 second=out2/name;second.mkdir();shutil.copytree(first/'source',second/'source')
 report={'scope':'NATIVE_COMPONENT_ONLY_NOT_FULL_COLUMN','generator_sha256':sha(ROOT/'app/operational_b2/quasi_newton_patch.py'),
         'source_sha256':{p.name:sha(p) for p in (first/'source').glob('*.f90')},'results':{}}
 for opt,root in [('O0',first),('O2',second)]:
  command=[a.replace(str(first),str(root)) for a in r0['command']]
  command=[('-'+opt) if a in ('-O0','-O2') else a for a in command]
  if opt=='O2':
   cp=subprocess.run(command,cwd=root,env=env,capture_output=True,text=True,timeout=240)
   (root/'compile.txt').write_text(cp.stdout+cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr)
  baseline=root/'baseline';baseline.mkdir()
  base_command=[a.replace('mod_b2_shared_surface_energy.f90','mod_b2_shared_surface_energy_original_fd.f90') for a in command]
  base_command[-1]=str(baseline/'ground_original.exe')
  cp=subprocess.run(base_command,cwd=baseline,env=env,capture_output=True,text=True,timeout=240)
  (baseline/'compile.txt').write_text(cp.stdout+cp.stderr)
  if cp.returncode:raise RuntimeError(cp.stderr)
  controls={}
  controls['original_fd']=run_child(baseline/'ground_original.exe',proof/(opt+'-original'),'reference',env)
  for mode in ('reference','chord','fallback'):controls[mode]=run_child(root/'ground.exe',proof/(opt+'-'+mode),mode,env)
  if controls['original_fd']['physical_sha256']!=controls['reference']['physical_sha256']:
   raise RuntimeError('default-OFF changed original physical words')
  if controls['chord']['work']['CHORD_WORK'][1]==0:raise RuntimeError('chord reuse unexercised')
  if controls['fallback']['work']['CHORD_WORK'][3]==0:raise RuntimeError('fresh FD fallback unexercised')
  report['results'][opt]=controls
 (proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('allocated_O0','allocated_O2','new_protected_proof'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(run(a.allocated_O0,a.allocated_O2,a.new_protected_proof),indent=2))
