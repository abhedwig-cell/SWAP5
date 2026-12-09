"""Actual new native phase decoder refusals, no accepted model interval."""
import argparse,hashlib,json,os,pathlib,struct,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy34 import application as model
H=lambda b:hashlib.sha256(b).hexdigest()
def run(bundle,case,forcing,primary,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);identity=model.binding_for(bundle,case,forcing);assert identity==json.loads((primary/'BINDING.json').read_bytes())
 binding=H(json.dumps(identity,sort_keys=True,separators=(',',':')).encode());records={}
 controls=[('outer-model',1,'Foreign nonmacro checkpoint'),('binding',1,'E34 foreign native owner'),('invalid-availability',1,'E34 invalid native temperature availability'),('cold-missing-temperature',1,'E34 missing active phase temperature'),('empty-active-temperature',2,'E34 empty phase temperature'),('empty-nonzero-temperature',2,'E34 empty phase temperature'),('negative-phase-mass',1,'E34 phase mass domain'),('mass-join',1,'E34 original total/phase mass join'),('cold-liquid-nonequilibrium',1,'E34 non-equilibrium native phase'),('temperature-range',1,'E34 non-equilibrium native phase'),('clock',1,'E34 native clock/day'),('origin-ledger',1,'E34 imported full origin ledger'),('trailing',1,'Trailing nonmacro checkpoint bytes')]
 origins={}
 for cut in [1,2]:
  path=output/('origin-'+str(cut));receipt=model.host.verify_checkpoint(primary/f'accepted-column-1-day-{cut}.zip',cut,identity,path);origins[cut]=(path,receipt)
 for label,cut,message in controls:
  folder=output/label;origin,receipt=origins[cut];project=model.inputs.load(case,original_output=True);model.host.prepare_column(case,folder,model.host.ColumnStart('original',cut,origin,receipt),True,True,project)
  body=bytearray((folder/'macro-origin.bin').read_bytes());i=body.index(b'S5SE3401')
  if label=='outer-model':body[:8]=b'S5EW3001'
  elif label=='binding':body[i+8]=ord('0') if body[i+8]!=ord('0') else ord('1')
  elif label=='invalid-availability':struct.pack_into('<i',body,i+200,2)
  elif label=='cold-missing-temperature':struct.pack_into('<i',body,i+200,0)
  elif label=='empty-active-temperature':struct.pack_into('<i',body,i+200,1)
  elif label=='empty-nonzero-temperature':struct.pack_into('<d',body,i+192,1.)
  elif label=='negative-phase-mass':struct.pack_into('<d',body,i+176,-1.)
  elif label=='mass-join':struct.pack_into('<d',body,i+184,5.)
  elif label=='cold-liquid-nonequilibrium':
   struct.pack_into('<d',body,i+104,.001);struct.pack_into('<d',body,i+176,.01);struct.pack_into('<d',body,i+184,5.99)
  elif label=='temperature-range':struct.pack_into('<d',body,i+192,-60.)
  elif label=='clock':struct.pack_into('<d',body,i+88,struct.unpack_from('<d',body,i+88)[0]+1.)
  elif label=='origin-ledger':body[i+112+14]^=1
  else:body+=b'X'
  (folder/'macro-origin.bin').write_bytes(body)
  env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(forcing),SWAP5_ENERGY34_CONFIG=str(forcing),SWAP5_ENERGY34_BINDING=binding,SWAP5_ENERGY34_PROBE_LATE_DAY='',SWAP5_ENERGY34_PROBE_PENDING_DAY='')
  q=subprocess.run([str(model.host.executable(bundle,'energy34-donor')),'./swap.swp'],cwd=folder,env=env,input=b'0\n',capture_output=True,timeout=30)
  (folder/'donor.stdout').write_bytes(q.stdout);(folder/'donor.stderr').write_bytes(q.stderr)
  assert q.returncode!=0 and message.encode() in q.stderr and b'HYBRID_READY' not in q.stdout,(label,q.stderr)
  assert not (folder/'energy08-trace.txt').exists() and not (folder/'macro.bin').exists() and (folder/'macro-origin.bin').read_bytes()==body
  records[label]=dict(expected_refusal=message,returncode=q.returncode,cut=cut,actual_native_sha256=H(body),stderr_sha256=H(q.stderr),actual_accepted_model_intervals=0,new_public_native_opened=False,input_disk_bytes_unchanged=True)
 result=dict(status='ACTUAL_COLD_ICE_AND_EMPTY_NATIVE_PHASE_STARTUP_REFUSALS_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_binary_build_source=json.loads((bundle/'BUILD.json').read_bytes())['actual_source'],donor_sha256=H(model.host.executable(bundle,'energy34-donor').read_bytes()),controls=records,actual_refusals=len(records),compiler_executions=0,model_day_executions=0,universal_private_inprocess_restore_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='controls'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['bundle','case','forcing','primary','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();run(a.bundle,a.case,a.forcing,a.primary,a.output)
