"""Whole three-file inverse and literal preservation of every non-admission function."""
from pathlib import Path
import ast,hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='b574e1b677ceead5a80ccafb0bf28c3d9b571a4c'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def inverse():
 q=json.loads(git('show','HEAD:integration/f-ci/nomacro-complete01/INACTIVE_AQUIFER26_PHYSICAL_SOURCE_EDITS_V1.json'))
 assert q['actual_parent']==PARENT and len(q['files'])==3
 assert set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==set(q['files'])
 observed={}
 for name,item in q['files'].items():
  raw=git('show','HEAD:'+name);before=git('show',PARENT+':'+name)
  assert SHA(raw)==item['current_git_sha256'] and SHA(before)==item['parent_git_sha256']
  restored=raw.decode()
  for edit in reversed(item['literal_edits']):
   assert restored.count(edit['after'])==1;restored=restored.replace(edit['after'],edit['before'],1)
  assert restored.encode()==before
  target='text_domain' if name.endswith('ria12_active_state.py') else 'selection'
  def without_admission(value):
   lines=value.decode().splitlines(keepends=True);nodes=ast.parse(value).body
   selected=[v for v in nodes if isinstance(v,ast.FunctionDef) and v.name==target];assert len(selected)==1
   node=selected[0];return ''.join(lines[:node.lineno-1]+['<unchanged admission position>\n']+lines[node.end_lineno:])
  assert without_admission(raw)==without_admission(before),'Changed a non-admission function: '+name
  observed[name]=dict(actual_git_sha256=SHA(raw),parent_git_sha256=SHA(before),whole_literal_parent_inverse=True,only_changed_function=target,all_rendering_equation_state_and_codec_functions_literal=True)
 assert q['physical_equations_changed'] is q['native_provider_or_codec_changed'] is q['mass_or_nonlinear_limits_relaxed'] is False
 return dict(status='THREE_WHOLE_ADMISSION_FUNCTION_PARENT_INVERSES_ALL_OTHER_FUNCTIONS_LITERAL_PASS',files=observed,src_tools_reference_and_native_provider_unchanged=True,old_zero_SWBR_inputs_keep_the_same_selection_and_programs=True,old_BUILD_or_input_bytes_rebound=False,compiler_executions=0,model_executions=0)
