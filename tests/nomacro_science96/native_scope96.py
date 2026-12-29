"""One actual selected96 actor; unchanged local correction and source95 evidence."""
import json
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
BASE='395c7003b7d6a875fad30f226f5a4a60f6e17f46';SELECT='tests/nomacro_science96/SELECT_NATIVE96.json'
LOCAL=dict(data='8adc9566a6df72667dde970b5bbfa309e551d2ca',path='integration/nomacro-science96/RAW/SCIENCE96_LOCAL_ACTUAL_WATER_CONSERVATIVE_CORRECTION_V1.zip',bytes=356643,sha256='677b5e3e0ad4fc6374a7451063f143156cfea7e06664d4d53081b9abab47b46c')
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads(git('show','HEAD:'+SELECT));assert s['baseline']==BASE and s['local_custody']==LOCAL
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']] and git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 before,now=tree(BASE),tree('HEAD');assert set(before)<=set(now)
 for p,entry in before.items():assert now[p]==entry,('Changed admitted source/input/closed owner',p)
 own=set(now)-set(before)-{SELECT};assert own==set(s['source_sha256'])
 for p,sha in s['source_sha256'].items():
  assert p.startswith(('tests/nomacro_science95/','tests/nomacro_science96/','integration/nomacro-science95/','integration/nomacro-science96/')) or p in ['.github/workflows/nomacro-science95.yml','.github/workflows/nomacro-science96.yml'];assert H(git('show','HEAD:'+p))==sha
 a=RetainedArchive(LOCAL);m=a.manifest;assert m['actual_retention_source']=='1d4e805e62b5023fef9828ac5b3368f51e03f4a7' and m['counts']==dict(actual_compiles=8,actual_links=2,actual_model_processes=2,actual_E08_trial_calls=12,positive_complete_sensible_corrections=6,original_real_water_guard_refusals=6,physical_reader_controls_refused=16,unique_requests=6,original_source_frame_bindings=36,exact_local_optimization_result_pairs=6,original_hydraulic_thermal_or_project_periods_reexecuted=0)
 assert not m['native_four_qualified'] and not m['full_original_project_energy_corrected'] and not m['production_default_B1_patch_selected'] and not m['whole_SWAP_energy_qualified']
 for name in ['PROSPECTIVE_FIRST_WATER_SENSIBLE96_V1.json','make_requests96.py','build_actual96.py','actual_water_e08_96.f90','read_actual96.py']:
  p='tests/nomacro_science96/'+name;assert git('show','HEAD:'+p)==a.read('actual-retention-source/'+p),('Changed actual local correction/arithmetic',p)
 for p in ['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90']:
  assert git('show','HEAD:'+p)==a.read('literal-E08-source/'+p)==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+p)
 p='tests/nomacro_science95/read_actual95.py';assert git('show','HEAD:'+p)==a.read('actual-retention-source/'+p)
 old95='3535c4308ddc5cb4e557b2067f6d2e0193dacfe5';sel95=json.loads(git('show',old95+':tests/nomacro_science95/SELECT_NATIVE95.json'))
 for p in list(sel95['source_sha256'])+['tests/nomacro_science95/SELECT_NATIVE95.json']:
  if p=='integration/nomacro-science95/STATUS.json':continue
  assert git('show','HEAD:'+p)==git('show',old95+':'+p),('Changed closed95 science/source owner',p)
 assert s['actual_compiles_per_context']==4 and s['actual_model_processes_per_context']==1 and s['actual_E08_trial_calls_per_context']==6 and s['original_hydraulic_model_periods_selected']==0
 return actor,s,a
