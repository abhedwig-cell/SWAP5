"""Independent original native HTTP custody and full energy, never execute ZIP code."""
import argparse,copy,hashlib,io,json,pathlib,stat,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48 import source,reference,read_owned,cache_fixture
from tests.nomacro_energy48.portable import DATA,SCI
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
SOURCE='2213abea6633fb591f7e2745def1695195586879';RUN=48386455981
def norm(v):
 # JSON object keys are strings. Compare persisted scientific reports after
 # the same JSON representation, retaining every scientific value and role.
 v=json.loads(json.dumps(v));v.pop('actual_reader_source',None);return v
def read(path,sha,api_path,output):
 scope=source.check();body=path.read_bytes();assert H(body)==sha;api=json.loads(api_path.read_bytes());assert api['source']==SOURCE and api['run']==RUN and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success'for j in api['jobs']);entry=next(r for r in api['artifacts']if r['digest']=='sha256:'+sha);assert entry['size_in_bytes']==len(body)and entry['workflow_run']['head_sha']==SOURCE and entry['workflow_run']['id']==RUN;z=zipfile.ZipFile(io.BytesIO(body));assert len(z.namelist())==len(set(z.namelist()));output.mkdir(exist_ok=False,parents=True);native=output/'native';native.mkdir();inventory={}
 for info in z.infolist():
  if info.is_dir():continue
  rel=pathlib.PurePosixPath(info.filename);assert not rel.is_absolute()and'..'not in rel.parts and'\\'not in info.filename and':'not in info.filename and not stat.S_ISLNK(info.external_attr>>16);p=native/rel;assert p.resolve().is_relative_to(native.resolve());p.parent.mkdir(parents=True,exist_ok=True);b=z.read(info);p.write_bytes(b);inventory[info.filename]=dict(bytes=len(b),sha256=H(b),original_CRC32=info.CRC)
 (output/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').write_bytes(ENC(inventory));original=json.loads(z.read('RESULT.json'));sc=json.loads(z.read('SOURCE.json'));bm=json.loads(z.read('build/BUILD.json'));assert original['actual_source']==sc['actual_source']==bm['actual_source']==SOURCE;assert bm['compiler_executions']==original['compile_link_executions']==10 and len(bm['invocations'])==10 and all(c['returncode']==0 for c in bm['invocations']);assert original['status']=='CURRENT_NATIVE48_COMPONENT_OWNER_COLD_REAL_REFUSAL_FULL_ENERGY_PASS_BOUNDED';pin,opt=bm['compiler_sha256'],bm['optimization'];assert original['compiler_sha256']==pin and original['optimization']==opt
 index=json.loads(source.git('cat-file','blob',DATA+':integration/nomacro-energy48/RETAINED/NATIVE_PRODUCTS_V1.json'));view=next(r for r in index['product_views']if r['compiler_sha256']==pin and r['optimization']==opt);small=source.git('cat-file','blob',DATA+':'+view['path']);assert H(small)==view['sha256'];old=zipfile.ZipFile(io.BytesIO(small));assert old.testzip()is None;custody=json.loads(old.read('PRODUCT_VIEW.json'));assert custody==bm['original_product_custody']and view==bm['original_product_view']and custody['original_source']==SCI
 assert entry['name']=='ENERGY48-'+('windows-latest'if pin.startswith('863582')else'ubuntu-latest')+'-'+opt
 assert len(bm['retained_products'])==12
 for name,p in bm['retained_products'].items():
  b=old.read(p['original_HTTP_member']);assert H(b)==p['sha256']and p['original_source']==SCI
  for folder in ['shared','component','owned']:assert z.read('build/'+folder+'/'+name)==b
 for name,p in bm['retained_interfaces'].items():assert z.read('build/shared/'+name)==old.read(p['original_HTTP_member'])and H(z.read('build/shared/'+name))==p['sha256']
 for unit,pinrow in bm['sources'].items():
  b=source.git('cat-file','blob',SOURCE+':'+unit);assert pinrow in [H(b),H(b.replace(b'\n',b'\r\n'))]and source.git('cat-file','blob','HEAD:'+unit)==b
 for call in bm['invocations']:
  assert '-'+opt in call['argv']and '-fno-fast-math'in call['argv']and'-ffp-contract=off'in call['argv']
 for label,exe in [('component','terminal48'),('owned','owner48')]:
  meta=json.loads(z.read('build/'+label+'/BUILD.json'));assert meta['actual_source']==SOURCE and meta['compiler_sha256']==pin and meta['optimization']==opt
  for name,expected in meta['objects'].items():assert H(z.read('build/'+label+'/'+name))==expected
  assert H(z.read('build/'+label+'/'+exe+('.exe'if pin.startswith('863582')else'')))==meta['executable_sha256']
 fresh_component=reference.read(native/'component',output/'FRESH_COMPONENT_INDEPENDENT.json');assert norm(fresh_component)==norm(json.loads(z.read('COMPONENT_INDEPENDENT.json')))==norm(original['component'])
 cache_fixture.fixture(native/'component',output/'FRESH_CACHE_FIXTURE')
 for i in [1,2]:
  for name in [f'CACHE48-{i}.bin',f'ORIGINAL48-{i}-GNU.bin']:assert(output/'FRESH_CACHE_FIXTURE'/name).read_bytes()==z.read('cache-fixture/'+name)
  assert z.read(f'cache-proof/CACHE48-{i}-GNU.bin')==z.read(f'component/CASE48-{i}-observed.bin')
 cp=json.loads(z.read('cache-proof/EXECUTION.json'));assert cp['returncode']==cp['model_calls']==cp['compiler_calls']==0 and cp['actual_build_source']==cp['actual_execution_source']==SOURCE
 fresh_owned=read_owned.read(native/'owned',native/'component',native/'cache-fixture',output/'FRESH_OWNED_INDEPENDENT.json');assert norm(fresh_owned)==norm(json.loads(z.read('OWNED_INDEPENDENT.json')))==norm(original['owner'])
 result=dict(status='ORIGINAL_NATIVE48_HTTP_FRESH_100_DIGIT_FULL_ORIGIN_ALL_PARENTS_CACHE_WORDS_COLD_REAL_REFUSAL_RETRY_PASS',actual_reader_source=scope['actual_source'],original_scientific_source=SOURCE,original_scientific_run=RUN,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,original_HTTP_bytes=len(body),original_HTTP_members=len(inventory),compiler_sha256=pin,optimization=opt,actual_compile_link_executions=10,exact_original_numerical_products=12,old_numerical_compiles=0,actual_fresh_component=fresh_component,actual_fresh_owned=fresh_owned,complete_original_GNU_phase_records_and_words_exact=True,no_downloaded_binary_executed=True,compiler_executions=0,model_executions=0,original_periods_repeated=0,native_four_contexts_qualified=False,actual_original_water_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if k not in ['actual_fresh_component','actual_fresh_owned']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['path','api','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--sha',required=True);a=p.parse_args();read(a.path,a.sha,a.api,a.output)
