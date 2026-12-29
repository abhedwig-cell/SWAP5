"""Read retained original four native60 archives; no downloaded code execution."""
import argparse,fnmatch,hashlib,io,json,struct,subprocess,sys,zipfile
from decimal import localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy13'))
from tests.nomacro_science60.native_variant import read_native_variant,SCI,COMPILERS,REQUIRED
from tests.nomacro_science60.physics import ideal_sequence
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='2dc072c67508b6012dbe2b9c5dff425786669e33';RAW='integration/nomacro-science60/RAW/SCIENCE60_NATIVE_ORIGINAL_HTTP_V1.zip';SHA='17efe316e71820100e2911fb24b7d69d5539ec807a5e0666ee09b0ee2fd85c8d'
BASE='bd4430d21d9cbb411c68ae9c4c892f8d8c69def4'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
class View:
 def __init__(self,z,p='component'):self.rootzip=z;self.prefix=p
 def __truediv__(self,name):return View(self.rootzip,self.prefix+'/'+str(name))
 def read_bytes(self):return self.rootzip.read(self.prefix)
 def read_text(self):return self.read_bytes().decode().replace('\r\n','\n')
 def glob(self,pattern):
  prefix=self.prefix+'/'
  return[View(self.rootzip,name)for name in self.rootzip.namelist()if name.startswith(prefix)and'/'not in name[len(prefix):]and fnmatch.fnmatchcase(name[len(prefix):],pattern)]
def read(output):
 assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip()
 derivation=json.loads((ROOT/'tests/nomacro_science60/NATIVE_READER_DERIVATION_V1.json').read_bytes())
 body='def read_native_variant('+(ROOT/'tests/nomacro_science60/native_variant.py').read_text().split('def read_native_variant(',1)[1].rstrip()
 for row in derivation['replacements']:
  assert body.count(row['after'])==row['count'];body=body.replace(row['after'],row['before'])
 local=(ROOT/derivation['original']).read_text();local='def variant('+local.split('def variant(',1)[1].split('\ndef main(',1)[0]
 assert body==local.rstrip()and H(local.encode())==derivation['function_sha256']
 seams=json.loads(git('show',SCI+':tests/nomacro_science60/QUERY_SEAMS_V1.json'))
 for name,row in seams['queries'].items():
  b=git('show',SCI+':'+name)
  for insertion in row['insertions']:
   raw=insertion.encode();assert b.count(raw)==1;b=b.replace(raw,b'',1)
  assert b==git('show',BASE+':'+name)and H(b)==row['baseline_sha256']
 for name in REQUIRED-set(seams['queries'])-{'src/process/mod_surface_frozen_energy60.f90'}:assert git('show',SCI+':'+name)==git('show',BASE+':'+name)
 raw=git('show',DATA+':'+RAW);assert H(raw)==SHA;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
 assert mf['scientific_actor']==SCI and mf['original_run_id']==48635888392
 for name,row in mf['files'].items():
  b=z.read(name);assert len(b)==row['bytes']and H(b)==row['sha256']
 apis=json.loads(z.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(z.read('ORIGINAL_JOBS_API.json'))
 assert len(apis)==len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 reports=[];contexts=set();source_pins={};word_images={};cross_equal=True
 contract=json.loads(git('show',SCI+':integration/nomacro-science60/CONTRACT.json'));first=zipfile.ZipFile(io.BytesIO(z.read('original-http/'+str(apis[0]['id'])+'.zip')));binding=json.loads(first.read('component/BINDING.json'))
 with localcontext()as ctx:
  ctx.prec=100;roots=ideal_sequence(contract,binding['properties'])
  for api in apis:
   body=z.read('original-http/'+str(api['id'])+'.zip');assert len(body)==api['size_in_bytes']and H(body)==api['digest'][7:]
   assert api['workflow_run']['head_sha']==SCI and api['workflow_run']['id']==48635888392
   native=zipfile.ZipFile(io.BytesIO(body));assert native.testzip()is None and len(native.namelist())==len(set(native.namelist()));pins={}
   for name in native.namelist():
    assert not name.startswith('/')and'..'not in name.split('/');b=native.read(name);pins[name]=dict(bytes=len(b),sha256=H(b))
    if name.startswith('component/')and name.endswith('.bin')and len(b)in(176,504,688)and struct.unpack_from('<q',b)[0]in(0x5335534643303630,0x5335434F4C303539,0x53354F50454E3538):
     if name in word_images:cross_equal=cross_equal and word_images[name]==b
     else:word_images[name]=b
   source=json.loads(native.read('SOURCE.json'));observed=json.loads(native.read('RESULT.json'));build=json.loads(native.read('component/BUILD.json'))
   assert source['actual_source']==observed['actual_source']==build['actual_source']==SCI
   for name,pin in source['source_files'].items():
    b=native.read('SOURCE_SNAPSHOT/'+name);assert H(b)==pin and b==git('show',SCI+':'+name)
    if name not in('integration/nomacro-science60/STATUS.json','integration/nomacro-science60/RECOVERY.json'):assert git('show','HEAD:'+name)==b,('Changed actual native dependency',name)
    source_pins[name]=pin
   assert '.github/workflows/nomacro-science60.yml'in source['source_files']
   context=(build['compiler_sha256'],build['optimization']);assert context not in contexts;contexts.add(context)
   r=read_native_variant(View(native),contract,roots);assert len(r['contexts'])==8 and r['actual_raw_trial_counts']['parent_trials']==45
   assert observed['accepted_coupled_intervals']==8 and observed['parent_trials_with_original_observation_files']==45 and observed['component_processes']==2 and observed['compiler_link_commands']==1
   assert observed['excluded_pair_actual_selections']==0 and not observed['whole_SWAP_energy_qualified']and not observed['canonical_admitted']
   r.update(original_HTTP_id=api['id'],original_HTTP_bytes=len(body),original_HTTP_sha256=H(body),compiler_sha256=build['compiler_sha256'],original_members=pins);reports.append(r)
 assert contexts=={(c,o)for c in COMPILERS for o in('O0','O2')}
 totals={key:sum(r['actual_raw_trial_counts'][key]for r in reports)for key in reports[0]['actual_raw_trial_counts']}
 result=dict(status='INDEPENDENT_NATIVE_FOUR_STAGED_SURFACE_ATMOSPHERE_FROZEN_COLUMN_FULL_THERMAL_AND_ATOMIC_STATE_PASS',actual_reader_source=reader,original_scientific_actor=SCI,original_run_id=48635888392,raw_data=DATA,raw_path=RAW,raw_sha256=SHA,variants=reports,source_dependency_sha256=source_pins,all_original_HTTP_members_crc_and_sha_read=True,all_four_full_parent_and_nested_soil_native_words_exact=cross_equal,cross_host_exact_word_equality_is_observation_not_substitute_for_fixed_physical_budgets=True,actual_compile_link_commands=4,actual_component_processes=8,actual_accepted_coupled_intervals=32,actual_raw_trial_counts=totals,bounded_staged_surface_atmosphere_prescribed_liquid_frozen_column_full_thermal_and_atomic_state_native_four_qualified=True,general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,downloaded_binaries_executed=False,compiler_executions=0,model_executions=0,original_model_periods=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(result['status']);print(json.dumps([r['maximum']for r in reports],indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);read(p.parse_args().output)
