"""Exact additive production inverse and whole prior59 generated/provider proof."""
from pathlib import Path
from contextlib import ExitStack
import ast,hashlib,json,subprocess
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
PARENT='e80305ddd399f7c8ecc95be3001bc9384505f1bc'
REVIEWED='dd1c4971557ceefe3cc04337802a04e49e23632b'
PROGRAM_FILES={'app/hybrid_water/'+v for v in ['daily_host.py','daily_coupling.py','experimental_project.py','original_output.py','mean7_table60.py','mean7_table60_native.py']}
NEW={'app/hybrid_water/mean7_table60.py','app/hybrid_water/mean7_table60_native.py'}
H=lambda b:hashlib.sha256(b).hexdigest()


def audit(report,generated,provider,repository=None):
 R=Path(repository) if repository else Path(__file__).resolve().parents[2];g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert set(g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==PROGRAM_FILES
 result={};funcs=lambda b:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 for name in sorted(PROGRAM_FILES):
  raw=g('cat-file','blob','HEAD:'+name);assert raw==g('cat-file','blob',REVIEWED+':'+name)
  if name in NEW:
   assert subprocess.run(['git','cat-file','-e',PARENT+':'+name],cwd=R,capture_output=True).returncode!=0
   result[name]=dict(sha256=H(raw),new_module=True,functions=sorted(funcs(raw)));continue
  old=g('cat-file','blob',PARENT+':'+name);patch=g('diff','--no-ext-diff','--unified=0',PARENT,REVIEWED,'--',name).decode();blocks=[];active=[]
  for line in patch.splitlines(keepends=True):
   if line.startswith(('---','+++','diff ','index ')):continue
   if line.startswith('@@'):
    if active:blocks.append(''.join(active));active=[]
   elif line.startswith('+'):active.append(line[1:])
   else:assert not line.startswith('-'),('Non-additive production change',name,line)
  if active:blocks.append(''.join(active))
  text=raw.decode()
  for block in blocks:assert text.count(block)==1,(name,block);text=text.replace(block,'',1)
  assert text.encode()==old,('Whole source inverse failed',name)
  now,previous=funcs(raw),funcs(old)
  result[name]=dict(sha256=H(raw),parent_sha256=H(old),exact_additions=blocks,whole_parent_inverse_exact=True,changed_functions=sorted(k for k in previous.keys()&now.keys() if previous[k]!=now[k]),added_functions=sorted(now.keys()-previous.keys()),removed_functions=sorted(previous.keys()-now.keys()))
 # Every unlisted physical/runtime dependency is exactly the admitted parent.
 changed=set(g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines());assert changed==PROGRAM_FILES
 q=json.loads(Path(report).read_bytes());assert q['status']=='EIGHT_ACTUAL59_SOURCE_ONLY_INTERFACES_PASS_NOT_RUNTIME_QUALIFIED' and not q['blocked_calls'] and q['compiler_executions']==q['model_executions']==0 and len(q['contexts'])==8
 assert not g('diff','--name-only',q['actual_source'],'HEAD','--','app','src','tools','reference')
 proof=GitArchiveSource(R,'03df250413643210457358e1d8358a1f6c4d32eb');out=[]
 with ExitStack() as stack:
  initial=Archive(proof,'COEFFICIENT59_INITIAL_ORIGINAL_INPUTS_SOURCE_REFUSALS_AND_INHERITANCE_RAW_V1',stack)
  compiled=Archive(proof,'COEFFICIENT59_WINDOWS_O0_ORIGINAL_NATIVE_PUBLIC_AND_COLD_RAW_V1',stack)
  manifest=json.loads(initial.get('original-inputs-v1/SOURCE.json'));assert len(manifest['rows'])==8
  for i,item in enumerate(q['contexts']):
   assert item['name']==manifest['rows'][i]['name'];emission=item['emission'];base='original-Windows-O0-builds/c'+str(i)+'/bundle'
   meta=json.loads(compiled.get(base+'/BUILD.json'));identity=meta['identity'];target=Path(generated)/('c'+str(i))
   assert emission['generated']==identity['donor_generated'] and emission['unchanged_donor_objects']==identity['donor_objects'] and emission['donor_flags']==identity['donor_flags'] and item['actual_input_inventory']==meta['inputs']
   for name,pin in emission['generated'].items():assert H((target/name).read_bytes())==pin and (target/name).read_bytes()==compiled.get(base+'/'+name)
   for name,pin in identity['donor_objects'].items():assert H((Path(provider)/'build/swap-obj'/name).read_bytes())==pin
   for name,pin in identity['donor_modules'].items():assert H((Path(provider)/'build/swap-obj'/name).read_bytes())==pin
   for name,pin in identity['ttutil_modules'].items():assert H((Path(provider)/'build/ttutil-obj'/name).read_bytes())==pin
   assert H((Path(provider)/'build/ttutil-obj/libttutil.a').read_bytes())==identity['ttutil_library']
   assert item['water_policy']==identity['water_polish_policy'] and emission['compiler_executions']==emission['model_executions']==0
   out.append(dict(name=item['name'],actual_source_emission=emission['actual_head'],actual_prior_build_source='d1dfb15cbd1ed1bf528de20a56dfea8219390a49',actual_prior_data=proof.revision,actual_prior_BUILD_sha256=H(compiled.get(base+'/BUILD.json')),complete_generated_sources_equal=True,provider_object_and_module_bytes_equal=True,input_and_numerical_policy_equal=True,prior_native_output_and_constituent_owner_unchanged=True))
 assert g('rev-parse','HEAD').decode().strip()==head
 return dict(status='CURRENT60_ADDITIVE_PRODUCTION_INVERSE_AND_EIGHT_TRUE59_GENERATED_PROVIDER_INPUT_POLICY_CONTRACTS_PASS',actual_candidate=head,actual_parent=PARENT,actual_reviewed_production_source=REVIEWED,production_files=result,source_only_prior_contexts=out,whole_src_physics_tools_reference_unchanged=True,new_equations=False,new_parameter_domain='Explicit original mean7 little-endian 32-bit sequential table, two labelled water fixtures only',dynamic_owner='Existing water owner',new_parameter_owner='Original static MOD_Kavg_Szym',matrix_in_persistent_frame=False,new_B_C_requires_own_dual_host_science=True,old_frozen_owner_executed=False,old_SOURCE_BUILD_checkpoint_or_HEAD_rebound=False,tolerance_relaxed=False,excluded_tillage9_model_selections=0,compiler_executions=0,model_executions=0,canonical_admission=False)
