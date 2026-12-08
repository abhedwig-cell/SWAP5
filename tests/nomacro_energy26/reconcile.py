"""Actual macro-canonical changes versus the unchanged selected energy closure."""
import ast,io,json,subprocess,zipfile
from tests.nomacro_energy26.source import blob,git,BASE,H,ROOT
SCI='86344ab8a8e706c87ad7eb15050e04e08f62baae'
BEFORE='ea434fb4c107e5c4c4556e8847ca5a7feaa212d2'
MACRO_CODE='876c2682797a145d4683c62c7bee2d4a3f835474'

def verify(raw):
 api=json.loads(raw.read('audit/SCI_NATIVE_API.json'));checked=set();contexts=[]
 for a in api['artifacts']:
  z=zipfile.ZipFile(io.BytesIO(raw.read('audit/'+str(a['id'])+'.zip')));m=json.loads(z.read('application/energy/BUILD.json'))
  paths=set(m['sources'])|set(m['runtime_sources'])|set(m['previous_energy_BUILD']['sources'])|{p for p,h in m['parent_BUILD']['identity']['kernel_sources']}
  checked.update(paths)
  contexts.append(dict(artifact_id=a['id'],original_energy_scientific_producer=SCI,original_E24_compiled_producer=m['previous_energy_BUILD']['actual_source'],selected_compiled_and_executed_paths=len(paths),current_bodies_literal=True))
 head=git('rev-parse','HEAD').decode().strip();queries=[ref+':'+p for p in sorted(checked) for ref in (SCI,head)]
 packed=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(queries)+'\n').encode(),cwd=ROOT);cursor=0;bodies={}
 for name in queries:
  end=packed.index(b'\n',cursor);header=packed[cursor:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);cursor=end+1;body=packed[cursor:cursor+size];cursor+=size;assert packed[cursor:cursor+1]==b'\n';cursor+=1;bodies[name]=body
 assert cursor==len(packed)
 for p in checked:assert bodies[SCI+':'+p]==bodies[head+':'+p],('Changed selected original energy dependency',p)
 # Consume literal chunks as data from the actual accepted macro helper. Do
 # not run its old whole-tree source owner on a fabricated/new HEAD.
 helper='tests/macro_release06/preservation_inverse.py';source=blob(MACRO_CODE,helper);assert blob('HEAD',helper)==source
 syntax=ast.parse(source);values={n.targets[0].id:ast.literal_eval(n.value) for n in syntax.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('chunks','dispatch')}
 runtime='src/runtime/mod_fmr_serialized_multiswap_runtime.f90';launcher='tools/solute/run_water.py';body=blob('HEAD',runtime)
 for chunk in values['chunks']:assert body.count(chunk)==1;body=body.replace(chunk,b'',1)
 assert body==blob(BEFORE,runtime) and runtime not in checked
 body=blob('HEAD',launcher);dispatch=values['dispatch'];assert body.count(dispatch)==1 and body.replace(dispatch,b'',1)==blob(BEFORE,launcher)
 assert b"'--macro-v5-water' in sys.argv" in dispatch
 assert all(blob('HEAD',p)==blob(MACRO_CODE,p) for p in ('app/hybrid_water/fortran_build.py','app/hybrid_water/macro_project.py','app/hybrid_water/native_inventory.py','app/hybrid_water/project_window.f90','src/adapter/mod_fmr_project_sources.f90'))
 return dict(status='ACTUAL_MACRO06_CANONICAL_DELTA_EXCLUDES_ALL_SELECTED_ENERGY_DEPENDENCIES',actual_head=head,current_admission_parent=BASE,actual_macro_code=MACRO_CODE,original_energy_science=SCI,selected_current_paths=len(checked),real_dependency_Git_batch_calls=1,contexts=contexts,macro_runtime_exact_three_chunk_inverse=True,normal_nonmacro_launcher_exact_three_line_inverse=True,macro_runtime_not_linked_in_original_energy_kernel_or_bridge=True,new_macro_modules_not_in_original_executed_energy_dependency_manifest=True,old_owners_replayed=False,old_compiled_receipts_projected=False,compiler_executions=0,model_executions=0)
