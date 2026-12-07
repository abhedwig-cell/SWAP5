from pathlib import Path
import json,subprocess,sys
E=Path(__file__).parent;P=E.parent/'release06-canonical-package-v1/package';sys.path.insert(0,str(P/'app/hybrid_water'))
import experimental_project
original=subprocess.Popen;blocked=[]
def deny(cmd,*a,**kw):blocked.append(str(cmd));raise AssertionError('No compiler/model allowed in input-only probe')
subprocess.Popen=deny;rows=[]
try:
 for name in ['1.hupselbrook','2.grassgrowth','4.salinitystress/tools/template']:
  path=P/'reference/swap-4.3.1/projects'/name
  try:
   project=experimental_project.load(path,original_output=True,soil_table_policy='original-tspack-v1');row=dict(project=name,status='ORIGINAL_INPUT_ACCEPTED_BY_GENERIC_LOADER_NOT_RUNTIME_QUALIFICATION',model=project.model)
  except Exception as error:row=dict(project=name,status='GENERIC_INPUT_REFUSED_OR_INCOMPLETE',reason=str(error),error_type=type(error).__name__)
  rows.append(row)
finally:subprocess.Popen=original
q=dict(canonical='5b28544af10acfa9f23a49ccc7fb0140bef78821',actual_package=str(P),applications=rows,blocked_process_attempts=blocked,compiler_executions=0,model_executions=0,original_inputs_changed=False,general_release_qualified=False)
(E/'RELEASE06_GENERIC_INPUT_PROBE_V1.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(json.dumps(q))
