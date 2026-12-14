"""Read original native120 artifact bytes; no compiler or model executions."""
import argparse,io,json,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science119.fresh_native import inspect as inspect119
from tests.nomacro_science120.inspect import read_profile

def inspect(read,head,host):
 q=json.loads(read('NATIVE120.json'));assert q['actual_source']==head and q['host']==host and q['status']=='NATIVE120_ACTUAL_HASH_JOINT_STATE_EXACT_COLD_ATOMIC_REFUSAL_AND_FULL_PREFIX_ENERGY_PASS'
 assert q['thermal_prefixes']==24 and q['directed_cold_refusals']==48 and q['directed_cold_accepted']==8 and q['new_joint_owner_compiles']==2 and q['neutral_caller_compiles']==q['links']==4 and q['actual_hash_processes']==2 and q['actual_state_processes']==62
 assert q['old_physics_compiles']==q['old_original_periods_reexecuted']==q['excluded_pair_actual_selections']==0 and not q['whole_SWAP_energy_qualified'] and not q['joint_original_application_native_publication_qualified']
 prepared=q['reused_input_binding'];assert prepared['actual_source']==head and prepared['host']==host and len(prepared['materialized'])==40
 pins=json.loads(git('show',head+':integration/nomacro-science119/CURRENT_CUSTODY_V1.json'));previous=RetainedArchive(pins['native119']);custody=previous.manifest['independent_native_read']['original_custody'];rows=[r for r in custody['original_HTTPs'] if ('windows' in r['name'])==(host=='Windows')];assert len(rows)==1;b=previous.read('original-http/'+str(rows[0]['artifact'])+'.zip');assert H(b)==rows[0]['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
 old119=inspect119(z.read,custody['actual_source'],host)
 archives={};zips={};inputs={}
 for key,row in prepared['materialized'].items():
  pin=row['pin'];token=(pin['data'],pin.get('path',pin.get('manifest_path')))
  if token not in archives:archives[token]=Archive(pin) if 'manifest_path' in pin else RetainedArchive(pin)
  zkey=token+(row['archive_logical'],)
  if zkey not in zips:
   b=archives[token].read(row['archive_logical']);zips[zkey]=zipfile.ZipFile(io.BytesIO(b));assert zips[zkey].testzip() is None
  b=zips[zkey].read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256'];inputs[key]=b
  ref=row['origin']['actual_source'];name=key.split('/')[1].rsplit('.',1)[0];path='src/'+('solver/' if name=='mod_reference_linear_solver' else 'process/')+name+'.f90';assert git('show',ref+':'+path)==git('show',head+':'+path)==git('show','HEAD:'+path)
  if name=='mod_soil_tissue_energy119':
   event=json.loads(zips[zkey].read('work/science119-coupled-'+key.split('/')[0]+'-v1/EXECUTION119.json'));assert event['actual_source']==ref and event['compiler']['sha256']==prepared['compiler']['sha256'] and event['events'][0]==row['origin']['generation_event']
  else:assert row==json.loads(z.read('NATIVE119.json'))['reused_input_binding']['materialized'][key]
 profiles={}
 for opt in ['O0','O2']:
  root='work/science120-hash-'+opt+'-v2/';h=json.loads(read(root+'EXECUTION_HASH120.json'));assert h==q['hash_reports'][opt] and h['actual_source']==head and h['compiler']==prepared['compiler'] and h['matched_vectors']==37
  flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic'];assert h['flags']==flags and h['old_physics_compiles']==h['old_periods_reexecuted']==0
  assert h['new_owner_compiles']==h['neutral_caller_compiles']==h['links']==h['hash_caller_processes']==1 and len(h['events'])==4
  for path,sha in h['source_sha256'].items():assert H(git('show',head+':'+path))==sha and git('show',head+':'+path)==git('show','HEAD:'+path)
  vectors=json.loads(git('show',head+':integration/nomacro-science120/INPUTS/HASH_VECTORS120_V1.json'));lines=read(root+'actual-hash-vectors.stdout').decode().splitlines();assert len(lines)==37
  for i,(line,row) in enumerate(zip(lines,vectors['vectors']),1):assert line.split()==['HASH120',str(i),str(row['bytes']),row['sha256']]
  for e in h['events']:
   assert e['status']=='TERMINAL' and e['returncode']==0 and e['pid']>0 and not e.get('timed_out');assert H(read(root+e['label']+'.stdout'))==e['stdout_sha256'] and H(read(root+e['label']+'.stderr'))==e['stderr_sha256']
  for e in h['events'][:3]:assert e['argv'][1:1+len(flags)]==flags
  new_owner=read(root+'mod_joint_soil_tissue_state120.o');assert H(new_owner)==h['actual_owner_object_sha256'] and H(read(root+'mod_joint_soil_tissue_state120.mod'))==h['actual_owner_module_sha256']
  exe=h['events'][3]['argv'][0].replace('\\','/').split('/')[-1];assert H(read(root+exe))==h['preexecution_binary_sha256']
  s=json.loads(read('raw/EXECUTION_'+opt+'120.json'));assert s==q['state_reports'][opt] and s['actual_source']==head and s['compiler']==prepared['compiler'] and s['flags']==flags and s['actual_owner_generation_event']==h['events'][0]
  assert s['actual_owner_generation_source']==head and s['old_physics_compiles']==s['new_joint_owner_compiles']==s['original_periods_reexecuted']==0 and s['neutral_state_caller_compiles']==s['links']==1 and s['actual_state_caller_processes']==31 and len(s['events'])==33
  products='work/science120-state-'+opt+'-v1/'
  assert read(products+'caller120.f90')==git('show',head+':tests/nomacro_energy20/fixture.f90')+b'\n'+git('show',head+':tests/nomacro_science120/state_driver.f90')
  for path,sha in s['source_sha256'].items():assert H(git('show',head+':'+path))==sha and git('show',head+':'+path)==git('show','HEAD:'+path)
  for path,sha in s['actual_link_input_sha256'].items():
   name=path.replace('\\','/').split('/')[-1];body=read(products+name) if name=='caller120.o' else new_owner if name=='mod_joint_soil_tissue_state120.o' else inputs[opt+'/'+name];assert H(body)==sha
  assert len(s['actual_link_input_sha256'])==12
  for i,e in enumerate(s['events']):
   assert e['status']=='TERMINAL' and e['returncode']==0 and e['pid']>0 and not e.get('timed_out')
   if i<2:base=products;stem=e['label'];assert e['argv'][1:1+len(flags)]==flags
   else:base='raw/'+e['cwd'].replace('\\','/').split('/raw/')[1]+'/';stem='run'
   assert H(read(base+stem+'.stdout'))==e['stdout_sha256'] and H(read(base+stem+'.stderr'))==e['stderr_sha256']
  exe=s['events'][2]['argv'][0].replace('\\','/').split('/')[-1];assert H(read(products+exe))==s['preexecution_binary_sha256']
  fresh=read_profile(read,'raw/'+opt);assert fresh==q['independent_read']['profiles'][opt];profiles[opt]=fresh
 return dict(status='INDEPENDENT_ORIGINAL_NATIVE120_HASH_INPUTS_JOINT_STATE_COLD_ATOMIC_REFUSAL_AND_FULL_PREFIX_ENERGY_PASS',actual_native_source=head,host=host,profiles=profiles,thermal_prefixes=24,directed_cold_refusals=48,directed_cold_accepted=8,digest_vectors=74,actual_Git_input_images_read=40,reused_original119_read=old119['status'],compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,joint_original_application_native_publication_qualified=False)

def run(http,output):
 assert not git('status','--porcelain') and not output.exists();custody=json.loads((http/'ORIGINAL_HTTP_CUSTODY120.json').read_bytes());assert custody['actual_conclusion']=='success';q=dict(status='BEFORE_INDEPENDENT_ORIGINAL_NATIVE120_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_custody=custody,hosts={})
 for row in custody['original_HTTPs']:
  b=(http/(str(row['artifact'])+'.zip')).read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;index=json.loads((http/(str(row['artifact'])+'-MEMBERS.json')).read_bytes());assert set(index)=={n for n in z.namelist() if not n.endswith('/')}
  for n,r in index.items():body=z.read(n);assert len(body)==r['bytes'] and H(body)==r['sha256']
  host='Windows' if 'windows' in row['name'] else 'Ubuntu';assert host not in q['hosts'];q['hosts'][host]=inspect(z.read,custody['actual_source'],host);print('Read original120 '+host,flush=True)
 assert set(q['hosts'])=={'Windows','Ubuntu'};q.update(status='INDEPENDENT_ORIGINAL_NATIVE120_FOUR_JOINT_STATE_COLD_ROLLBACK_AND_FULL_PREFIX_ENERGY_PROFILES_PASS',thermal_prefixes=48,directed_cold_refusals=96,directed_cold_accepted=16,digest_vectors=148,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,joint_original_application_native_publication_qualified=False);output.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n');print(q['status']);return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.http_directory,a.output)
