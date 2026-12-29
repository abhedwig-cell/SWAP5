"""One shared thermal kernel and strict observer; isolated research state carrier."""
import argparse,json,os,re,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.build_interface81 import PIN
R=Path(__file__).resolve().parents[2];BASE='3286261986168fdaa86bb1aa21cee56e1b4e5d7d'
NEW=['src/solver/mod_b110_dynamic_top_boundary_provider.f90','src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90','src/adapter/mod_reference_richards_legacy_binding.f90','src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_surface_port_energy71.f90','src/process/mod_surface_gas_energy63.f90','tests/nomacro_science81/coupled_driver81.f90']
def transform(body,rows):
 for row in rows:
  assert body.count(row['old'])==row['count'],row['old']
  if row.get('replace_last_occurrence_only'):head,tail=body.rsplit(row['old'],1);body=head+row['new']+tail
  else:body=body.replace(row['old'],row['new'])
 return body
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science81/','integration/nomacro-science81/')) or p in NEW[:-1] or p=='.github/workflows/nomacro-science81.yml' for p in delta),delta
 for f,dest in [('POINT_RAW_BOUNDARY_DERIVATION_V1.json',NEW[0]),('POINT_ADAPTER_DERIVATION_V1.json',NEW[1]),('POINT_SOURCE_CAPTURE_DERIVATION_V1.json',NEW[2]),('OBSERVER_DERIVATION_V1.json',NEW[3]),('SCALAR_DERIVATION_V1.json',NEW[4]),('SG_DERIVATION_V1.json',NEW[5])]:
  d=json.loads(git('show',actor+':tests/nomacro_science81/'+f));original=git('show',BASE+':'+d['original_path']).decode();assert H(original.encode())==d['original_sha256'];body=transform(original,d['replacements']);assert H(body.encode())==d['new_sha256']
  if f=='OBSERVER_DERIVATION_V1.json':
   extra=json.loads(git('show',actor+':tests/nomacro_science81/POINT_OBSERVER_DELTA_V1.json'));assert H(body.encode())==extra['original_sha256'];body=transform(body,extra['replacements']);assert H(body.encode())==extra['new_sha256']
  assert body.encode()==git('show',actor+':'+dest)
 d=json.loads(git('show',actor+':tests/nomacro_science81/COUPLED_FIXTURE_DERIVATION_V1.json'));parts=[]
 for part in d['parts']:
  original=git('show',BASE+':'+part['original_path']).decode();assert H(original.encode())==part['original_sha256'];body=transform(original,part['replacements']);assert H(body.encode())==part['new_part_sha256'];parts.append(body)
 body=d['join_separator'].join(parts);assert H(body.encode())==d['new_sha256']
 extra=json.loads(git('show',actor+':tests/nomacro_science81/POINT_COUPLED_FIXTURE_DELTA_V1.json'));assert H(body.encode())==extra['original_sha256'];body=transform(body,extra['replacements']);assert H(body.encode())==extra['new_sha256'] and body.encode()==git('show',actor+':'+NEW[-1])
 d=json.loads(git('show',actor+':tests/nomacro_science81/FIXTURE_DERIVATION_V1.json'));original=git('show',BASE+':'+d['original_path']).decode();assert H(original.encode())==d['original_sha256'];body=transform(original,d['replacements']);assert H(body.encode())==d['new_sha256']
 extra=json.loads(git('show',actor+':tests/nomacro_science81/POINT_WATER_FIXTURE_DELTA_V1.json'));assert H(body.encode())==extra['original_sha256'];body=transform(body,extra['replacements']);assert H(body.encode())==extra['new_sha256'] and body.encode()==git('show',actor+':tests/nomacro_science81/water_driver81.f90')
 for path,names in [(NEW[0],['b110_dynamic_top_boundary_request_t','b110_dynamic_top_boundary_result_t']),(NEW[1],['b110_dynamic_top_boundary_solver_provider_t'])]:
  old=git('show',BASE+':'+path).decode();now=git('show',actor+':'+path).decode()
  for name in names:
   pattern=r'^\s*type\b[^\n]*::\s*'+name+r'\s*\n.*?^\s*end\s+type[^\n]*(?:\n|$)';a=re.search(pattern,old,re.I|re.M|re.S);z=re.search(pattern,now,re.I|re.M|re.S);assert a and z and a.group()==z.group()
 old=git('show',BASE+':'+NEW[2]).decode();now=git('show',actor+':'+NEW[2]).decode();start='  subroutine trial_guess_key(';end='  end subroutine trial_guess_key';assert old[old.index(start):old.index(end)+len(end)]==now[now.index(start):now.index(end)+len(end)]
 return actor

def main(output,opt,preflight,old_policy_cache=None):
 actor=scope();sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(NEW[-1]);paths=[p.relative_to(R).as_posix() for p in units];assert len(paths)==39
 source={p:H(b) for p,b in blobs(actor,paths).items()};selection=json.loads(git('show',actor+':tests/nomacro_science81/SELECT_FULL_COUPLED_LOCAL_V1.json'));assert selection['stage']=='LOCAL_FULL_COLD_LIQUID_SURFACE_COMPOSITION_SELECTED' and source==selection['source_sha256']
 ar=RetainedArchive(PIN);prefix='local-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'));oldpaths=list(old['source_sha256']);reused=[p for p in paths if p not in NEW];assert len(reused)==32
 for p in reused:assert source[p]==old['source_sha256'][p]
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256'];runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 first=None
 if selection.get('reuse_exact_first_successful_shared_compiles'):
  firstpin=json.loads(git('show',actor+':integration/nomacro-science81/FIRST_COUPLED_COMPILER_REFUSAL_CUSTODY_V1.json'));first=RetainedArchive(firstpin);firstprefix='first-'+opt+'/'
  partial=json.loads(first.read(firstprefix+'BUILD.json'))
  assert partial['status']=='FAILED_OR_CENSORED_compile3' and [e['returncode'] for e in partial['events']]==[0,0,0,1]
  assert partial['actual_links']==partial['actual_model_processes']==0 and partial['compiler_sha256']==old['compiler_sha256'] and partial['adjacent_GNU_runtime_files']==runtime and partial['flags']==old['flags']
  original_shared=['src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_surface_port_energy71.f90','src/process/mod_surface_gas_energy63.f90']
  reusable_shared={p:j for j,p in enumerate(original_shared) if source[p]==partial['source_sha256'][p]};assert set(reusable_shared)==set(NEW[4:6])
 point=None
 if selection.get('reuse_exact_qualified_point_shared_compiles'):
  pointpin=json.loads(git('show',actor+':integration/nomacro-science81/POINT_WATER_CUSTODY_V1.json'));point=RetainedArchive(pointpin);pointprefix='point-water-'+opt+'/'
  pointbuild=json.loads(point.read(pointprefix+'BUILD.json'));assert pointbuild['status']=='CORRECTED_POINT_FAMILY_WATER81_EXECUTED_INDEPENDENT_READ_PENDING'
  assert pointbuild['compiler_sha256']==old['compiler_sha256'] and pointbuild['flags']==old['flags'] and pointbuild['adjacent_GNU_runtime_files']==runtime
  assert all(source[p]==pointbuild['source_sha256'][p] for p in NEW[:4])
 if preflight:print(json.dumps(dict(status='COUPLED81_EXACT_POINT_FAMILY_AND_COMPILER_PRODUCTS_PREFLIGHT_PASS',actual_source=actor,new_compiles=1 if first and point else 5 if first else 7,reused_objects=32,reused_successful_shared_compiles=2 if first else 0,reused_qualified_point_shared_compiles=4 if point else 0,links=1,selected_model_processes=4,selected_old_policy_control_processes=2,compiler_executions=0,model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 flags=old['flags'];report=dict(status='BUILDING_COUPLED81',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_local78_pin=PIN,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for p in reused:
  name=prefix+'object'+str(oldpaths.index(p))+'.o';b=ar.read(name);target=output/('object'+str(paths.index(p))+'.o');target.write_bytes(b);objects.append(target);report['reused_objects'][p]=dict(member=name,sha256=H(b))
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   b=ar.read(name);target=output/Path(name).name;target.write_bytes(b);report['original_modules'][target.name]=dict(member=name,sha256=H(b))
 if first:
  report['reused_successful_shared_compiles']={};report['first_compiler_refusal_pin']=firstpin
  for p,j in reusable_shared.items():
   name=firstprefix+'new'+str(j)+'.o';b=first.read(name);target=output/('cached-shared'+str(j)+'.o');target.write_bytes(b)
   report['reused_successful_shared_compiles'][p]=dict(member=name,sha256=H(b),actual_original_producer=partial['actual_source'],original_overall_build_role='COMPILER_FIXTURE_FAILURE_NOT_SCIENTIFIC_PASS')
  for leaf in ['mod_surface_port_energy71.mod','mod_surface_gas_energy63.mod']:
   name=firstprefix+leaf;b=first.read(name);(output/leaf).write_bytes(b);report.setdefault('reused_shared_module_files',{})[leaf]=dict(member=name,sha256=H(b))
 if point:
  report['reused_qualified_point_shared_compiles']={};report['qualified_point_water_pin']=pointpin
  for j,p in enumerate(NEW[:4]):
   name=pointprefix+'changed'+str(j)+'.o';b=point.read(name);(output/('cached-point'+str(j)+'.o')).write_bytes(b);report['reused_qualified_point_shared_compiles'][p]=dict(member=name,sha256=H(b),actual_original_producer=pointbuild['actual_source'])
  for leaf in ['mod_b110_dynamic_top_boundary_provider.mod','mod_b110_dynamic_top_boundary_solver_adapter.mod','mod_reference_richards_legacy_binding.mod','mod_reference_water_energy_observer66.mod']:
   name=pointprefix+leaf;b=point.read(name);(output/leaf).write_bytes(b);report.setdefault('reused_point_module_files',{})[leaf]=dict(member=name,sha256=H(b))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=180);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=180)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event);report['committed_intervals']=len(list(output.glob('*/step*-accepted.bin')))
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 for j,p in enumerate(NEW):
  assert (R/p).read_bytes().replace(b'\r\n',b'\n')==git('show',actor+':'+p)
  if point and j<4:objects.append(output/('cached-point'+str(j)+'.o'));continue
  if first and p in reusable_shared:objects.append(output/('cached-shared'+str(reusable_shared[p])+'.o'));continue
  obj=output/('new'+str(j)+'.o');report['actual_compiles']+=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/p,'-o',obj],'compile'+str(j),output);objects.append(obj)
 exe=output/'coupled_surface81.exe';report['actual_links']=1;run([fc,*flags,*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 assert old_policy_cache is not None
 from tests.nomacro_science81.materialize_old_policy81 import PIN as OLD_POLICY_PIN
 old_policy=RetainedArchive(OLD_POLICY_PIN);cache_manifest=json.loads((old_policy_cache/'MATERIALIZATION.json').read_bytes());assert cache_manifest['retained_pin']==OLD_POLICY_PIN
 report['actual_old_policy_control_processes']=0;report['old_policy_input_custody']=dict(pin=OLD_POLICY_PIN,cache_manifest_sha256=H((old_policy_cache/'MATERIALIZATION.json').read_bytes()),rows=[])
 for scenario in ['frozen','mixed']:
  leaf=opt+'-'+scenario+'-before.bin';row=cache_manifest['files'][leaf];original=old_policy.read(row['original_member']);target=old_policy_cache/leaf;assert target.read_bytes()==original and H(original)==row['sha256']
  control=output/(scenario+'-old-policy-control');control.mkdir();report['actual_old_policy_control_processes']+=1;label=scenario+'_old_policy_control';run([exe,scenario,'reject-old',target],label,control)
  lines=(output/(label+'.stdout')).read_text().splitlines();assert len(lines)==2 and lines[0].split()==['CONSTRUCTOR','0'] and lines[1].split()==['OLD_POLICY_FRAME_REFUSED_WITHOUT_MODEL','231','232','0']
  report['old_policy_input_custody']['rows'].append(dict(scenario=scenario,**row))
 for scenario in ['frozen','mixed']:
  hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'hot'],scenario+'_hot',hot)
  cold=output/(scenario+'-cold2');cold.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',hot/'step1-accepted.bin','2'],scenario+'_cold2',cold)
  for kind in ['before','accepted']:assert (cold/('step2-'+kind+'.bin')).read_bytes()==(hot/('step2-'+kind+'.bin')).read_bytes()
 assert report['actual_model_processes']==4 and report['committed_intervals']==8 and scope()==actor
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=PIN,exact_read_members=ar.read_rows),indent=2)+'\n')
 report['status']='FULL_COUPLED_COLD_LIQUID_SURFACE81_EXECUTED_INDEPENDENT_READ_PENDING';flush();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--old-policy-cache',type=Path);a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only,a.old_policy_cache.resolve() if a.old_policy_cache else None)
