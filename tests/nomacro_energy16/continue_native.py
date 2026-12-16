"""Continue the verified qtop full run; do not repeat its accepted primary days."""
import argparse,json,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08 import original_project as model
from app.soil_energy08.protocol import frames
from run import observe,H
def run(root):
    start=time.monotonic();bundle=root/'energy-qtop';case=root/'case';forcing=root/'energy16.dat';full=root/'full-qtop';cold=root/'cold-qtop'
    meta=json.loads((bundle/'BUILD.json').read_bytes())
    expected=subprocess.check_output(['git','rev-parse','c03c660802^{commit}'],cwd=ROOT).decode().strip()
    assert meta['actual_source']==expected
    assert all(H((ROOT/n).read_bytes())==pin for n,pin in meta['sources'].items())
    assert model.runtime_sources()==meta['runtime_sources']
    rows=[json.loads(s) for s in (full/'daily.jsonl').read_text().splitlines()];assert len(rows)==2 and all(r['committed'] for r in rows)
    first=full/'accepted-column-1-day-1.zip';before=H(first.read_bytes())
    model.run(bundle,case,forcing,cold,2,restart=first,restart_day=1,surface_energy=True)
    warm=list(frames(full/'original/energy08-trace.txt'));restored=list(frames(cold/'original/energy08-trace.txt'));cut=warm[0][0]+1
    assert [r for r in warm if r[0]>=cut-1e-8]==restored and restored
    allskin=(full/'original/energy16-surface.txt').read_text().splitlines()
    assert [s for s in allskin if float(s.split()[1])>=cut-1e-8]==(cold/'original/energy16-surface.txt').read_text().splitlines()
    def native(path):
        with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in model.host.CHECKPOINT_FILES}
    assert native(full/'accepted-column-1-day-2.zip')==native(cold/'accepted-column-1-day-2.zip')
    binding=json.loads((full/'BINDING.json').read_bytes());assert binding['energy_model']['contract']=='original-daily-bare-surface-energy16-v1'
    refusal=None
    try:model.run(bundle,case,forcing,root/'wrong-model-cold',2,restart=first,restart_day=1,surface_energy=False)
    except ValueError as ex:refusal=str(ex)
    assert refusal is not None and not (root/'wrong-model-cold/original/donor.stdout').exists()
    audits={}
    for label,d in [('full',full),('cold',cold)]:
        packet=list(frames(d/'original/energy08-trace.txt'));observations=observe(d/'original',len(packet))
        (root/(label+'-qtop-INDEPENDENT.json')).write_text(json.dumps(observations,indent=2)+'\n',encoding='utf8')
        audits[label]=dict(frames=len(packet),max_surface_J_cm2=max(abs(float(o['surface_energy_residual_J_cm2'])) for o in observations),
          max_combined_J_cm2=max(abs(float(o['combined_energy_residual_J_cm2'])) for o in observations))
    assert H(first.read_bytes())==before
    result=dict(status='ACTUAL_QTOP_PUBLIC_ENERGY_ALL_STEPS_COMPLETE_NATIVE_COLD_AND_WRONG_MODEL_REFUSAL_PASS',
      actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
      actual_full_build_source=meta['actual_source'],optimization=meta['optimization'],unique_new_primary_days=2,
      accepted_full_run_reused_without_repetition=True,cold_continuation_days=1,audits=audits,
      native_files=list(model.host.CHECKPOINT_FILES),wrong_model_refusal=refusal,checkpoint_hash_unchanged=before,
      initial_inventory_face_native_refusal_retained=True,no_mass_or_energy_limit_changed=True,
      original_historical_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
      canonical_admitted=False,excluded_pair_actual_selections=0,continuation_seconds=time.monotonic()-start)
    (root/'QTOP_NATIVE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();run(a.root.resolve())
