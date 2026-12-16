"""One actual selected95 native actor; literal prior source and bound local arithmetic."""
import json
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
BASE='395c7003b7d6a875fad30f226f5a4a60f6e17f46';SELECT='tests/nomacro_science95/SELECT_NATIVE95.json'
LOCAL=dict(data='2280586f59c59d03aa9c021cc74974d53853afa0',ref='refs/heads/codex/nomacro-science95-local-water-heat-data',path='integration/nomacro-science95/RAW/SCIENCE95_LOCAL_ORIGINAL_WATER_HEAT_DISCRIMINATOR_V1.zip',bytes=8682368,sha256='abbc07079b979f895fbd989422327c6354f9794cbfc267db58bb3fd22fec0a70')
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads(git('show','HEAD:'+SELECT));assert s['baseline']==BASE and s['local_custody']==LOCAL
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']] and git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 before,now=tree(BASE),tree('HEAD');assert set(before)<=set(now)
 for p,entry in before.items():assert now[p]==entry,('Changed original source/input/closed owner',p)
 own=set(now)-set(before)-{SELECT};assert own==set(s['source_sha256'])
 for p,sha in s['source_sha256'].items():
  assert p.startswith(('tests/nomacro_science95/','integration/nomacro-science95/')) or p=='.github/workflows/nomacro-science95.yml';assert H(git('show','HEAD:'+p))==sha
 a=RetainedArchive(LOCAL);m=a.manifest;assert m['actual_retention_source']=='a57b88bce450488aa0f0567866077c524dc1659e' and m['counts']['robust_gradient_inventory_negative_frames']==228 and m['counts']['physical_reader_controls_refused']==16 and m['counts']['actual_successful_original_project_days']==24
 assert not m['native_four_qualified'] and not m['original_strict_prescribed_boundary_water_balance_qualified'] and not m['B1_patch_selected'] and not m['whole_SWAP_energy_qualified']
 for name in ['build_original95.py','original_heat_observer95.f90','prepare_cases95.py']:
  p='tests/nomacro_science95/'+name;assert git('show','HEAD:'+p)==a.read('actual-retention-source/'+p),('Changed actual local compiler/model/input body',p)
 replacements={
 'execute_original95.py':[("'BEFORE_ORIGINAL95_ONE_DAY_MODELS'","'BEFORE_ORIGINAL95_TWO_CALENDAR_DAY_MODELS'"),("r['new_original_project_days']+=1","r['new_original_project_days']+=c['original_project_period_days_per_process']")],
 'read_actual95.py':[("def read(results,output):","def read(results,output,expected_report_days=6):"),("execution['new_original_project_days']==6","execution['new_original_project_days']==expected_report_days"),("original_execution_report_calendar_days_field_preserved=6","original_execution_report_calendar_days_field_preserved=expected_report_days")]}
 for name,edits in replacements.items():
  p='tests/nomacro_science95/'+name;body=a.read('actual-retention-source/'+p).decode()
  for old,new in edits:assert body.count(old)==1,(name,old);body=body.replace(old,new)
  assert body.encode()==git('show','HEAD:'+p),('Changed local numerical/control body beyond explicit duration metadata',p)
 assert s['native_compiler_products_fresh_per_host'] and s['native_model_processes_per_context']==6 and s['actual_calendar_days_per_context']==12 and s['old_94_92_90_model_campaigns_selected'] is False
 return actor,s,a
