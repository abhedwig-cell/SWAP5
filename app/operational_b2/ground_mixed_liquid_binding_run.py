"""Boundary-only activation proof; unchanged native helper objects are reused."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,shutil,subprocess
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);a=ap.parse_args();assert not any(a.out.iterdir())
 app=Path(__file__).parent;repo=app.parents[1];work=a.out.parent
 oldref='962711c3218';oldproof=work/'hels-inverse-ground-chart-component/refinement/RECEIPT.json'
 old=json.loads(oldproof.read_text());assert old['status']=='PASS'
 newsrc=a.out/'current_generator.py';shutil.copyfile(app/'ground_mixed_liquid_seed_patch.py',newsrc)
 oldsrc=a.out/'old_generator.py';oldsrc.write_bytes(subprocess.check_output(['git','show',oldref+':app/operational_b2/ground_mixed_liquid_seed_patch.py'],cwd=repo))
 new=load(newsrc,'new_binding');prior=load(oldsrc,'old_binding')
 donor=work/'operational-b2-scalar-target-rwu-endpoint-O2/gnu/source/mod_b2_shared_surface_energy.f90'
 for name,mod in [('old',prior),('new',new)]:
  p=a.out/(name+'-shared.f90');shutil.copyfile(donor,p);mod.patch_shared(p)
 assert sha(a.out/'old-shared.f90')==sha(a.out/'new-shared.f90'),'helper production postimage changed'
 boundary=a.out/'boundary.f90';boundary.write_bytes(subprocess.check_output(['git','show','1b989b1bd212bede7d975d8871df5d8fdbd0a1ea:app/operational_b2/mod_operational_b2_boundary.f90'],cwd=repo));new.patch_boundary(boundary)
 s=boundary.read_text();i=s.index('  current=r\n');j=s.index('  ! ONLY numerical chart metadata',i);fragment=s[i:j]
 assert fragment.count('operational_ground_mixed_liquid_retry=')==1
 bind=''' subroutine bind_scope(r,current,operational_actual_ports_ready,proposal_context)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_request_t),intent(out)::current
  logical,intent(in)::operational_actual_ports_ready
  logical,optional,intent(in)::proposal_context
  logical::actual_context
  actual_context=.true.
  if(present(proposal_context))actual_context=.not.proposal_context
'''+fragment+'''  current%operational_actual_ground_ports=actual_context.and.operational_actual_ports_ready
 end subroutine
 subroutine scope_controls(r)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_request_t)::q
  call bind_scope(r,q,.false.)
  if(.not.q%operational_ground_mixed_liquid_retry.or.q%operational_actual_ground_ports)error stop 'INITIAL absent'
  call bind_scope(r,q,.false.,.false.)
  if(.not.q%operational_ground_mixed_liquid_retry.or.q%operational_actual_ground_ports)error stop 'INITIAL explicit'
  call bind_scope(r,q,.true.)
  if(q%operational_ground_mixed_liquid_retry.or..not.q%operational_actual_ground_ports)error stop 'ACTUAL absent'
  call bind_scope(r,q,.true.,.false.)
  if(q%operational_ground_mixed_liquid_retry.or..not.q%operational_actual_ground_ports)error stop 'ACTUAL explicit'
  call bind_scope(r,q,.true.,.true.)
  if(.not.q%operational_ground_mixed_liquid_retry.or.q%operational_actual_ground_ports)error stop 'NEXT ready'
  call bind_scope(r,q,.false.,.true.)
  if(.not.q%operational_ground_mixed_liquid_retry.or.q%operational_actual_ground_ports)error stop 'NEXT unready'
  print *,'INITIAL_NEXT_ACTUAL_LITERAL_BINDING_PASS'
 end subroutine
'''
 driver=(app/'ground_mixed_liquid_seed_driver.f90').read_text()
 driver=driver.replace(' call solve(r,reference)',' call scope_controls(r)\n call solve(r,reference)',1)
 assert driver.count(' r%operational_ground_mixed_liquid_retry=.true.')==1
 driver=driver.replace(' r%operational_ground_mixed_liquid_retry=.true.',' call bind_scope(r,trial,.false.);r=trial',1)
 driver=driver.replace(' again=y\n call solve(r,y)',' again=y\n call bind_scope(r,trial,.true.,.true.);r=trial\n call solve(r,y)',1)
 driver=driver.replace(' trial=r;trial%operational_actual_ground_ports=.true.',' call bind_scope(r,trial,.true.)',1)
 anchor=' trial=r;trial%hydraulic%ponding_depth=.1d0'
 driver=driver.replace(anchor," trial=r;trial%operational_observed_vapor_mm=[0d0,0d0]\n call solve(trial,y)\n if(y%produced.or.test_liquid_children/=2)error stop 'observed pair guard bypass'\n"+anchor,1)
 driver=driver.replace('contains\n','contains\n'+bind,1);dp=a.out/'binding-native.f90';dp.write_text(driver,newline='\n')
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SWAP_OPERATIONAL_TRACE='0',SWAP_OPERATIONAL_FAILURE_TRACE='0');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'BOUNDARY_BINDING_ONLY_NO_FIELD_GO','old_component_receipt':str(oldproof),'old_component_receipt_sha256':sha(oldproof),'old_generator_commit':oldref,'old_generator_sha256':sha(oldsrc),'generator_sha256':sha(newsrc),'runner_sha256':sha(__file__),'generated_shared_unchanged':True,'generated_shared_sha256':sha(a.out/'new-shared.f90'),'binding_fragment':fragment,'generated_boundary_sha256':sha(boundary),'driver_sha256':sha(dp),'runs':{}}
 for opt in ['O0','O2']:
  native=work/'hels-inverse-ground-chart-build'/(opt+'-final');objects=sorted(native.glob('*.o'));assert len(objects)==53
  hashes={p.name:sha(p) for p in objects};out=a.out/opt;out.mkdir();exe=out/'binding.exe'
  cmd=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(native),str(dp),*[str(p) for p in objects],'-o',str(exe)]
  cp=subprocess.run(cmd,cwd=out,env=env,capture_output=True,timeout=90);(out/'link.stderr').write_bytes(cp.stderr);assert cp.returncode==0,cp.stderr.decode()
  cp=subprocess.run([str(exe)],cwd=out,env=env,capture_output=True,timeout=90);(out/'component.stdout').write_bytes(cp.stdout);(out/'component.stderr').write_bytes(cp.stderr);assert cp.returncode==0,cp.stdout.decode()+cp.stderr.decode()
  normal={}
  for name in ['normal','normal-on']:
   cp=subprocess.run([str(native/(name+'-final.exe'))],cwd=out,env=env,capture_output=True,timeout=60);assert cp.returncode==0,cp.stderr.decode();normal[name]=sha(out/'physical.dat');assert normal[name]==old['variants'][opt][name]['physical_sha256']
  assert hashes=={p.name:sha(p) for p in objects}
  report['runs'][opt]={'all53_native_objects_unchanged':hashes,'component_stdout_sha256':sha(out/'component.stdout'),'exe_sha256':sha(exe),'normal_8888_sha256':normal,'stdout':cp.stdout.decode()[-150:]}
 assert report['runs']['O0']['component_stdout_sha256']==report['runs']['O2']['component_stdout_sha256']
 report['status']='PASS';report['actual_field_GO']=False
 (a.out/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS',sha(a.out/'RECEIPT.json'))
if __name__=='__main__':main()
