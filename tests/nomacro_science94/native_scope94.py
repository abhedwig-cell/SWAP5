"""One actual selected native source actor; no projection of closed source owners."""
import json
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
BASE='909abc7d6c17c81879e515c370cecd3eb2a07f15';SELECT='tests/nomacro_science94/SELECT_NATIVE94.json'
ORIGINAL_UNITS=['arrays_selected.f90','variables.f90','interface_atmosphere.f90','declarations.f90','temperature.f90','tridag.f90','afgen_2_literal.f90','panic_io_stubs.f90','driver94.f90']
E08_UNITS=['mod_linear_mixture_sensible_storage.f90','mod_reference_linear_solver.f90','mod_soil_energy08.f90','compare_e08_closed94.f90']
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');sel=json.loads(git('show','HEAD:'+SELECT));assert sel['baseline']==BASE
 assert git('show','-s','--format=%P',actor).decode().split()==[sel['qualified_parent']] and git('diff','--name-only',sel['qualified_parent'],actor).decode().splitlines()==[SELECT]
 before,now=tree(BASE),tree('HEAD');assert set(before)<=set(now)
 for p,entry in before.items():assert now[p]==entry,('Changed preexisting source/input/evidence/closed owner',p)
 own=set(now)-set(before)-{SELECT};assert own==set(sel['source_sha256'])
 for p,sha in sel['source_sha256'].items():
  assert p.startswith('tests/nomacro_science94/') or p=='.github/workflows/nomacro-science94.yml';assert H(git('show','HEAD:'+p))==sha
 ar=RetainedArchive(sel['local_custody']);mf=ar.manifest;assert mf['counts']==dict(actual_compiles=26,actual_links=4,actual_component_processes=4,actual_original_thermal_steps=8,actual_E08_trials=8,reader_controls_refused=16,original_component_inventory_failures=4,original_component_inventory_control_passes=4,original_conduction_equation_passes=8)
 assert mf['all_original_component_inventory_failures_preserved'] and mf['all_three_E08_physical_sources_literal_to_qualified92'] and not mf['native_four_qualified'] and not mf['whole_SWAP_energy_qualified']
 for group,names in [('original',ORIGINAL_UNITS),('e08',E08_UNITS)]:
  for name in names:
   body=ar.read(group+'-O0/'+name);assert body==ar.read(group+'-O2/'+name) and H(body)==sel['native_unit_sha256'][group+'/'+name]
 for path in ['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90']:
  assert git('show','HEAD:'+path)==ar.read('e08-O0/'+path.rsplit('/',1)[1])
 assert git('show','HEAD:tests/nomacro_science94/closed_column94.f90')==ar.read('original-O0/driver94.f90')
 assert git('show','HEAD:tests/nomacro_science94/compare_e08_closed94.f90')==ar.read('e08-O0/compare_e08_closed94.f90')
 # Only explicitly caller-bound source identities are parameterized. All old
 # local arithmetic and defaults stay literal; old executed reports keep IDs.
 pairs=[('read_closed94.py',[("def read(folder,output):","def read(folder,output,expected_producer='d11cc1298e1dc827cdc09b6e2618dca89331186c'):"),("b['actual_source']=='d11cc1298e1dc827cdc09b6e2618dca89331186c'","b['actual_source']==expected_producer")]),('read_e08_comparison94.py',[("def read(folder,output):","def read(folder,output,expected_producer='b9096bc66ea036b9ce4c178d8028e6b558a027a1',expected_original_producer='d11cc1298e1dc827cdc09b6e2618dca89331186c'):"),("b['actual_source']=='b9096bc66ea036b9ce4c178d8028e6b558a027a1'","b['actual_source']==expected_producer"),("b['original_model_source']=='d11cc1298e1dc827cdc09b6e2618dca89331186c'","b['original_model_source']==expected_original_producer")])]
 for name,replacements in pairs:
  path='tests/nomacro_science94/'+name;body=ar.read('actual-retention-source/'+path).decode()
  for old,new in replacements:assert body.count(old)==1;body=body.replace(old,new)
  assert body.encode()==git('show','HEAD:'+path),('Changed independent arithmetic body',path)
 assert actor==git('rev-parse','HEAD').decode().strip();return actor,sel,ar
