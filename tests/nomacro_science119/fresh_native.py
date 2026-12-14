"""Independent actual HTTP byte reader; no compiler or physical process."""
import argparse,io,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import same
from tests.nomacro_science119.inspect import observe
def inspect(read,head,host):
 q=json.loads(read('NATIVE119.json'));assert q['actual_source']==head and q['host']==host and q['status']=='NATIVE119_ACTUAL_COUPLED_SOIL_SKIN_TISSUE_AND_FULL_EXTERNAL_ENERGY_PASS'
 assert q['positive_controls']==20 and q['refusal_controls']==28 and q['late_refusals_after_actual_soil']==18 and q['new_production_unit_compiles']==q['neutral_caller_compiles']==q['links']==2
 assert q['unchanged_physics_compiles']==q['old_original_periods_reexecuted']==q['excluded_pair_actual_selections']==0 and not q['whole_SWAP_energy_qualified'] and not q['joint_native_publication_qualified']
 prepared=q['reused_input_binding'];assert prepared['actual_source']==head and prepared['host']==host and len(prepared['materialized'])==36
 archives={};zips={};inputs={}
 for key,row in prepared['materialized'].items():
  pin=row['pin'];token=(pin['data'],pin.get('path',pin.get('manifest_path')))
  if token not in archives:archives[token]=Archive(pin) if 'manifest_path' in pin else RetainedArchive(pin)
  zkey=token+(row['archive_logical'],)
  if zkey not in zips:
   b=archives[token].read(row['archive_logical']);zips[zkey]=zipfile.ZipFile(io.BytesIO(b));assert zips[zkey].testzip() is None
  b=zips[zkey].read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256'];inputs[key]=b
  origin=row['origin'];ref=origin['actual_source'];name=key.split('/')[1].rsplit('.',1)[0];path=origin.get('source_path','src/process/'+name+'.f90')
  if name=='mod_reference_linear_solver':path='src/solver/'+name+'.f90'
  assert git('show',ref+':'+path)==git('show',head+':'+path)==git('show','HEAD:'+path)
  if 'original_BUILD' in origin:
   meta=json.loads(zips[zkey].read(key.split('/')[0]+'/build/selected/BUILD.json'));assert same(meta,origin['original_BUILD']) and meta['compiler_sha256']==prepared['compiler']['sha256'] and meta['reused_objects_and_modules'][key.split('/')[1]]==H(b)
  elif name=='mod_finite_tissue_state118':
   event=json.loads(zips[zkey].read('work/science118-local-private-state-fixed-raw-v1/EXECUTION_'+key.split('/')[0]+'118.json'));assert event['actual_source']==ref and event['compiler']['sha256']==prepared['compiler']['sha256'] and same(event['events'][0],origin['generation_event'])
  else:
   event=json.loads(zips[zkey].read('work/science117-local-finite-tissue-raw-v1/EXECUTION_'+key.split('/')[0]+'117.json'));assert event['actual_source']==ref and event['compiler']['sha256']==prepared['compiler']['sha256'] and same(event['events'][0],origin['generation_event'])
 profiles={}
 for opt in ['O0','O2']:
  root='work/science119-coupled-'+opt+'-v1/';report=json.loads(read(root+'EXECUTION119.json'));assert same(report,q['reports'][opt]) and report['actual_source']==head and report['opt']==opt and same(report['compiler'],prepared['compiler'])
  assert report['actual_new_unit_compiles']==report['actual_caller_compiles']==report['actual_links']==1 and report['unchanged_physics_compiles']==report['model_periods']==0
  flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic'];assert report['flags']==flags
  events=report['events'];assert len(events)==4 and all(e['returncode']==0 and e['status']=='TERMINAL' and e['pid']>0 and not e.get('timed_out') for e in events)
  assert events[0]['label']=='new119-compile' and events[1]['label']=='caller119-compile' and events[2]['label']=='link119' and events[3]['label']=='coupled119'
  for e in events[:3]:assert e['argv'][1:1+len(flags)]==flags
  assert '-c' in events[0]['argv'] and '-c' in events[1]['argv'] and '-c' not in events[2]['argv']
  link=events[2]['argv'];objects=[x for x in link if x.endswith('.o')];assert len(objects)==11
  for p in objects:
   n=p.replace('\\','/').split('/')[-1]
   if n not in ['caller119.o','mod_soil_tissue_energy119.o']:assert opt+'/'+n in inputs
   else:read(root+n)
  for p,sha in report['sources'].items():assert H(git('show',head+':'+p))==sha and git('show',head+':'+p)==git('show','HEAD:'+p)
  assert read(root+'caller119.f90')==git('show',head+':tests/nomacro_energy20/fixture.f90')+b'\n'+git('show',head+':tests/nomacro_science119/driver.f90')
  for e in events:
   assert H(read(root+e['label']+'.stdout'))==e['stdout_sha256'] and H(read(root+e['label']+'.stderr'))==e['stderr_sha256']
  exe=events[3]['argv'][0].replace('\\','/').split('/')[-1];assert exe in ['caller119.exe','caller119'];binary=read(root+exe);assert binary
  fresh=observe(read(root+'coupled119.stdout'));assert same(fresh,report['observations']);profiles[opt]=dict(observations=fresh,actual_binary_sha256=H(binary),positive_controls=10,refusal_controls=14,late_refusals_after_actual_soil=9,actual_exact_input_and_state_controls=24,actual_full_direct_retries=24)
 residuals=[abs(D(v)) for p in profiles.values() for r in p['observations'] if r['produced'] for v in [*r['cell_residuals'],r['skin_residual'],r['leaf_residual'],r['complete_external_residual']]]
 return dict(status='INDEPENDENT_ORIGINAL_NATIVE119_EXACT_COMPONENT_INPUTS_LOCAL_RESIDUALS_FULL_EXTERNAL_ENERGY_AND_ATOMIC_REFUSAL_PASS',actual_native_source=head,host=host,profiles=profiles,positive_controls=20,refusal_controls=28,late_refusals_after_actual_soil=18,actual_Git_input_images_read=36,maximum_absolute_local_or_full_residual_J_cm2=str(max(residuals)),model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,joint_native_publication_qualified=False)
def run(http,output):
 assert not git('status','--porcelain') and not output.exists();custody=json.loads((http/'ORIGINAL_HTTP_CUSTODY119.json').read_bytes());assert custody['actual_conclusion']=='success'
 q=dict(status='BEFORE_INDEPENDENT_ORIGINAL_NATIVE119_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_custody=custody,hosts={})
 for row in custody['original_HTTPs']:
  b=(http/(str(row['artifact'])+'.zip')).read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;index=json.loads((http/(str(row['artifact'])+'-MEMBERS.json')).read_bytes());assert set(index)=={n for n in z.namelist() if not n.endswith('/')}
  for n,r in index.items():body=z.read(n);assert len(body)==r['bytes'] and H(body)==r['sha256']
  host='Windows' if 'windows' in row['name'] else 'Ubuntu';assert host not in q['hosts'];q['hosts'][host]=inspect(z.read,custody['actual_source'],host);print('Read original119 '+host,flush=True)
 assert set(q['hosts'])=={'Windows','Ubuntu'};q.update(status='INDEPENDENT_ORIGINAL_NATIVE119_FOUR_COUPLED_PROFILES_FULL_EXTERNAL_ENERGY_PASS',positive_controls=40,refusal_controls=56,late_refusals_after_actual_soil=36,maximum_absolute_local_or_full_residual_J_cm2=str(max(D(p['maximum_absolute_local_or_full_residual_J_cm2']) for p in q['hosts'].values())),model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,joint_native_publication_qualified=False)
 output.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n');print(q['status']);return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.http_directory,a.output)
