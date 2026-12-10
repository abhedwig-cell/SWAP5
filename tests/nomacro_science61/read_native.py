"""Fresh independent four-native original HTTP read; no model/compiler execution."""
import argparse,fnmatch,hashlib,io,json,struct,subprocess,sys,zipfile
from decimal import localcontext
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science61.native_variant import SCI,COMPILERS,UNITS,validate_native_build,read_native_case
from tests.nomacro_science61.physics import ideal_sequence
DATA='03884b893237fee2f48d9959f948cb37386d00cf';RAW='integration/nomacro-science61/RAW/SCIENCE61_NATIVE_ORIGINAL_HTTP_V1.zip';SHA='2c7304b5054505dc6f4542e081ac577f50fd7706a86d7b03654142019efbe75e'
H=lambda b:hashlib.sha256(b).hexdigest()
@lru_cache(maxsize=None)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
class View:
 def __init__(self,z,p='component'):self.rootzip=z;self.prefix=p
 def __truediv__(self,name):return View(self.rootzip,self.prefix+'/'+str(name))
 def __lt__(self,other):return self.prefix<other.prefix
 def read_bytes(self):return self.rootzip.read(self.prefix)
 def read_text(self):return self.read_bytes().decode().replace('\r\n','\n')
 def glob(self,pattern):
  prefix=self.prefix+'/'
  return[View(self.rootzip,name)for name in self.rootzip.namelist()if name.startswith(prefix)and'/'not in name[len(prefix):]and fnmatch.fnmatchcase(name[len(prefix):],pattern)]

def read(output):
 assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip()
 derivation=json.loads((ROOT/'tests/nomacro_science61/NATIVE_READER_DERIVATION_V1.json').read_bytes());body='def read_native_case('+(ROOT/'tests/nomacro_science61/native_variant.py').read_text().split('def read_native_case(',1)[1]
 for row in derivation['replacements']:
  assert body.count(row['after'])==row['count'];body=body.replace(row['after'],row['before'])
 local=(ROOT/derivation['original']).read_text();local='def variant('+local.split('def variant(',1)[1].split('\ndef main(',1)[0];assert body.rstrip()==local.rstrip()and H(local.encode())==derivation['original_function_sha256']
 visibility=json.loads(git('show',SCI+':tests/nomacro_science61/READONLY_LEAF_VISIBILITY_V1.json'))
 for name,row in visibility['queries'].items():
  b=git('show',SCI+':'+name)
  for insertion in row['insertions']:
   raw=insertion.encode();assert b.count(raw)==1;b=b.replace(raw,b'',1)
  assert H(b)==row['baseline_sha256']and b==git('show',visibility['actual_previous_producer']+':'+name)
 for name in UNITS:assert git('show',SCI+':'+name)==git('show','7b3f81f6df9fa993ed32e11deab7ead99251e694:'+name)
 raw=git('show',DATA+':'+RAW);assert H(raw)==SHA;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'));assert mf['scientific_actor']==SCI and mf['original_run_id']==48654881899
 for name,row in mf['files'].items():
  b=z.read(name);assert len(b)==row['bytes']and H(b)==row['sha256']
 apis=json.loads(z.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(z.read('ORIGINAL_JOBS_API.json'));assert len(apis)==len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 contract=json.loads(git('show',SCI+':integration/nomacro-science61/CONTRACT.json'));reports=[];contexts=set();source_pins={};images={};cross_equal=True
 with localcontext()as ctx:
  ctx.prec=100;roots={c['cells']:ideal_sequence(contract,c)for c in contract['cases']}
  for api in apis:
   body=z.read('original-http/'+str(api['id'])+'.zip');assert len(body)==api['size_in_bytes']and H(body)==api['digest'][7:]
   assert api['workflow_run']['head_sha']==SCI and api['workflow_run']['id']==48654881899
   native=zipfile.ZipFile(io.BytesIO(body));assert native.testzip()is None and len(native.namelist())==len(set(native.namelist()));pins={}
   for name in native.namelist():
    assert not name.startswith('/')and'..'not in name.split('/');b=native.read(name);pins[name]=dict(bytes=len(b),sha256=H(b))
    if name.startswith('component/N')and name.endswith('.bin')and len(b)>=24 and struct.unpack_from('<q',b)[0]in(0x5335535052303631,0x5335505246303631):
     if name in images:cross_equal=cross_equal and images[name]==b
     else:images[name]=b
   source=json.loads(native.read('SOURCE.json'));observed=json.loads(native.read('RESULT.json'));assert source['actual_source']==observed['actual_source']==SCI
   for name,pin in source['source_files'].items():
    b=native.read('SOURCE_SNAPSHOT/'+name);assert H(b)==pin and b==git('show',SCI+':'+name)
    if name not in('integration/nomacro-science61/STATUS.json','integration/nomacro-science61/RECOVERY.json'):assert git('show','HEAD:'+name)==b,('Changed actual native dependency',name)
    source_pins[name]=pin
   assert '.github/workflows/nomacro-science61.yml'in source['source_files']
   build,producer=validate_native_build(View(native));context=(build['compiler_sha256'],build['optimization']);assert context not in contexts;contexts.add(context)
   cases=[read_native_case(View(native),contract,c,roots[c['cells']],build,producer)for c in contract['cases']]
   assert observed['accepted_profile_intervals']==24 and observed['parent_trials_with_original_observation_files']==153 and observed['component_processes']==6 and observed['compiler_link_commands']==1 and observed['excluded_pair_actual_selections']==0 and not observed['whole_SWAP_energy_qualified']and not observed['canonical_admitted']
   reports.append(dict(compiler_sha256=build['compiler_sha256'],optimization=build['optimization'],actual_binary_source=SCI,cases=cases,original_HTTP_id=api['id'],original_HTTP_bytes=len(body),original_HTTP_sha256=H(body),original_members=pins))
 assert contexts=={(c,o)for c in COMPILERS for o in('O0','O2')}
 allcases=[c for r in reports for c in r['cases']];totals={key:sum(c['actual_raw_trial_counts'][key]for c in allcases)for key in allcases[0]['actual_raw_trial_counts']};leaves=sum(c['actual_accepted_direct_and_retry_leaf_packets']for c in allcases)
 assert len(allcases)==12 and sum(len(c['contexts'])for c in allcases)==96 and totals['parent_trials']==612 and leaves==448
 result=dict(status='INDEPENDENT_NATIVE_FOUR_VARIABLE_PROFILE_EVERY_LEAF_FULL_THERMAL_AND_ATOMIC_STATE_PASS',actual_reader_source=reader,original_scientific_actor=SCI,original_run_id=48654881899,raw_data=DATA,raw_path=RAW,raw_sha256=SHA,variants=reports,source_dependency_sha256=source_pins,all_original_HTTP_members_crc_and_sha_read=True,all_four_full_parent_and_every_leaf_native_words_exact=cross_equal,cross_host_exact_word_equality_is_observation_not_substitute_for_fixed_physical_budgets=True,actual_compile_link_commands=4,actual_component_processes=24,actual_accepted_profile_intervals=96,actual_accepted_direct_and_retry_leaf_packets=448,actual_raw_trial_counts=totals,bounded_variable_profile_every_leaf_prescribed_liquid_full_thermal_and_atomic_state_native_four_qualified=True,general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,downloaded_binaries_executed=False,compiler_executions=0,model_executions=0,original_model_periods=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(result['status']);print(json.dumps(dict(actual_accepted_profile_intervals=96,actual_accepted_direct_and_retry_leaf_packets=leaves,actual_raw_trial_counts=totals,all_four_full_native_words_exact=cross_equal),indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);read(p.parse_args().output)
