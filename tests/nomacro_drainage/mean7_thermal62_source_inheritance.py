"""Exact bounded thermal62 production delta against actual canonical61."""
from pathlib import Path
import hashlib,subprocess
PARENT='96dcd865d8767d9a3e07eb6888fe790c7b537c91'
NOMACRO_PARENT='b49a8b625dc8ab253fcec9369ceaba0695f602cd'
REVIEWED='d60ae2521ac5b2298e3ecaaa7541b1954bb7a69b'
PREFIX='app/hybrid_water/'
PROGRAM_FILES={PREFIX+n for n in ('mean7_table60.py','mean7_constituents61.py','mean7_dispatch61.py','mean7_thermal62_native_guard.py')}
H=lambda b:hashlib.sha256(b).hexdigest()

def production(repository=None):
 R=Path(repository) if repository else Path(__file__).resolve().parents[2]
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip()
 assert set(g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==PROGRAM_FILES
 rows={}
 for path in sorted(PROGRAM_FILES):
  raw=g('cat-file','blob','HEAD:'+path);assert raw==g('cat-file','blob',REVIEWED+':'+path)
  if path.endswith('mean7_thermal62_native_guard.py'):
   assert subprocess.run(['git','cat-file','-e',PARENT+':'+path],cwd=R,capture_output=True).returncode!=0
   rows[path]=dict(sha256=H(raw),new_module=True,role='Read-only restored and day-return finite TSOIL gate; no state writes or new store');continue
  old=g('cat-file','blob',PARENT+':'+path);restored=raw
  if path.endswith('mean7_dispatch61.py'):
   edits=[(b' from mean7_thermal62_native_guard import apply_build as thermal_build\n return thermal_build(output,project,patched)\n',b' return patched\n'),(b' from mean7_thermal62_native_guard import validate_sources as validate_thermal_sources\n validate_thermal_sources(bundle,project)\n',b'')]
  else:edits=[(b'SWHEA={0, 1}',b'SWHEA={0}')]
  changes=[]
  for new,prior in edits:
   assert restored.count(new)==1;restored=restored.replace(new,prior,1);changes.append(dict(new_fragment=new.decode(),parent_fragment=prior.decode()))
  assert restored==old
  rows[path]=dict(sha256=H(raw),parent_sha256=H(old),exact_literal_replacements=changes,whole_parent_inverse_exact=True)
 assert not g('diff','--name-only',PARENT,'HEAD','--','src','tools','reference')
 assert g('rev-parse','HEAD').decode().strip()==head
 return dict(status='CURRENT62_EXACT_REVIEWED_TWO_DESCRIPTORS_AND_READ_ONLY_NATIVE_THERMAL_GUARD_WHOLE_CANONICAL_PARENT_SOURCE_INVERSES_PASS',actual_candidate=head,actual_parent=PARENT,actual_nomacro_parent=NOMACRO_PARENT,actual_reviewed_production_source=REVIEWED,production_files=rows,whole_src_tools_reference_unchanged=True,physical_equations_changed=False,new_physical_stores=False,heat_energy_PDE_equivalence_claimed=False,old_SOURCE_BUILD_checkpoint_or_reader_identity_rebound=False,acceptance_limits_relaxed=False,excluded_tillage9_model_or_negative_selections=0,compiler_executions=0,model_executions=0,canonical_admission=False)

def verify_record(record,repository=None):
 actual=production(repository)
 assert record['actual_parent']==PARENT and record['actual_reviewed_production_source']==REVIEWED
 assert record['production_files']==actual['production_files']
 return True
