"""Exact same-host original87 products with failed and corrected roles distinct."""
import json
from tests.nomacro_science71.git_bytes import H,RetainedArchive
from tests.nomacro_science87.original_native87 import OriginalNative87,SOURCE as PRODUCER
QUALIFIED={'data': '3c593d55e16e8b10432d32bad1dc24d09ca04890', 'ref': 'refs/heads/codex/nomacro-science87-native-four-qualified-data', 'path': 'integration/nomacro-science87/RAW/SCIENCE87_FOUR_ORIGINAL_NATIVE_MODELS_AND_CORRECTED_READ_ONLY_HOST_QUALIFICATION_V1.zip', 'bytes': 175928, 'sha256': '106a64406295d2b3a30dbd4c7b1019b5501d1039c24d355fa92506a288249b7c', 'logical_files': 155, 'actual_original_model_source': '7c66ccd7c478dd05b52efdec02e3c267051b7370', 'actual_corrected_readonly_source': '69cb8290d14f19854e458eb278897e7e2add7948', 'original_native_jobs_remain_failure': True, 'corrected_host_readonly_jobs_terminal_success': 4, 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_nested_member_bytes_read_back': True}
class QualifiedNative87Cache:
 def __init__(self,opt):
  self.original=OriginalNative87(opt);assert self.original.descriptor['original_profile_matches_current_host']
  qualification=RetainedArchive(QUALIFIED);m=qualification.manifest
  assert m['actual_original_model_source']==PRODUCER and m['actual_original_model_run']==48998246720
  assert m['original_selected_native_jobs_terminal_failure']==4 and m['original_selected_native_jobs_terminal_success']==0
  assert m['original_model_steps_terminal_success']==m['original_independent_full_energy_read_steps_terminal_success']==4
  assert m['corrected_selected_host_readonly_jobs_terminal_success']==4 and m['corrected_readonly_model_executions']==0
  jobs=json.loads(qualification.read('audit/ORIGINAL_READONLY_JOBS87.json'))['jobs']
  assert len(jobs)==4 and all(v['head_sha']=='69cb8290d14f19854e458eb278897e7e2add7948' and v['conclusion']=='success' and v['run_id']==49000086788 for v in jobs)
  self.manifest=dict(files=self.original.members);self.read_rows={};self.descriptor=dict(original_native87=self.original.descriptor,corrected_readonly_qualification=QUALIFIED,earlier_native87_jobs_remain_failure=True,corrected_readonly_jobs_success=4,no_old_models_replayed=True)
 def read(self,name):
  body=self.original.read(name);row=self.manifest['files'][name];assert len(body)==row['bytes'] and H(body)==row['sha256'];self.read_rows[name]=row;return body
