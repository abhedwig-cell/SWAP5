"""Original/factored/prepared native 19-energy/11-water word proof."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('full observer test anchor',a[:90],s.count(a)))
 return s.replace(a,b,1)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

DECL='''
#ifdef PREPARED_FULL
 type(phase_energy13_full_observer_t)::observer,missing
 type(phase_energy13_request_t)::snapshot,bad
 type(phase_energy13_result_t)::admission
 real(real128)::value,expected,exterior,expected_exterior
 integer::st,reference_status,k,l
#endif
 integer::u,before_calls
'''
API_TEST='''
#ifdef PREPARED_FULL
 snapshot=c%current%phase%caloric
 call prepare_phase_energy13_full_observer(snapshot,observer,st,admission)
 if(st/=PE_OK.or..not.admission%admissible)error stop 'FULL factory refused actual native ledger'
 call observe_exterior_phase_energy13(snapshot,expected_exterior,reference_status)
 if(reference_status/=PE_OK)error stop 'public exterior'
 do k=1,3
  do l=1,3
   donor=snapshot%t1(1)
   if(l==2)donor=snapshot%source_t(k,1)
   if(l==3)donor=snapshot%boundary_t(k,1)
   call observe_specific_enthalpy_phase_energy13(snapshot,k,donor,.true.,expected,reference_status)
   call observe_full_specific_enthalpy_phase_energy13(observer,k,donor,.true.,value,st)
   if(st/=reference_status.or.any(transfer(value,[0_8,0_8])/=transfer(expected,[0_8,0_8]))) &
    error stop 'FULL prepared h words'
  enddo
 enddo
 ! Actual source request is now corrupted; prepared snapshot must stay immutable.
 bad=snapshot;snapshot%cp=2*snapshot%cp;snapshot%heat=snapshot%heat+1;snapshot%m1=snapshot%m1+1
 call observe_full_exterior_phase_energy13(observer,exterior,st)
 if(st/=PE_OK.or.any(transfer(exterior,[0_8,0_8])/=transfer(expected_exterior,[0_8,0_8]))) &
  error stop 'FULL snapshot/exterior changed'
 call prepare_phase_energy13_full_observer(snapshot,missing,st)
 if(st==PE_OK)error stop 'invalid variable ledger admitted'
 call observe_full_exterior_phase_energy13(missing,exterior,st)
 if(st==PE_OK)error stop 'failed factory kept previous handle'
 call observe_full_specific_enthalpy_phase_energy13(missing,1,0d0,.true.,value,st)
 if(st==PE_OK)error stop 'missing FULL handle'
 snapshot=bad
 call observe_full_specific_enthalpy_phase_energy13(observer,0,0d0,.true.,value,st)
 if(st==PE_OK)error stop 'bad full index'
 call observe_full_specific_enthalpy_phase_energy13(observer,1,snapshot%tmax+1,.true.,value,st)
 if(st==PE_OK)error stop 'bad full domain'
 call observe_full_specific_enthalpy_phase_energy13(observer,1,0d0,.false.,value,st)
 if(st==PE_OK)error stop 'unknown temperature'
 call observe_full_specific_enthalpy_phase_energy13(observer,1,ieee_value(0d0,ieee_quiet_nan),.true.,value,st)
 if(st==PE_OK)error stop 'NaN full query'
 bad=snapshot;bad%properties_available=.false.
 call prepare_phase_energy13_full_observer(bad,missing,st)
 if(st==PE_OK)error stop 'unavailable full properties'
 bad=snapshot;bad%heat(1)=ieee_value(0d0,ieee_quiet_nan)
 call prepare_phase_energy13_full_observer(bad,missing,st)
 if(st==PE_OK)error stop 'NaN full ledger'
 if(any(snapshot%source_in>0))then
  bad=snapshot;bad%source_t_known=.false.
  call prepare_phase_energy13_full_observer(bad,missing,st)
  if(st==PE_OK)error stop 'unknown actual source donor admitted'
 endif
#endif
'''

def driver(s):
 s=once(s,' use mod_b2_canopy_demand_comparison\n',' use mod_b2_canopy_demand_comparison\n use mod_phase_energy13\n')
 s=once(s,' real(real64)::old,new,cap,q,lo,hi,rain,snow\n',' real(real64)::old,new,cap,q,lo,hi,rain,snow,donor,dry,dryice,node\n'+DECL)
 s=once(s,' do i=1,5\n'," open(newunit=u,file='channels.dat',access='stream',form='unformatted',status='new')\n do i=1,7\n")
 s=once(s,'  base=b2_phase_pool_state_t();rain=0;snow=0;q=0;cap=.2d0\n',
 '  base=b2_phase_pool_state_t();rain=0;snow=0;q=0;cap=.2d0;dry=0;dryice=0;node=22.433029340221683d0\n')
 s=once(s,'  case(5)\n   base%water%liquid=.1d0;base%water%temperature=15;old=.001d0;new=old\n', '''  case(5)
   base%water%liquid=.1d0;base%water%temperature=15;old=.001d0;new=old
  case(6)
   ! Retained genuine cold-canopy request from canopy_quadrature_actual_driver.
   base%water%ice=1.4177706960162831d-2;base%water%temperature=-1.4309057399453229d0
   cap=.2424d0;old=-3.7738845488332028d-3;new=old;dry=-3.7245331294092918d-3
   q=-685.82919431051755d0;node=4.1306999476389467d-2
   call trial_b2_canopy_signed_interval(base%water%ice,0d0,old,dry,cap,a)
   dryice=a%dry_condensation_mm
  case(7)
   base%water%liquid=1d-310;base%water%temperature=17;old=.001d0;new=old
''')
 # Feed actual native dry material only for the retained cold request.
 s=s.replace('22.433029340221683d0,old,new,q,c,0d0,0d0,0d0,0d0)',
  'node,old,new,q,c,dry,0d0,dryice,-.66540894654327232d0)')
 s=s.replace('22.433029340221683d0,new,q,direct,0d0,0d0,0d0,0d0)',
  'node,new,q,direct,dry,0d0,dryice,-.66540894654327232d0)')
 s=s.replace('22.433029340221683d0,old,new,q,again,0d0,0d0,0d0,0d0)',
  'node,old,new,q,again,dry,0d0,dryice,-.66540894654327232d0)')
 s=once(s,'  before=base\n','  before=base;before_calls=test_full_e13_calls\n')
 s=once(s,"  if(.not.c%comparison_valid)error stop 'native comparison failed'\n",'''  if(.not.c%comparison_valid)error stop 'native comparison failed'
  print *, 'COMPARISON_FULL_E13_CALLS',i,test_full_e13_calls-before_calls
  write(u)c%water_mm,c%water_difference_mm,c%energy_j_m2,c%energy_difference_j_m2,c%mean_wet_fraction
'''+API_TEST)
 s=once(s," print *,'CANOPY_DEMAND_COMPARISON=PASS'\n"," close(u)\n print *,'CANOPY_DEMAND_COMPARISON=PASS'\n")
 return s

def run(o0,o2,proof):
 if proof.exists():raise ValueError('new protected proof root required')
 proof.mkdir();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 deps=load('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 sources,_=deps.strict_closure(ROOT,['tests/b2-native/canopy_comparison_driver.f90'])
 original_bytes={p:p.read_bytes() for p in sources}
 generator_bytes={n:(ROOT/f'app/operational_b2/{n}.py').read_bytes() for n in ('caloric_observer_patch','full_ledger_observer_patch')}
 report={'scope':'NATIVE_FULL_LEDGER_OBSERVER_COMPONENT_NOT_FIELD_PERFORMANCE',
  'original_sources':{p.relative_to(ROOT).as_posix():hashlib.sha256(v).hexdigest() for p,v in original_bytes.items()},
  'generators':{n:hashlib.sha256(v).hexdigest() for n,v in generator_bytes.items()},'runs':{}}
 for opt,allocated in [('O0',o0),('O2',o2)]:
  report['runs'][opt]={}
  for variant in ('canonical','original','factored','prepared'):
   folder=allocated/('full-observer-'+proof.name+'-'+variant);folder.mkdir();src=folder/'source';src.mkdir()
   for p in sources:(src/p.name).write_bytes(original_bytes[p])
   energy=src/'mod_phase_energy13.f90';comparison=src/'mod_b2_canopy_demand_comparison.f90'
   for name in ('caloric_observer_patch','full_ledger_observer_patch'):
    (src/(name+'.py')).write_bytes(generator_bytes[name])
   if variant!='canonical':
    caloric=load('material',src/'caloric_observer_patch.py');caloric.patch_energy(energy)
   if variant in ('factored','prepared'):
    patch=load('full_observer',src/'full_ledger_observer_patch.py');patch.patch_energy(energy)
    if variant=='prepared':patch.patch_comparator(comparison)
   s=energy.read_text();s=once(s,'\ncontains\n','\n  integer,public,save::test_full_e13_calls=0\ncontains\n')
   s=once(s,'    out=phase_energy13_result_t()\n','    test_full_e13_calls=test_full_e13_calls+1\n    out=phase_energy13_result_t()\n')
   energy.write_text(s,newline='\n')
   d=src/'canopy_comparison_driver.f90';d.write_text(driver(d.read_text()),newline='\n')
   flags=['-DPREPARED_FULL'] if variant in ('factored','prepared') else []
   exe=folder/'test.exe';cmd=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-cpp',*flags,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(src/p.name) for p in sources],'-o',str(exe)]
   start=time.perf_counter();cp=subprocess.run(cmd,cwd=folder,env=env,capture_output=True,timeout=180)
   (folder/'compile.txt').write_bytes(cp.stdout+cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr[-4000:])
   target=proof/(opt+'-'+variant);target.mkdir();cp=subprocess.run([str(exe)],cwd=target,env=env,capture_output=True,timeout=60)
   (target/'stdout.txt').write_bytes(cp.stdout);(target/'stderr.txt').write_bytes(cp.stderr)
   if cp.returncode:raise RuntimeError((str(target),cp.returncode,cp.stdout[-3000:],cp.stderr[-2000:]))
   calls=[list(map(int,l.split()[1:])) for l in cp.stdout.decode().splitlines() if 'COMPARISON_FULL_E13_CALLS' in l]
   report['runs'][opt][variant]={'channels_sha256':sha(target/'channels.dat'),'bytes':(target/'channels.dat').stat().st_size,'compile_and_run_s':time.perf_counter()-start,'comparison_full_e13_calls':calls,'exe_sha256':sha(exe),'compiled_sources':{p.name:sha(p) for p in src.glob('*.f90')}}
  if len({v['channels_sha256'] for v in report['runs'][opt].values()})!=1:raise RuntimeError('19/11 channels changed')
  original=report['runs'][opt]['original']['comparison_full_e13_calls'];prepared=report['runs'][opt]['prepared']['comparison_full_e13_calls']
  if any(a[1]-b[1]!=24 for a,b in zip(original,prepared)):raise RuntimeError('expected 24 fewer FULL evaluations per two-ledger comparator')
 (proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('allocated_O0','allocated_O2','new_protected_proof'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(run(a.allocated_O0,a.allocated_O2,a.new_protected_proof),indent=2))
