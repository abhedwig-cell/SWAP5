"""Independent original HTTP byte reader; no compiler or model executions."""
import argparse,hashlib,io,json,struct,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
SCI='dbbc8164809d3d2debe933e68fed53b05335b7e5'
from tests.nomacro_energy25.inspect_retained import archive,DATA
from tests.nomacro_energy25.portable import PINS
from tests.nomacro_energy25.coff import expose as coff
from tests.nomacro_energy25.elf import expose as elf
from tests.nomacro_energy25.helper import source as helper,STUB,ORDER
from tests.nomacro_energy25.render_driver import render
from tests.nomacro_energy25.ownership import audit as ownership
from tests.nomacro_energy25.ledger import audit as ledger
def read(body,artifact_id,expected,output):
 assert H(body)==expected;output.mkdir(exist_ok=False);z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 inventory={n:dict(bytes=z.getinfo(n).file_size,sha256=H(z.read(n))) for n in z.namelist() if not n.endswith('/')}
 r=json.loads(z.read('RESULT.json'));reuse=json.loads(z.read('REUSED.json'));pin=r['compiler_sha256'];opt=r['optimization'];original_id,original_sha=PINS[(pin,opt)]
 assert r['actual_source']==reuse['actual_method_source']==SCI and reuse['original_compiled_source']==r['original_producer']=='9a801a7e0fcb687f9c561612b8551f6c002a53a1'
 assert r['reused']==H(z.read('REUSED.json')) and reuse['original_HTTP_artifact']==original_id and reuse['original_HTTP_sha256']==original_sha and reuse['original_data']==DATA
 old_body=archive().read('audit/'+original_id+'.zip');assert H(old_body)==original_sha;old=zipfile.ZipFile(io.BytesIO(old_body));assert old.testzip() is None
 for name,p in reuse['files'].items():
  b=z.read('reused/'+name);assert H(b)==p['sha256'] and len(b)==p['bytes'] and b==old.read(name)
 build=json.loads(old.read('native/energy/BUILD.json'));assert build['compiler_sha256']==pin and build['optimization']==opt
 # Compiled pins belong to their actual old producer. Current physical bodies
 # are not projected into old compiler receipts.
 paths=sorted(build['sources']);packed=subprocess.check_output(['git','cat-file','--batch'],input=''.join('37be797668720cf2c3acd8baf2c0a4fe3bddbd76:'+p+'\n' for p in paths).encode(),cwd=ROOT);offset=0
 for p in paths:
  end=packed.index(b'\n',offset);header=packed[offset:end].split();assert len(header)==3 and header[1]==b'blob';n=int(header[2]);offset=end+1;b=packed[offset:offset+n];offset+=n+1;assert build['sources'][p] in {H(b),H(b.replace(b'\n',b'\r\n'))}
 original=old.read('native/provider/build/swap-obj/temperature.o');visible,visibility=(elf if original.startswith(b'\x7fELF') else coff)(original);driver,di=render();c,ci=helper(visibility)
 source=output/'original-source';source.mkdir()
 for name in ('temperature.f90','tridag.f90'):(source/name).write_bytes(old.read('native/provider/build/swap-src/SWAP/'+name))
 source_result=ownership(source);(output/'OWNERSHIP.json').write_text(json.dumps(source_result,indent=2)+'\n')
 reports={};complete=['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt','DIRECT_CONTROL_STATE.bin','DIRECT_CANOPY_HEAT.bin','CONTROL_VALUES.txt']
 binaries={label:z.read('bottom1/'+label+'.exe') for label in ('baseline','visible')}
 for bottom in (1,2):
  prefix='bottom'+str(bottom)+'/';br=json.loads(z.read(prefix+'RESULT.json'));assert H(z.read(prefix+'RESULT.json'))==r['bottom_results'][str(bottom)]
  assert br['actual_method_source']==SCI and br['compiler_sha256']==pin and br['reused_bridge_optimization']==opt and br['bottom_heat_boundary']==bottom and br['top_heat_boundary']==1
  assert br['reused_actual_BUILD_sha256']==H(old.read('native/energy/BUILD.json')) and br['reused_original_B1_object_sha256']==H(original)
  assert z.read(prefix+'original-temperature.o')==original and z.read(prefix+'visible-temperature.o')==visible and json.loads(z.read(prefix+'VISIBILITY.json'))==visibility
  assert z.read(prefix+'driver.f90')==driver and br['driver_identity']==di and z.read(prefix+'observer.c')==c and br['helper_identity']==ci and z.read(prefix+'stub.c')==STUB
  assert br['executed_binary_sha256']=={k:H(v) for k,v in binaries.items()}
  commands=json.loads(z.read(prefix+'COMMANDS.json'))
  if bottom==1:
   compiles=[q for q in commands if '-c' in q];assert len(compiles)==3 and sorted(q[-1].replace('\\','/').rsplit('/',1)[-1] for q in compiles)==['driver.f90','observer.c','stub.c'] and len(commands)==5
  else:assert commands==[] and br['actual_binary_method_source']==SCI and br['reused_images_RESULT_sha256']==H(z.read('bottom1/RESULT.json'))
  for field in ('production_source_compiles','original_legacy_compiles','original_project_periods_executed','excluded_pair_actual_selections'):assert br[field]==0
  assert not br['strict_all_private_bytes_restored'] and br['accepted_physical_rollback_and_exact_retry'] and not br['whole_SWAP_energy_qualified'] and not br['canonical_admitted']
  contexts={}
  for label in ('gross','tiny-interception','refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership'):
   negative=label.startswith('refuse-');modes=('baseline','visible') if negative else ('baseline','visible','finite-poison','nan-poison')
   def file(mode,name):return z.read(prefix+label+'-'+mode+'/'+name)
   for mode in modes:
    for name in complete:assert file(mode,name)==file('baseline',name),(bottom,label,mode,name)
   size,count,n=map(int,file('visible','PRIVATE_LAYOUT.txt').split());assert (size,count,n)==(5000,320152,3)
   before=file('visible','PRIVATE_REFUSAL_BEFORE.bin') if negative else file('visible','WORKSPACE_BEFORE_VALID_NEXT.bin');assert len(before)==count
   # GNU64 descriptor identities are configuration, not poisonable vectors.
   descriptors=before[8*size*8:8*size*8+128];assert struct.unpack_from('<Q',descriptors,64)[0]==0
   if negative:
    after=file('visible','PRIVATE_REFUSAL_AFTER.bin');assert len(after)==count and before[8*size*8:8*size*8+128]==after[8*size*8:8*size*8+128]
    changed=[name for k,name in enumerate(ORDER) if before[k*size*8:(k+1)*size*8]!=after[k*size*8:(k+1)*size*8]];assert changed==ORDER
    assert before==file('visible','PREVIOUS_ACCEPTED_PRIVATE.bin')
    for kind in ('INPUT','PHYSICAL'):assert file('visible','REFUSAL_'+kind+'_BEFORE.bin')==file('visible','REFUSAL_'+kind+'_AFTER.bin')
    assert file('visible','UNWRAPPED_ORIGINAL_MUTATED.bin')!=file('visible','REFUSAL_PHYSICAL_BEFORE.bin')
    for a,b in [('CANOPY_REFUSAL_BEFORE.bin','CANOPY_REFUSAL_AFTER.bin'),('DIRECT_CONTROL_STATE.bin','RETRY_STATE.bin'),('DIRECT_CANOPY_HEAT.bin','RETRY_CANOPY_HEAT.bin'),('DIRECT_ACCEPTED_PRIVATE.bin','RETRY_ACCEPTED_PRIVATE.bin')]:assert file('visible',a)==file('visible',b)
    for name in ('RETRY_STATE.bin','RETRY_CANOPY_HEAT.bin','REFUSAL_INPUT_BEFORE.bin','REFUSAL_INPUT_AFTER.bin','REFUSAL_PHYSICAL_BEFORE.bin','REFUSAL_PHYSICAL_AFTER.bin'):assert file('visible',name)==file('baseline',name)
   else:
    for mode,value in [('finite-poison',struct.pack('<d',7.125e70)),('nan-poison',struct.pack('<Q',0x7ff8000000000025))]:
     poison=file(mode,'WORKSPACE_BEFORE_VALID_NEXT.bin');assert len(poison)==count and poison[:8*size*8]==value*(8*size) and poison[8*size*8+128:]==value*3
   view=output/('bottom'+str(bottom)+'-'+label);view.mkdir()
   for name in complete[:4]:(view/name).write_bytes(file('baseline',name))
   fresh=ledger(view,view/'independent')
   contexts[label]=dict(strict_private_workspace_bytes_restored=False if negative else None,observed_changed_vectors=ORDER if negative else [],complete_visibility_outputs_exact=True,finite_and_NaN_poison_outputs_exact=not negative,independent_energy_frames=fresh['frames'],fresh_ledger_sha256=H((view/'independent/RESULT.json').read_bytes()),maximum_absolute_residuals={k:max(float(q['observation']['maximum_absolute_residuals'][k]) for q in fresh['trials']) for k in ('soil','skin','leaf','whole','root_mass')})
  reports[str(bottom)]=contexts
 result=dict(status='ORIGINAL_NATIVE_HTTP_PRIVATE_STATE_AND_FRESH_ENERGY_READ_PASS',artifact_id=artifact_id,original_HTTP_bytes=len(body),original_HTTP_sha256=H(body),actual_science_source=SCI,actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,compiler_sha256=pin,original_E24_producer=build['actual_source'],original_E24_HTTP=original_id,inventory=inventory,source_ownership=source_result,contexts=reports,strict_all_private_workspace_bytes_restored=False,bounded_scratch_overwrite_ownership_demonstrated=True,accepted_public_thermal_input_pending_heat_and_retry_exact=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('inventory','source_ownership','contexts')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=Path,required=True);p.add_argument('--artifact-id',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.zip.read_bytes(),a.artifact_id,a.sha256,a.output)
