"""Independent original native HTTP custody; never execute downloaded code."""
import argparse,contextlib,copy,functools,hashlib,io,json,pathlib,subprocess,sys,zipfile,stat
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy39.retained import archive,WIN,UBUNTU
from tests.nomacro_energy44 import retained as old43
from tests.nomacro_energy46 import retained as old45
from tests.nomacro_energy47 import source,read_application,read_owner,read_codec,qualify,abi,fixtures
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
SCI='b0723e759cd7ce0b08be4061aa015a1caace2ab3';RUN=48339394624
archive=functools.lru_cache(maxsize=3)(archive)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def extract(body,root):
 # Stream every member to EOF: ZipExtFile verifies its original CRC there.
 # This avoids a second full decompression and multi-GB per-member allocations.
 z=zipfile.ZipFile(io.BytesIO(body));assert len(z.namelist())==len(set(z.namelist()));root.mkdir(exist_ok=False,parents=True);inventory={}
 for info in z.infolist():
  if info.is_dir():continue
  rel=pathlib.PurePosixPath(info.filename);assert not rel.is_absolute() and '..' not in rel.parts and '\\' not in info.filename and ':' not in info.filename and not stat.S_ISLNK(info.external_attr>>16);p=root/rel;assert p.resolve().is_relative_to(root.resolve());p.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();count=0
  with z.open(info) as source,p.open('xb') as target:
   for b in iter(lambda:source.read(8*1024*1024),b''):target.write(b);h.update(b);count+=len(b)
  assert count==info.file_size;inventory[info.filename]=dict(bytes=count,sha256=h.hexdigest(),original_CRC32=info.CRC)
 (root.parent/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').write_text(json.dumps(inventory,indent=2)+'\n');return z

def norm(x,keys):
 x=copy.deepcopy(x)
 for k in keys:x.pop(k,None)
 return x

def read(path,sha,api_path,output):
 scope=source.check();body=path.read_bytes();assert H(body)==sha;api=json.loads(api_path.read_bytes());assert api['source']==SCI and api['run']==RUN and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);entry=next(q for q in api['artifacts'] if q['digest']=='sha256:'+sha);assert entry['size_in_bytes']==len(body);output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(body,root)
 original=json.loads(z.read('RESULT.json'));sc=json.loads(z.read('SOURCE.json'));bm=json.loads(z.read('build/BUILD.json'));om=json.loads(z.read('owner/BUILD.json'));cm=json.loads(z.read('codec/BUILD.json'));assert original['actual_scientific_source']==sc['actual_source']==bm['actual_source']==om['actual_source']==cm['actual_source']==SCI;pin,opt=bm['compiler_sha256'],bm['optimization'];assert (pin,opt) in old43.PINS and pin==om['compiler_sha256']==cm['compiler_sha256'];expected_name='ENERGY47-'+('windows-latest' if pin==WIN else 'ubuntu-latest')+'-'+opt;assert entry['name']==expected_name
 assert bm['compiler_executions']==6 and om['compiler_executions']==4 and cm['compiler_executions']==3;assert len(bm['objects'])==95 and len(bm['reused_objects'])==90
 for folder,meta in [('build',bm),('owner',om),('codec',cm)]:
  for n,s in meta['objects'].items():assert H(z.read(folder+'/'+n))==s
  for n,s in meta.get('sources',{}).items():
   b=git('cat-file','blob',SCI+':'+n);assert s in [H(b),H(N(b)),H(N(b).replace(b'\n',b'\r\n'))]
   if n.endswith('.f90'):assert N((ROOT/n).read_bytes())==N(b)
  for call in meta['invocations']:
   assert call['returncode']==0
   if '-c' in call['argv']:assert '-'+opt in call['argv']
 for n,s in bm['runtime_sources'].items():
  b=git('cat-file','blob',SCI+':'+n);assert s in [H(b),H(N(b)),H(N(b).replace(b'\n',b'\r\n'))] and N((ROOT/n).read_bytes())==N(b)
 for n,s in bm['generated'].items():assert H(z.read('build/'+n))==s
 assert H(z.read('build/'+('energy47-donor.exe' if pin==WIN else 'energy47-donor')))==bm['donor_sha256'] and H(z.read('build/'+('day_kernel.exe' if pin==WIN else 'day_kernel')))==bm['kernel_sha256']
 raw=archive(old43.DATA,'integration/nomacro-energy43/RAW/ENERGY43_CURRENT_RAW_V1.zip','dc8fc9889e6b3ae613bd77400a449649caa892cda15bb73811e3c3bb5a67e7ae');previous_body=raw.read('native-main/'+old43.PINS[pin,opt]+'.zip');previous=zipfile.ZipFile(io.BytesIO(previous_body));assert previous.testzip() is None;pb=json.loads(previous.read('build/BUILD.json'));assert pb['actual_source']==old43.SCI and H(previous.read('build/BUILD.json'))==bm['original_B43_BUILD_sha256'];excluded={'runtime.o','observer.o','swap.o','swap_main.o','macropore.o','original_temperature43.o','mod_linear_mixture_sensible_storage.o','mod_reference_linear_solver.o','mod_soil_energy08.o','packet.o','mod_bare_surface_energy15.o'}
 for n in set(pb['objects'])-excluded:assert z.read('build/'+n)==previous.read('build/'+n)
 assert len(set(pb['objects'])-excluded)==82
 raw45=archive(old45.DATA,'integration/nomacro-energy45/RAW/ENERGY45_CURRENT_RAW_V1.zip',old45.SHA);aid45,sha45=old45.PINS[pin,opt];body45=raw45.read('native-main/'+aid45+'.zip');assert H(body45)==sha45;prev45=zipfile.ZipFile(io.BytesIO(body45));assert prev45.testzip() is None
 mapping=['mod_linear_mixture_sensible_storage.o','mod_reference_linear_solver.o','mod_soil_energy08.o','packet.o','mod_bare_surface_energy15.o']
 for i,n in enumerate(mapping):assert z.read('owner/'+str(i)+'.o')==z.read('codec/'+str(i)+'.o')==z.read('build/'+n)==prev45.read('build/'+str(i)+'.o')
 assert z.read('owner/5.o')==z.read('codec/5.o')==z.read('build/bare_atmosphere45.o');assert z.read('owner/owner47.o')==z.read('codec/owner47.o')==z.read('build/owner47.o') and z.read('codec/codec47.o')==z.read('build/codec47.o');assert om['reused_objects']['5.o']['original_actual_compilation_source']==SCI
 assert bm['numeric_product_BUILD_sha256']==H(z.read('owner/BUILD.json')) and cm['retained_owner_BUILD_sha256']==H(z.read('owner/BUILD.json')) and bm['original_heat_codec_BUILD_sha256']==H(z.read('codec/BUILD.json'));assert bm['retained_numeric_optimization']==bm['changed_E45_optimization']==opt
 abirow=json.loads(z.read('E45_ABI_IMPORTS.json'));assert abirow['actual_build_source']==SCI and abirow['actual_owner_compilation_source']==SCI and abirow['actual_BUILD_sha256']==H(z.read('build/BUILD.json'));nm=z.read('E45_ABI_IMPORTS.stdout');assert H(nm)==abirow['complete_nm_output_sha256'];imports=[s for s in nm.decode().splitlines() if 'mod_bare_atmosphere_soil45_MOD_trial_bare_atmosphere45' in s];assert len(imports)==1 and imports[0].startswith('owner47.o:')
 actual=dict(inputs.inventory(root/'scenario/case'));assert actual==bm['input_inventory']==dict(inputs.inventory(root/'build/producer-case'));roles=json.loads(z.read('scenario/INPUT_ROLES.json'));assert roles['controlled_inputs']==actual and roles['actual_emission_source']==SCI;before={n.removeprefix('build/producer-case/'):H(previous.read(n)) for n in previous.namelist() if n.startswith('build/producer-case/') and not n.endswith('/')};assert roles['original_inputs']==before and {n for n in actual if actual[n]!=before[n]}=={'swap.swp','283.met'}
 cfg=z.read('scenario/energy47.dat');assert cfg.splitlines()==[b'ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1',b'0',b'0 15 15 15 15 15',b'15 15',b'2',b'18000000 25920000 0.15 0.98 5.67e-8 432000 0.01 15',b'EXPLICIT_CONTROL_NOT_HISTORICAL_OR_FIELD'];assert H(cfg)==roles['forcing_sha256'];switches=inputs.switches((root/'scenario/case/swap.swp').read_text(encoding='cp1252'));assert switches['SWTILL']==switches['SWMACRO']==0
 recovered_fixture=fixtures.recover(output/'recovered-fixture46',pin,opt);assert recovered_fixture==json.loads(z.read('fixture46/RETAINED_NATIVE_FIXTURE.json'))
 fresh_owner=read_owner.read(root/'owner-probe',output/'recovered-fixture46',output/'OWNER_INDEPENDENT.json');assert norm(fresh_owner,['actual_reader_source'])==norm(json.loads(z.read('owner-probe/INDEPENDENT.json')),['actual_reader_source'])
 fresh_codec=read_codec.read(root/'codec-trial',root/'owner-probe',root/'codec',output/'CODEC_INDEPENDENT.json');assert norm(fresh_codec,['actual_reader_source'])==norm(json.loads(z.read('CODEC_INDEPENDENT.json')),['actual_reader_source'])
 fresh=read_application.inspect(root/'full',output/'FULL_INDEPENDENT.json');assert norm(fresh,['actual_reader_source','read_seconds'])==norm(json.loads(z.read('FULL_INDEPENDENT.json')),['actual_reader_source','read_seconds'])
 saved=qualify.qualify(root/'build',root/'scenario/case',root/'scenario/energy47.dat',root/'full',root/'FULL_INDEPENDENT.json',root/'cold',root/'probe',output/'state-audit',root/'suite/pending-native');assert norm(saved,['actual_reader_source'])==norm(json.loads(z.read('suite/RESULT.json')),['actual_reader_source'])
 policy=json.loads(z.read('policy/RESULT.json'));assert policy['actual_source']==policy['actual_E45_compilation_source']==SCI and policy['compiler_sha256']==pin and policy['optimization']==opt and policy['compiler_executions']==2 and policy['model_executions']==policy['numerical_parents']==0;assert H(z.read('policy/STDOUT.txt'))==policy['stdout_sha256'] and z.read('policy/STDOUT.txt').split()==[b'POLICY47_ZERO_PARENT_TYPED_REFUSALS',b'4'] and not z.read('policy/STDERR.txt')
 answer=dict(status='ORIGINAL_NATIVE_HTTP_ACTUAL_COMPILER_PRODUCTS_FRESH_FULL_ENERGY_ALL_CELLS_ALL_PARENTS_COMPLETE_COLD_ROLLBACK_PASS',actual_reader_source=scope['actual_source'],original_scientific_source=SCI,original_scientific_run=RUN,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,actual_fresh_full_energy=fresh,actual_fresh_state_proof=saved,default_mode_observed_parent_records_byte_exact=fresh_owner['actual_observed_parent_records'],complete_codec_snapshot_and_all_word_roles_exact=True,old82_water_and5_numeric_product_byte_reuse_checked=True,old_direct_E45_ABI_callers_reused=False,actual_compile_link_executions=15,no_downloaded_binary_executed=True,compiler_executions=0,model_executions=0,old_original_periods_executed=0,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(output/'RESULT.json').write_text(json.dumps(answer,indent=2)+'\n');print({k:v for k,v in answer.items() if not k.startswith('actual_fresh')});return answer
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['path','api','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--sha',required=True);a=p.parse_args();read(a.path,a.sha,a.api,a.output)
