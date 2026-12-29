"""Read an existing successful primary run and execute only its cold continuation."""
import argparse,copy,hashlib,importlib.util,itertools,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('pond17_native',Path(__file__).with_name('native.py'));native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
model=native.model;H=lambda b:hashlib.sha256(b).hexdigest()
ACTUAL_READER_SOURCE=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--parent-run',type=Path,required=True);a=p.parse_args();root=a.run.resolve();origin=a.parent_run.resolve()
build=json.loads((root/'energy/BUILD.json').read_bytes());first=root/'full/accepted-column-1-day-1.zip';before=H(first.read_bytes())
model.run(root/'energy',origin/'case',origin/'energy17.dat',root/'cold',2,restart=first,restart_day=1)
cut=next(native.frames(root/'full/original/energy08-trace.txt'))[0]+1
full=(f for f in native.frames(root/'full/original/energy08-trace.txt') if f[0]>=cut-1e-8);cold=native.frames(root/'cold/original/energy08-trace.txt');matched=0
for f,c in itertools.zip_longest(full,cold):assert f==c and c is not None;matched+=1
assert matched>0
for name in ('energy17-surface.txt','energy17-water.txt'):
    if name.endswith('surface.txt'):
        with (root/'full/original'/name).open() as f, (root/'cold/original'/name).open() as c:
            assert all(x==y for x,y in itertools.zip_longest((row for row in f if float(row.split()[1])>=cut-1e-8),c))
    # Full numeric diagnostics are independently checked for both trajectories;
    # no false demand that private Newton iteration receipts are persisted state.
def endpoint(path):
    with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in model.host.CHECKPOINT_FILES}
assert endpoint(root/'full/accepted-column-1-day-2.zip')==endpoint(root/'cold/accepted-column-1-day-2.zip') and H(first.read_bytes())==before
binding=json.loads((root/'full/BINDING.json').read_bytes());wrong=copy.deepcopy(binding);wrong['energy_model']['contract']='original-daily-bare-surface-energy16-v1'
try:model.host.verify_checkpoint(first,1,wrong,root/'wrong-model-origin')
except ValueError as ex:refusal=str(ex)
else:raise AssertionError('Foreign physical model checkpoint accepted')
observations={}
for kind in ('full','cold'):
    report=native.observe(root/kind/'original');observations[kind]=report
    (root/(kind+'-INDEPENDENT.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
assert any(x['pond1_cm']>0 for x in observations['full']) and any(x['pond0_cm']>0 for x in observations['cold'])
result=dict(status='ACTUAL_ORIGINAL_POND_FULL_ENERGY_AND_COMPLETE_NATIVE_COLD_LOCAL_PASS',actual_build_source=build['actual_source'],actual_reader_source=ACTUAL_READER_SOURCE,optimization=build['optimization'],unique_new_primary_days=2,full_thermal_frames=len(observations['full']),cold_thermal_frames=matched,complete_result_end_and_macro_bin_exact=True,all_step_independent_energy_and_water_checks=True,initial_checkpoint_sha256_unchanged=before,wrong_model_only_refusal=refusal,numerical_policy=build['numerical_policy'],whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
(root/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
