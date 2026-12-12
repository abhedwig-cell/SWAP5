"""Fresh independent original native63 physics, actual source and full own state."""
import argparse,fnmatch,hashlib,io,json,re,struct,subprocess,sys,zipfile
from decimal import localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science63.read import variant
from tests.nomacro_science63.physics import ideal_sequence
SCI='ef125d4aae16dbc8f2c21640d106c6783e35717d';RUN=48689017362
DATA='4fd8b66ef47b4e277e2161cdbe2d2c21a8726027';RAW='integration/nomacro-science63/RAW/SCIENCE63_ORIGINAL_NATIVE_HTTP_V1.zip';SHA='c12d950f52241eac5b7e52f2fc4f3f736a1f7c9cd9b174ef03793320612dccba';H=lambda b:hashlib.sha256(b).hexdigest()
COMPILERS={'windows-latest':'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','ubuntu-latest':'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def ensure(actor):
 if subprocess.run(['git','cat-file','-e',actor+'^{commit}'],cwd=ROOT,capture_output=True).returncode:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',actor],cwd=ROOT,check=True)
class View:
 def __init__(self,z,p='component'):self.z=z;self.prefix=p
 def __truediv__(self,name):return View(self.z,self.prefix+'/'+str(name))
 @property
 def name(self):return self.prefix.rsplit('/',1)[-1]
 def read_bytes(self):return self.z.read(self.prefix)
 def read_text(self):return self.read_bytes().decode().replace('\r\n','\n')
 def glob(self,pattern):
  prefix=self.prefix+'/'
  return[View(self.z,name)for name in self.z.namelist()if name.startswith(prefix)and'/'not in name[len(prefix):]and fnmatch.fnmatchcase(name[len(prefix):],pattern)]

def validate_method():
 record=json.loads((ROOT/'tests/nomacro_science63/NATIVE_READER_DERIVATION_V1.json').read_bytes());ensure(record['actual_local_reader_source']);current=git('show','HEAD:tests/nomacro_science63/read.py').decode();original=git('show',record['actual_local_reader_source']+':tests/nomacro_science63/read.py').decode()
 def body(text):start=text.index('def variant(');end=text.index('\ndef main(',start);return text[start:end]
 assert body(current)==body(original)and H(body(current).encode())==record['pure_complete_physical_predicate_sha256']
 assert 'SCI'not in body(current)and'git('not in body(current)

def read(output):
 assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip();ensure(DATA);ensure(SCI);validate_method()
 base='cb6928a858e0c40d606ea375a5511f6a0a417408';ensure(base);git('merge-base','--is-ancestor',base,SCI)
 query=json.loads(git('show',SCI+':tests/nomacro_science63/READONLY_STOCK_QUERY_INVERSE_V1.json'));old=git('show',base+':'+query['path']);body=git('show',SCI+':'+query['path']);assert H(old)==query['baseline_sha256']
 for insertion in query['insertions']:
  b=insertion.encode();assert body.count(b)==1;body=body.replace(b,b'',1)
 assert body==old
 for row in git('diff','--name-status',base,SCI).decode().splitlines():
  kind,name=row.split('\t')
  if name==query['path']:assert kind=='M'
  else:assert kind=='A'and(name.startswith(('tests/nomacro_science63/','integration/nomacro-science63/'))or name in ['src/process/mod_surface_gas_energy63.f90','.github/workflows/nomacro-science63.yml'])
 raw=git('show',DATA+':'+RAW);assert H(raw)==SHA;outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None;mf=json.loads(outer.read('MANIFEST.json'));assert mf['scientific_actor']==SCI and mf['original_run_id']==RUN and mf['all_four_workflow_jobs_terminal_success']and not mf['native_four_qualified']
 for name,pin in mf['files'].items():b=outer.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
 api=json.loads(outer.read('ORIGINAL_NATIVE_ARTIFACTS_API_V1.json'))['artifacts'];jobs=json.loads(outer.read('ORIGINAL_NATIVE_JOBS_API_V1.json'))['jobs'];assert len(api)==len(jobs)==4 and all(j['run_id']==RUN and j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 contract=json.loads(git('show',SCI+':integration/nomacro-science63/CONTRACT.json'));derivation=json.loads(git('show',SCI+':tests/nomacro_science63/NATIVE_DERIVATION_V1.json'));contexts=set();reports=[];source_pins={};images={};equal=True
 with localcontext()as context:
  context.prec=100;roots={c['cells']:ideal_sequence(contract,c)for c in contract['cases']}
  for row in api:
   match=re.fullmatch(r'SCIENCE63-(windows-latest|ubuntu-latest)-(O0|O2)',row['name']);assert match;platform,opt=match.groups();compiler=COMPILERS[platform];assert row['workflow_run']['head_sha']==SCI and row['workflow_run']['id']==RUN
   job=next(j for j in jobs if j['name']==f'qualification ({platform}, {opt})');assert job['conclusion']=='success'
   body=outer.read('original-http/'+str(row['id'])+'.zip');assert len(body)==row['size_in_bytes']and H(body)==row['digest'][7:];native=zipfile.ZipFile(io.BytesIO(body));assert native.testzip() is None and len(native.namelist())==len(set(native.namelist()));members={}
   for name in native.namelist():
    b=native.read(name);members[name]=dict(bytes=len(b),sha256=H(b))
    if name.startswith('component/N')and name.endswith('.bin')and len(b)>=24 and struct.unpack_from('<q',b)[0]==0x5335534745303633:
     if name in images:equal=equal and images[name]==b
     else:images[name]=b
   source=json.loads(native.read('SOURCE.json'));assert source['actual_source']==SCI and source['baseline']=='cb6928a858e0c40d606ea375a5511f6a0a417408'and source['all_old_source_entries_literal_after_exact_readonly_stock_query_inverse']and not source['old_closed_owners_executed']
   for name,pin in source['source_files'].items():
    b=native.read('SOURCE_SNAPSHOT/'+name);assert H(b)==pin and b==git('show',SCI+':'+name);source_pins[name]=pin
    if name not in derivation['mutable_metadata_exceptions']:assert b==git('show','HEAD:'+name),('Changed actual compiled/physical/observer dependency',name)
   build=json.loads(native.read('component/BUILD.json'));producer=json.loads(native.read('component/RESULT.json'));top=json.loads(native.read('RESULT.json'));execution=json.loads(native.read('component/EXECUTION.json'))
   assert build['actual_source']==producer['actual_source']==top['actual_source']==SCI and build['optimization']==producer['optimization']==top['optimization']==opt
   assert build['compiler_sha256']==compiler and build['actual_compile_units']==12 and build['flags']==['-'+opt,'-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all']and'actual_module_object_provider'not in build
   assert len(build['commands'])==2 and all(v['returncode']==0 for v in build['commands'])and len(execution)==8 and all(v['returncode']==0 for v in execution)
   assert top['component_processes']==producer['component_processes']==8 and top['accepted_profile_intervals']==producer['accepted_coupled_intervals']==32 and top['actual_direct_retry_leaf_packets']==656 and not top['producer_qualified']and not top['whole_SWAP_energy_qualified']and producer['original_model_periods']==producer['excluded_pair_actual_selections']==0
   for name,pin in build['source_sha256'].items():
    basename=name.replace('\\','/').rsplit('/',1)[-1];b=native.read('component/source/'+basename);assert H(b)==pin;paths=[p for p in source['source_files']if p.rsplit('/',1)[-1]==basename];assert len(paths)==1 and b==native.read('SOURCE_SNAPSHOT/'+paths[0])
   cases=[variant(View(native),contract,c,roots[c['cells']],build,producer)for c in contract['cases']];key=(compiler,opt);assert key not in contexts;contexts.add(key)
   counts={k:sum(c['counts'][k]for c in cases)for k in cases[0]['counts']};assert counts['accepted_intervals']==32 and counts['actual_leaf_packets']==656
   reports.append(dict(original_HTTP_id=row['id'],original_HTTP_bytes=len(body),original_HTTP_sha256=H(body),original_job_id=job['id'],original_job_conclusion='success',compiler_sha256=compiler,optimization=opt,actual_source=SCI,original_members=members,cases=cases,counts=counts,actual_executable_sha256=H(native.read('component/surface-gas63.exe'))))
 assert contexts=={(c,o)for c in COMPILERS.values()for o in ['O0','O2']};counts={k:sum(v['counts'][k]for v in reports)for k in reports[0]['counts']};assert counts['accepted_intervals']==128 and counts['actual_leaf_packets']==2624
 result=dict(status='INDEPENDENT_NATIVE_FOUR_COMPLETE_SURFACE_ATMOSPHERE_WATER_ICE_GAS_ENERGY_AND_ATOMIC_OWN_STATE_PASS',actual_reader_source=reader,original_scientific_actor=SCI,original_run_id=RUN,original_all_four_jobs_terminal_success=True,raw_data=DATA,raw_path=RAW,raw_sha256=SHA,variants=reports,actual_counts=counts,actual_original_component_processes=32,actual_original_compile_link_commands=8,source_dependency_sha256=source_pins,all_original_HTTP_members_crc_and_sha_read=True,all_four_full_parent_native_words_exact_observation=equal,cross_host_word_equality_not_physical_budget_substitute=True,bounded_native_four_qualified=True,general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,universal_private_water_crop_rollback_qualified=False,compiler_executions=0,model_executions=0,old_closed_owner_executed=False,old_owner_HEAD_projected=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k not in ['variants','source_dependency_sha256']},indent=2));return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);read(parser.parse_args().output)
