"""Fresh original native physics read, preserving failed post-run wrapper roles."""
import argparse,fnmatch,hashlib,io,json,re,struct,subprocess,sys,zipfile
from decimal import localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science62.native_variant import SCI,COMPILERS,UNITS,git,read_native_case
DATA='f91b6b7e62c1cfa5dc2ca6d1b96d9f19819ca934';RAW='integration/nomacro-science62/RAW/SCIENCE62_ORIGINAL_NATIVE_HTTP_V1.zip';SHA='a59569d95ce9ce26963dfd0b89dc17e60c8558415e45f32f08a3ec3bf63d5737';RUN=48672592430
PROSPECTIVE='346776ea9d813b3acec3ddaa285e0a045b2b72ba';PROSPECTIVE_PATH='integration/nomacro-science62/PROSPECTIVE/SCIENCE62_EXPLICIT_WATER_GAS_PHASE_V2.zip';PROSPECTIVE_SHA='b29acc2b44f729660e9a1616cfa3269a430c52b355600396578476ba2de530da';H=lambda b:hashlib.sha256(b).hexdigest()
COMPILER_BY_PLATFORM={'windows-latest':'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','ubuntu-latest':'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
class View:
 def __init__(self,z,p='component'):self.rootzip=z;self.prefix=p
 def __truediv__(self,name):return View(self.rootzip,self.prefix+'/'+str(name))
 def __lt__(self,other):return self.prefix<other.prefix
 def read_bytes(self):return self.rootzip.read(self.prefix)
 def read_text(self):return self.read_bytes().decode().replace('\r\n','\n')
 def glob(self,pattern):
  prefix=self.prefix+'/'
  return[View(self.rootzip,name)for name in self.rootzip.namelist()if name.startswith(prefix)and'/'not in name[len(prefix):]and fnmatch.fnmatchcase(name[len(prefix):],pattern)]
def ensure(actor):
 if subprocess.run(['git','cat-file','-e',actor+'^{commit}'],cwd=ROOT,env={**__import__('os').environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',actor],cwd=ROOT,check=True)
def validate_method():
 derivation=json.loads((ROOT/'tests/nomacro_science62/NATIVE_READER_DERIVATION_V1.json').read_bytes());native=(ROOT/'tests/nomacro_science62/native_variant.py').read_text();tail=' maxima='+native.split(' maxima=',1)[1];assert H(tail.encode())==derivation['physical_body_tail_sha256']
 original=git('show',derivation['original_local_reader_source']+':tests/nomacro_science62/read.py').decode();function='def verify_variant('+original.split('def verify_variant(',1)[1].split('\ndef main(',1)[0];assert H(function.encode())==derivation['original_local_function_sha256']and tail==' maxima='+function.split(' maxima=',1)[1]
def read(output,artifact_id=None):
 assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip();ensure(DATA);ensure(PROSPECTIVE);ensure('bdb44d1b5639ad5b6347c808c71772d6d7b35648');validate_method()
 raw=git('show',DATA+':'+RAW);assert H(raw)==SHA;outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip()is None;mf=json.loads(outer.read('MANIFEST.json'));assert mf['scientific_actor']==SCI and mf['original_run_id']==RUN and mf['original_workflow_and_all_four_job_conclusions']=='failure'and not mf['native_four_qualified']
 for name,pin in mf['files'].items():
  body=outer.read(name);assert len(body)==pin['bytes']and H(body)==pin['sha256']
 api=json.loads(outer.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(outer.read('ORIGINAL_JOBS_API.json'));assert len(api)==len(jobs)==4 and all(j['run_id']==RUN and j['status']=='completed'and j['conclusion']=='failure'for j in jobs)
 for job in jobs:
  log=json.loads(outer.read('original-job-logs/'+str(job['id'])+'.json'))['original_decoded_log'];assert "TypeError: 'NoneType' object is not subscriptable"in log and "for case in r['cases']"in log
 prospective=git('show',PROSPECTIVE+':'+PROSPECTIVE_PATH);assert H(prospective)==PROSPECTIVE_SHA
 with zipfile.ZipFile(io.BytesIO(prospective))as z:fixture=json.loads(z.read('PROSPECTIVE_CASES_V2.json'))
 selected=[a for a in api if artifact_id is None or a['id']==artifact_id];assert len(selected)==(4 if artifact_id is None else 1);reports=[];contexts=set();source_pins={};images={};equal=True;derivation=json.loads(git('show',SCI+':tests/nomacro_science62/NATIVE_DERIVATION_V1.json'))
 with localcontext()as context:
  context.prec=100
  for row in selected:
   match=re.fullmatch(r'SCIENCE62-(windows-latest|ubuntu-latest)-(O0|O2)',row['name']);assert match;platform,opt=match.groups();compiler=COMPILER_BY_PLATFORM[platform];assert row['workflow_run']['head_sha']==SCI and row['workflow_run']['id']==RUN
   job=next(j for j in jobs if j['name']==f'qualification ({platform}, {opt})');assert job['conclusion']=='failure'
   original=outer.read('original-http/'+str(row['id'])+'.zip');assert len(original)==row['size_in_bytes']and H(original)==row['digest'][7:];native=zipfile.ZipFile(io.BytesIO(original));assert native.testzip()is None and len(native.namelist())==len(set(native.namelist()));pins={}
   for name in native.namelist():
    assert not name.startswith('/')and'..'not in name.split('/');b=native.read(name);pins[name]=dict(bytes=len(b),sha256=H(b))
    if name.startswith('component/N')and name.endswith('.bin')and len(b)>=24 and struct.unpack_from('<q',b)[0]==0x5335504745303632:
     if name in images:equal=equal and images[name]==b
     else:images[name]=b
   assert 'RESULT.json'not in native.namelist();source=json.loads(native.read('SOURCE.json'));assert source['actual_source']==SCI and source['baseline']=='45b71f7f7ffe7f12920e04806c07364903d6f6bd'and source['all_old_source_entries_literal']and not source['old_closed_owners_executed']
   for name,pin in source['source_files'].items():
    b=native.read('SOURCE_SNAPSHOT/'+name);assert H(b)==pin and b==git('show',SCI+':'+name);source_pins[name]=pin
    current=git('show','HEAD:'+name)
    if name=='tests/nomacro_science62/portable.py':
     after="component=output/'component';component.mkdir();run(component,opt);r=json.loads((component/'RESULT.json').read_bytes())".encode();before="component=output/'component';component.mkdir();r=run(component,opt)".encode();assert current.count(after)==1 and current.replace(after,before,1)==b
    elif name not in derivation['mutable_metadata_exceptions']:assert current==b,('Changed original native dependency',name)
   assert '.github/workflows/nomacro-science62.yml'in source['source_files']
   for case in fixture['cases']:assert json.loads(native.read('component/N'+str(case['cells'])+'/BINDING.json'))['context']==derivation['expected_contexts_by_cells'][str(case['cells'])]
   execution=json.loads(native.read('component/EXECUTION.json'));assert len(execution)==6 and all(v['returncode']==0 for v in execution)
   report=read_native_case(View(native),fixture,compiler,opt);key=(compiler,opt);assert key not in contexts;contexts.add(key);reports.append(dict(**report,original_HTTP_id=row['id'],original_HTTP_bytes=len(original),original_HTTP_sha256=H(original),original_job_id=job['id'],original_job_conclusion='failure',original_post_run_wrapper_refusal_preserved=True,original_completed_component_processes=6,original_members=pins))
 if artifact_id is None:assert contexts=={(c,o)for c in COMPILERS for o in ['O0','O2']}
 totals={k:sum(r['counts'][k]for r in reports)for k in reports[0]['counts']};assert totals['accepted_intervals']==9*len(reports)and totals['actual_leaf_packets']==222*len(reports)and totals['parent_observations']==72*len(reports)
 result=dict(status='ORIGINAL_NATIVE_COMPONENT_CONTEXT_AND_INDEPENDENT_THREE_SPECIES_PHYSICS_READ_PASS',actual_reader_source=reader,original_scientific_actor=SCI,original_run_id=RUN,original_workflow_and_jobs_failed=True,original_failed_jobs_not_relabelled_PASS=True,raw_data=DATA,raw_path=RAW,raw_sha256=SHA,variants=reports,source_dependency_sha256=source_pins,all_original_HTTP_members_crc_and_sha_read=True,all_selected_full_native_words_cross_context_exact=equal,cross_host_word_equality_is_observation_not_physical_budget_substitute=True,actual_original_component_processes=6*len(reports),actual_raw_counts=totals,original_missing_context_postcheck_now_passed_read_only=True,full_native_qualification_requires_four_readonly_gate_terminal_success=True,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,downloaded_binaries_executed=False,compiler_executions=0,model_executions=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k not in ['variants','source_dependency_sha256']},indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--artifact-id',type=int);a=p.parse_args();read(a.output,a.artifact_id)
