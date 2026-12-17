"""ONE frozen05 IO-only Bare first-day observer and exact accepted-prefix check."""
import argparse,hashlib,json,os,re,shutil,subprocess,time
from pathlib import Path
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def once(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a));return s.replace(a,b,1)


def scope(s,name,entry,slot):
 match=re.search(r'^\s*(?:recursive\s+)?subroutine '+name+r'\(',s,re.M|re.I);assert match,name
 i=s.index(entry,match.start())
 assert '\n end subroutine' not in s[match.start():i],name
 return s[:i]+'  type(profile_scope_t)::bare05_scope\n  call begin_profile(bare05_scope,'+str(slot)+')\n'+s[i:]


def main():
 p=argparse.ArgumentParser();p.add_argument('--base',required=True,type=Path);p.add_argument('--build',required=True,type=Path)
 p.add_argument('--raw',required=True,type=Path);p.add_argument('--reference',required=True,type=Path);a=p.parse_args()
 assert a.build.exists() and not any(a.build.iterdir());assert not a.raw.exists();a.raw.mkdir()
 b=json.loads((a.base/'BUILD_OPERATIONAL.json').read_text());assert sha(b['executable'])==b['executable_sha256']
 receipt={'scope':'FROZEN05_IO_ONLY_ONE_DAY_NOT_FULL_GO','status':'PREPARING','base_source_ref':b['source_ref'],
  'base_build_sha256':sha(a.base/'BUILD_OPERATIONAL.json'),'base_exe_sha256':b['executable_sha256'],'script_sha256':sha(__file__)}
 def save(): (a.raw/'RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
 save()
 for folder in ['gnu','ttutil','operational_sources']:shutil.copytree(a.base/folder,a.build/folder)
 src=a.build/'gnu/source';observer=Path(__file__).with_name('bare05_profile_observer.f90');shutil.copyfile(observer,src/observer.name)
 targets={
 'mod_phase_energy13.f90':('mod_phase_energy13',[('evaluate_phase_energy13','    out=phase_energy13_result_t()\n',8)]),
 'mod_b2_atmospheric_transfer.f90':('mod_b2_atmospheric_transfer',[
  ('prepare_b2_transfer_geometry','  geometry=b2_transfer_geometry_t()\n',2),
  ('prepare_b2_transfer_geometry_memo','  paired=.true.\n',1),
  ('prepare_stability_segment','  status=B2_TRANSFER_SOLVE;g%stability_segment_ready=.false.\n',14)]),
 'mod_b2_surface_phase_pool.f90':('mod_b2_surface_phase_pool',[
  ('prepare_b2_pool_material_context','  context=b2_pool_material_context_t()\n',4),
  ('trial_b2_surface_phase_pool_impl','  o=b2_phase_pool_result_t()\n',11)]),
 'mod_operational_b2_ground_pond.f90':('mod_operational_b2_ground_pond',[
  ('ground_pond_trial_impl','  trial=ground_pond_trial_t();status=GP_INITIAL\n',7),
  ('trial_ground_pond_bare_interface','  trial=ground_pond_trial_t();status=GP_NATIVE\n',17)]),
 'mod_operational_b2_ground_callback.f90':('mod_operational_b2_ground_callback',[
  ('prepare_operational_ground_context','  context=operational_ground_context_t();status=1\n',3),
  ('seed_operational_ground_coordinate','  status=1;coordinate=0\n',16)]),
 'mod_b2_shared_surface_energy.f90':('mod_b2_shared_surface_energy',[
  ('trial_b2_shared_surface','  call profile_event(1)\n',9),
  ('evaluate_native_impl','  call system_clock(started)\n',12),
  ('certify_operational_shared_phase_point','  fresh=b2_surface_result_t()\n',5),
  ('inspect_operational_initial_actual_port','  inspection=operational_actual_port_inspection_t()\n',18)]),
 'mod_operational_b2_ground_closure.f90':('mod_operational_b2_ground_closure',[
  ('trial_operational_ground_one_newton','  y=b2_surface_result_t();ground=b2_phase_pool_result_t();canopy=b2_phase_canopy_result_t()\n',10)]),
 'mod_operational_b2_boundary.f90':('mod_operational_b2_boundary',[
  ('stage_current_ground_pond','  available=.false.;operational_pond_native_match=.false.\n',6)]),
 'native_daily_dispatch.f90':('mod_operational_b2_native_daily',[])}
 for name,(module,entries) in targets.items():
  f=src/name;s=f.read_text()
  s=once(s,'module '+module+'\n','module '+module+'\n use mod_bare05_profile_observer\n')
  for fn,entry,k in entries:s=scope(s,fn,entry,k)
  if name=='mod_b2_atmospheric_transfer.f90':
   s=once(s,'  if(hit)then\n','  call note_geometry_memo(hit)\n  if(hit)then\n')
  if name=='mod_operational_b2_boundary.f90':
   s=once(s,'  type(b2_surface_request_t)::current\n','  type(b2_surface_request_t)::current\n  type(profile_scope_t)::bare05_local_scope\n')
   s=once(s,'  call system_clock(start)\n',
    '  call system_clock(start)\n  call begin_profile(bare05_local_scope,19,merge(merge(2,1,current%operational_actual_ground_ports),3,actual_context))\n')
  if name=='native_daily_dispatch.f90':
   s=once(s,'module mod_operational_b2_native_daily\n',
    'module mod_operational_b2_native_daily\n use mod_operational_b2_timing,only:print_operational_timing\n')
   s=once(s,'  call write_operational_daily(daily,unit,status)\n',
    '  call print_bare05_profile()\n  call print_operational_timing()\n  call write_operational_daily(daily,unit,status)\n')
  f.write_text(s,newline='\n')
 # Exact original optimization flags; only an observer module and IO calls.
 norm=lambda v:str(v).replace('\\','/')
 old=norm(a.base);new=norm(a.build)
 relocate=lambda v:norm(v).replace(old,new)
 commands=[]
 template=next(c for c in b['commands'] if '-c'in c and any(str(x).endswith('mod_phase_energy13.f90') for x in c))
 newcmd=[relocate(v) for v in template]
 newcmd[newcmd.index('-c')+1]=str(src/observer.name);newcmd[newcmd.index('-o')+1]=str(a.build/'gnu/bare05_profile_observer.o')
 commands.append(newcmd)
 for name in targets:
  commands.append(next([relocate(v) for v in c] for c in b['commands'] if '-c'in c and any(str(x).endswith(name) for x in c)))
 rsp=a.build/'link_objects.rsp';rsp.write_text(relocate((a.base/'link_objects.rsp').read_text())+'\n"'+str(a.build/'gnu/bare05_profile_observer.o').replace('\\','/')+'"\n')
 exe=a.build/'gnu/bare05_profile.exe';commands.append([norm(b['compiler']),'@'+str(rsp),'-o',str(exe)])
 receipt.update(status='COMPILING',changed_sources={n:sha(src/n) for n in targets},observer_sha256=sha(src/observer.name),commands=commands);save()
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 for i,c in enumerate(commands):
  receipt['compile_command_index']=i;save()
  cp=subprocess.run(c,cwd=a.build/'gnu',env=env,capture_output=True,timeout=300)
  with (a.build/'compile.txt').open('ab') as log:log.write(cp.stdout+cp.stderr)
  if cp.returncode:receipt.update(status='COMPILE_FAILED',returncode=cp.returncode);save();raise RuntimeError(cp.stderr[-4000:])
 changed={Path(n).with_suffix('.o').name for n in targets}
 oldobjects={p.name:sha(p) for p in (a.base/'gnu').glob('*.o')}
 objects={p.name:sha(p) for p in (a.build/'gnu').glob('*.o')}
 assert len(oldobjects)==272 and len(objects)==273
 assert all(objects[n]==v for n,v in oldobjects.items() if n not in changed)
 receipt.update(status='BUILT',observer_executable_sha256=sha(exe),all_unaffected_object_count=len(oldobjects)-len(changed),
  all_unaffected_objects_byteexact=True,object_sha256=objects);save()
 # Same self-contained ORIGINAL1035 deck + literal MASTER, no TEND shortcut.
 manifest=json.loads((a.reference/'input_manifest.json').read_text())
 pins={}
 for name,h in manifest['input_sha256'].items():
  assert sha(a.reference/name)==h;shutil.copyfile(a.reference/name,a.raw/name);pins[name]=h
 for name in ['operational_b2_case.in','operational_b2_phase.in','operational_b2_forcing.in','input_manifest.json','MASTER_CASE_MANIFEST.json']:
  shutil.copyfile(a.reference/name,a.raw/name);pins[name]=sha(a.raw/name)
 env['SWAP_OPERATIONAL_B2']='1'
 for name in ['SWAP_OPERATIONAL_TRACE','SWAP_OPERATIONAL_FAILURE_TRACE']:env.pop(name,None)
 start=time.monotonic();controlled=False
 with (a.raw/'stdout.txt').open('wb') as stdout,(a.raw/'stderr.txt').open('wb') as stderr:
  child=subprocess.Popen([str(exe)],cwd=a.raw,env=env,stdout=stdout,stderr=stderr);receipt.update(status='RUNNING',pid=child.pid,inputs_sha256=pins);save()
  while child.poll() is None:
   daily=a.raw/'operational_b2_daily.csv'
   if daily.exists():
    complete=daily.read_bytes().splitlines(keepends=True)
    if complete and not complete[-1].endswith(b'\n'):complete.pop()
    if len(complete)>=3:
     child.terminate();child.wait();controlled=True;break
   if time.monotonic()-start>180:child.kill();child.wait();break
   time.sleep(.005)
 receipt.update(status='CONTROLLED_PROFILE_PREFIX' if controlled else 'NATIVE_FAILURE_OR_HOST_CENSOR',returncode=child.returncode,
  native_elapsed_seconds=time.monotonic()-start,native_normal_completion=False);save()
 assert controlled
 proofs={}
 for name in ['operational_b2_daily.csv','operational_b2_boundary.csv']:
  data=(a.raw/name).read_bytes();lines=data.splitlines(keepends=True)
  if lines and not lines[-1].endswith(b'\n'):lines.pop()
  prefix=b''.join(lines);basebytes=(a.reference/name).read_bytes()
  assert basebytes.startswith(prefix),name+' accepted prefix changed'
  proofs[name]={'complete_lines':len(lines),'complete_prefix_sha256':hashlib.sha256(prefix).hexdigest(),'all_complete_prefix_bytes_exact':True,'raw_sha256':sha(a.raw/name)}
 assert all(sha(a.raw/n)==h for n,h in pins.items())
 receipt.update(status='PASS_CONTROLLED_IO_PROFILE_PREFIX',prefix_proofs=proofs,inputs_unchanged=True,profile_lines=[l for l in (a.raw/'stdout.txt').read_text().splitlines() if l.startswith(' BARE05_')]);save()
 print(json.dumps({'status':receipt['status'],'receipt':str(a.raw/'RECEIPT.json')}))


if __name__=='__main__':main()
