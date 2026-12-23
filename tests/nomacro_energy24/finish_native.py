"""Read actual primary proof and continue from a positive real canopy stock checkpoint."""
import argparse,copy,hashlib,json,struct,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy24 import original_project as model
from app.soil_energy08.protocol import frames
from tests.nomacro_energy24.reference_original import reference
def finish(output,existing_cold=False):
 full=output/'full';fork=full/'accepted-column-1-day-2.zip';build=json.loads((output/'energy/BUILD.json').read_bytes());before=H(fork.read_bytes())
 journal=[json.loads(line) for line in (full/'daily.jsonl').read_text().splitlines()];assert len(journal)==3 and journal[1]['stock_end_cm'][3]>0
 with zipfile.ZipFile(fork) as z:
  macro=z.read('macro.bin');assert macro[:8]==b'S5FW2401';initial=struct.unpack('=d',macro[-8:])[0]
 assert 0<initial<80 and initial!=18
 observe,method,inverse=reference();hot=observe(full/'original')
 assert hot['stored_canopy_frames']>0 and hot['filling_canopy_frames']>0 and hot['draining_canopy_frames']>0
 if not existing_cold:model.run(output/'energy',output/'case',output/'energy24.dat',output/'cold',3,restart=fork,restart_day=2)
 cold=observe(output/'cold/original',initial_temperature=initial);assert cold['stored_canopy_frames']>0 and cold['draining_canopy_frames']>0
 def native(path):
  with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in model.host.CHECKPOINT_FILES}
 assert native(full/'accepted-column-1-day-3.zip')==native(output/'cold/accepted-column-1-day-3.zip')
 f=list(frames(full/'original/energy08-trace.txt'));c=list(frames(output/'cold/original/energy08-trace.txt'));cut=f[0][0]+2
 assert [r for r in f if r[0]>=cut-1e-8]==c and c
 def surface(path):
  rows=iter(path.read_text().splitlines())
  for line in rows:
   h=line.split();yield (list(map(float,h[1:3])),int(h[3]),list(map(float,next(rows).split())),list(map(float,next(rows).split())),list(map(float,next(rows).split())))
 assert [r for r in surface(full/'original/energy24-surface.txt') if r[0][0]>=cut-1e-8]==list(surface(output/'cold/original/energy24-surface.txt'))
 hot_inventory=(full/'original/energy24-inventory.txt').read_text().splitlines();cold_inventory=(output/'cold/original/energy24-inventory.txt').read_text().splitlines()
 assert [line for line in hot_inventory if float(line.split()[1])>=cut-1e-8]==cold_inventory
 assert H(fork.read_bytes())==before
 binding=json.loads((full/'BINDING.json').read_bytes());wrong=copy.deepcopy(binding);wrong['energy_model']['contract']='original-daily-simple-crop-instantaneous-interception-energy22-v1'
 try:model.host.verify_checkpoint(fork,2,wrong,output/'wrong-model-origin')
 except ValueError as ex:wrong_refusal=str(ex)
 else:raise AssertionError('Instantaneous model accepted finite-water checkpoint')
 (output/'REFERENCE_OBSERVER.py').write_bytes(method);(output/'REFERENCE_INVERSE.json').write_text(json.dumps(inverse,indent=2)+'\n')
 r=dict(status='ACTUAL_RUTTER_FULL_EXTERNAL_LEDGER_AND_POSITIVE_STOCK_NATIVE_COLD_LOCAL_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_binary_source=build['actual_source'],compiler_sha256=build['compiler_sha256'],optimization=build['optimization'],observations=dict(full=hot,cold=cold),fork_day=2,positive_original_canopy_stock_cm=journal[1]['stock_end_cm'][3],restored_temperature_bits_hex=macro[-8:].hex(),restored_temperature=initial,full_original_native_files=list(model.host.CHECKPOINT_FILES),complete_native_day3_exact=True,all_soil_skin_leaf_root_and_inventory_cold_suffix_exact=True,wrong_model_refusal=wrong_refusal,primary_period_reexecuted=False,cold_continuation_days=0 if existing_cold else 1,additional_heat_native_bytes=8,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'NATIVE_RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--existing-cold',action='store_true');a=p.parse_args();finish(a.output.resolve(),a.existing_cold)
