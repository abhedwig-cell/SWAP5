"""Independent current rollback bytes through exact checked old reader operations."""
import ast,json,struct
from tests.nomacro_energy25 import read_http as previous
from tests.nomacro_energy26.rollback import driver
from app.soil_energy24.render_original import transform,H
SCI='86344ab8a8e706c87ad7eb15050e04e08f62baae'

def read(z,old,build,output):
 output.mkdir(exist_ok=False);source=(previous.ROOT/'tests/nomacro_energy25/read_http.py').read_text();fn=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='read');node=next(n for n in fn.body if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='bottom');body=('\n'.join(source.splitlines()[node.lineno-1:node.end_lineno])+'\n');body='\n'.join(row[1:] for row in body.splitlines())+'\n'
 pairs=[("prefix='bottom'+str(bottom)+'/'","prefix='rollback/bottom'+str(bottom)+'/'",1),("assert H(z.read(prefix+'RESULT.json'))==r['bottom_results'][str(bottom)]","assert br==r['rollback']['bottoms'][str(bottom)]",1),("H(old.read('native/energy/BUILD.json'))","H(z.read('application/energy/BUILD.json'))",1),("H(z.read('bottom1/RESULT.json'))","H(z.read('rollback/bottom1/RESULT.json'))",1)]
 body,inverse=transform(body.encode(),pairs,'Literal independent original E25 private-vector/descriptor/poison/retry and fresh energy checks, applied to current actual E26 fixture and archive locations; no old source owner run.')
 r=json.loads(z.read('RESULT.json'));original=old.read('native/provider/build/swap-obj/temperature.o');visible,visibility=(previous.elf if original.startswith(b'\x7fELF') else previous.coff)(original)
 fixture,di=driver();c,ci=previous.helper(visibility);binaries={label:z.read('rollback/bottom1/'+label+'.exe') for label in ('baseline','visible')};reports={}
 complete=['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt','DIRECT_CONTROL_STATE.bin','DIRECT_CANOPY_HEAT.bin','CONTROL_VALUES.txt']
 ns=dict(previous.__dict__);ns.update(SCI=SCI,z=z,r=r,pin=r['compiler_sha256'],opt=r['optimization'],complete=complete,old=old,build=build,original=original,visible=visible,visibility=visibility,driver=fixture,di=di,c=c,ci=ci,binaries=binaries,reports=reports,output=output);exec(body,ns)
 for bottom in (1,2):
  br=r['rollback']['bottoms'][str(bottom)];assert br['actual_energy26_bundle_source']==SCI and br['new_complete_export_owner_refusal_bytes']==204
  for label in ('refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership'):
   for mode in ('baseline','visible'):
    a=z.read(f'rollback/bottom{bottom}/{label}-{mode}/CANOPY_REFUSAL_BEFORE.bin');b=z.read(f'rollback/bottom{bottom}/{label}-{mode}/CANOPY_REFUSAL_AFTER.bin');assert len(a)==len(b)==248 and a==b
 (output/'METHOD.py').write_bytes(body);(output/'METHOD_INVERSE.json').write_text(json.dumps(inverse,indent=2)+'\n')
 return dict(contexts=reports,complete_new_export_owner_preserved_bytes=204,strict_private_B1_workspace_restored=False,original_private_workspace_overwrite_proof_reused=True,compiler_executions=0,model_executions=0)
