"""Original native HTTP, actual compilation receipts and fresh full open energy."""
import argparse,contextlib,copy,functools,hashlib,io,json,pathlib,struct,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy42 import retained,reference
from tests.nomacro_energy39 import retained as closed
from tests.nomacro_energy40.retained import PINS as ATMOS_PINS
from tests.nomacro_energy34.retained import PINS as OPEN_PINS
H=lambda b:hashlib.sha256(b).hexdigest();archive=functools.lru_cache(maxsize=5)(retained.archive)
SCI='325861eae56d00f845084dc7554a051a793d59cd';RUN=48265356466

def g(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r

def joint(path,index):
 current=None
 for line in path.read_text().splitlines():
  if line.startswith('CASE '):current=int(line.split()[1])
  elif current==index and line.startswith('JOINT '):return list(map(float,line.split()[1:]))
 raise AssertionError('missing actual control')

def read(path,sha,output):
 assert not g('status','--porcelain=v1','--untracked-files=all')
 body=path.read_bytes();assert H(body)==sha;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(body,root)
 api=json.loads((ROOT/'integration/nomacro-energy42/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(q for q in api['artifacts'] if q['digest']=='sha256:'+sha)
 assert len(body)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==api['source']==SCI and api['run']==RUN and len(api['jobs'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 bm=json.loads((root/'build/BUILD.json').read_bytes());scope=json.loads((root/'SOURCE.json').read_bytes());result=json.loads((root/'RESULT.json').read_bytes());reused=json.loads((root/'retained/REUSED.json').read_bytes())
 assert bm['actual_source']==scope['actual_head']==result['actual_scientific_source']==result['actual_build_source']==result['actual_reader_source']==SCI
 assert scope['baseline']=='933d029997a8800e33faa0ff87b1ac5b0aa60b5c' and not scope['old_owner_HEAD_projected']
 pin,opt=bm['compiler_sha256'],bm['optimization'];assert len(bm['reused_objects'])==9 and len(bm['objects'])==11 and bm['compiler_executions']==3 and bm['all_retained_products_match_requested_optimization'] and bm['retained_product_optimizations']==['-'+opt]
 for n,sha_unit in bm['objects'].items():assert H((root/'build'/n).read_bytes())==sha_unit
 for n,sha_source in bm['sources'].items():
  b=g('cat-file','blob',SCI+':'+n);assert sha_source in (H(b),H(b.replace(b'\n',b'\r\n'))) and b==g('cat-file','blob','HEAD:'+n)
 commands=bm['commands'];assert len(commands)==3 and commands==json.loads((root/'build/COMMANDS.json').read_bytes())
 for i in [0,1]:assert '-c' in commands[i] and '-'+opt in commands[i]
 exe='atmosphere42.exe' if pin==retained.WIN else 'atmosphere42';assert H((root/'build'/exe).read_bytes())==bm['executable_sha256']
 raw=archive(closed.DATA,'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip','517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb');aid32=closed.PINS[(pin,opt)];b32=raw.read('native/'+aid32+'.zip');z32=zipfile.ZipFile(io.BytesIO(b32));assert z32.testzip() is None;cm=json.loads(z32.read('energy32/primitive/BUILD.json'))
 assert cm['actual_source']==closed.SCI32 and cm['compiler_sha256']==pin and cm['optimization']==opt and len(cm['invocations'])==9 and all(c['returncode']==0 for c in cm['invocations'])
 assert H(z32.read('energy32/primitive/BUILD.json'))==reused['closed']['original_BUILD_sha256']
 for i,(source,source_hash) in enumerate(list(cm['sources'].items())[:6]):
  name=str(i)+'.o';r=bm['reused_objects'][name];old=z32.read('energy32/primitive/'+name)
  assert old==(root/'build'/name).read_bytes() and H(old)==cm['objects'][name]==r['sha256']
  assert r['selected_actual_compilation_source']==cm['actual_source'] and r['selected_unit_source']==source and r['actual_flags']==cm['flags'] and r['actual_BUILD_sha256']==H(z32.read('energy32/primitive/BUILD.json'))
  command=cm['invocations'][i]['argv'];assert '-c' in command and '-'+opt in command and command[command.index('-c')+1].replace('\\','/').endswith(source)
  b=g('cat-file','blob',cm['actual_source']+':'+source);assert source_hash in (H(b),H(b.replace(b'\n',b'\r\n'))) and b==g('cat-file','blob','HEAD:'+source)
 old=archive(retained.DATA,'integration/nomacro-energy40/RAW/ENERGY40_CURRENT_RAW_V1.zip','0a7e098ad4e89a159531585685f53c84983254a45ce2898d6bd6959449f38a00');aid40=retained.PINS[(pin,opt)];b40=old.read('native-main/'+aid40+'.zip');z40=zipfile.ZipFile(io.BytesIO(b40));assert z40.testzip() is None;ob=json.loads(z40.read('build/BUILD.json'))
 assert ob['actual_source']==retained.SCI and ob['compiler_sha256']==pin and ob['optimization']==opt and H(z40.read('build/BUILD.json'))==reused['actual_application_BUILD_sha256']
 for name in ['open_water33.o','atmosphere39.o','observer.o']:
  r=bm['reused_objects'][name];b=z40.read('build/'+name);assert b==(root/'build'/name).read_bytes() and H(b)==ob['objects'][name]==r['sha256'] and r['actual_B40_BUILD_sha256']==H(z40.read('build/BUILD.json'))
  source=r['selected_unit_source'];assert g('cat-file','blob',r['selected_actual_compilation_source']+':'+source)==g('cat-file','blob','HEAD:'+source)
 for name in ['mod_soil_energy08.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod']:assert z32.read('energy32/primitive/'+name)==z40.read('build/'+name)==(root/'build'/name).read_bytes()
 # Establish actual compiler invocations for each of the three remaining
 # products, rather than inheriting an ambiguous old borrower source label.
 raw39=archive('e24154f9aa7dae36df4e961ef21a467e2eeb4d1e','integration/nomacro-energy39/RAW/ENERGY39_CURRENT_RAW_V1.zip','a39fc3e92987197aee783ce786993d4d429ccabbd330d9a50e57a76ea449393f');aid39=ATMOS_PINS[(pin,opt)][1];b39=raw39.read('native-main/'+aid39+'.zip');z39=zipfile.ZipFile(io.BytesIO(b39));am=json.loads(z39.read('build/BUILD.json'));assert z39.testzip() is None
 assert z39.read('build/6.o')==(root/'build/atmosphere39.o').read_bytes() and am['actual_source']==bm['reused_objects']['atmosphere39.o']['selected_actual_compilation_source'] and am['flags']==bm['reused_objects']['atmosphere39.o']['actual_flags']
 assert '-c' in am['commands'][0] and any(str(x).replace('\\','/').endswith('src/process/mod_atmosphere_phase_soil39.f90') for x in am['commands'][0])
 raw33=archive('9d0b55807653867ade6559c19c6e2e88c7bcea40','integration/nomacro-energy33/RAW/ENERGY33_CURRENT_RAW_V1.zip','0881b9ec1a2283954a33e915ebee583ecddb5d806333d397f7b55a18b1360fda');aid33=OPEN_PINS[(pin,opt)][1];z33=zipfile.ZipFile(io.BytesIO(raw33.read('native/'+aid33+'.zip')));assert z33.testzip() is None;pm=json.loads(z33.read('energy33/BUILD.json'))
 assert z33.read('energy33/2.o')==(root/'build/open_water33.o').read_bytes() and pm['actual_source']==bm['reused_objects']['open_water33.o']['selected_actual_compilation_source'] and pm['flags']==bm['reused_objects']['open_water33.o']['actual_flags']
 assert any('-c' in v['argv'] and any(str(x).replace('\\','/').endswith('src/process/mod_open_water_phase33.f90') for x in v['argv']) and v['returncode']==0 for v in pm['invocations'])
 assert '-c' in ob['commands'][0] and any(str(x).replace('\\','/').endswith('tests/nomacro_energy40/observer.f90') for x in ob['commands'][0]) and bm['reused_objects']['observer.o']['selected_actual_compilation_source']==ob['actual_source'] and bm['reused_objects']['observer.o']['actual_flags']==ob['new_owner_flags']
 # Actual raw cases and complete physical component bodies are pinned to SCI.
 cases=(root/'trial/SCENARIOS.json').read_bytes();assert cases.replace(b'\r\n',b'\n')==g('cat-file','blob',SCI+':tests/nomacro_energy42/CASES_PROSPECTIVE.json')
 catalog=json.loads(cases);v1=json.loads(g('cat-file','blob',SCI+':tests/nomacro_energy42/CASES_PROSPECTIVE_V1.json'));assert catalog['cases'][:34]==v1['cases'] and len(catalog['cases'])==35
 with contextlib.redirect_stdout(io.StringIO()):fresh=reference.read(root/'trial',output/'FRESH_INDEPENDENT.json')
 for k,v in norm(fresh).items():assert result[k]==v
 assert fresh['positive_cases']==13 and fresh['negative_cases']==22
 oldzip=output/'old39';oldzip.mkdir();(oldzip/'STDOUT.txt').write_bytes(z39.read('trial/STDOUT.txt'))
 a=joint(root/'trial/STDOUT.txt',35);b=joint(oldzip/'STDOUT.txt',10);assert len(a)==22 and len(b)==18 and struct.pack('<18d',*a[:18])==struct.pack('<18d',*b)
 r=dict(status='ORIGINAL_NATIVE_HTTP_OPEN_RADIATIVE_PHASE_SOIL_ALL_ACTUAL_PARENT_FULL_ENERGY_DENSE_GRAPH_AND_NINE_REAL_COMPILER_PRODUCTS_PASS',actual_reader_source=g('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=RUN,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,positive_cases=fresh['positive_cases'],negative_cases=fresh['negative_cases'],actual_initial_parents=fresh['actual_initial_parents'],actual_soil_parents=fresh['actual_soil_parents'],actual_open_phase_parents=fresh['actual_open_phase_parents'],maximum_soil_cell_J_cm2=fresh['maximum_soil_cell_J_cm2'],maximum_open_parent_energy_J_m2=fresh['maximum_open_parent_energy_J_m2'],maximum_whole_external_energy_J_m2=fresh['maximum_whole_external_energy_J_m2'],retained_products=9,new_compile_link_invocations=3,original_E32_actual_compilation_source=cm['actual_source'],original_open_phase_compilation_source=pm['actual_source'],original_atmosphere_compilation_source=am['actual_source'],original_serializer_compilation_source=ob['actual_source'],all_nine_products_original_compiler_invocations_and_bytes_verified=True,old_zero_open_E39_all18_fields_bit_exact=True,all_input_bytes_observer_neutrality_failed_default_and_full_retry_exact=True,compiler_executions=0,model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.path,a.sha,a.output)
