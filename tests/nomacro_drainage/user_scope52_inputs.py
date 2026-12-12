"""Exercise the explicit restriction without permitting a compiler or model process."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,os,subprocess,sys,tempfile
from optional_selector33_archives import Archive
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
H=lambda raw:hashlib.sha256(raw).hexdigest()
STEM='TILLAGE52_EXPLICIT_USER_EXCLUSION_INPUT_ONLY_RAW_V1'
SHA='5c963c13d8b99a931f6ae96776ba108b83613c4969da5c3067e29441be7f1a56'

def audit(proof):
 from experimental_project import load
 import active_tillage43 as current
 from prescribed_head_flux_boundary import selection as paired
 old_raw=subprocess.check_output(['git','show','f1274848b797eeccede0df9cac6a3a404be8d080:app/hybrid_water/active_tillage43.py'],cwd=R)
 old={};exec(compile(old_raw,'<genuine-parent-renderer>','exec'),old)
 rejected=[];ordinary=[];positive=[];attempts=[]
 with ExitStack() as stack:
  archive=Archive(proof,STEM,stack);assert archive.record['sha256']==SHA,'Changed user exclusion raw archive'
  directory=os.environ.get('SWAP5_TEST_TEMP_ROOT')
  if str(R).lower().startswith('c:\\users\\veldh012\\') or str(R).lower().startswith('c:/users/veldh012/'):
   assert directory,'Set SWAP5_TEST_TEMP_ROOT to a registered task temporary directory'
  root=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='scope52-',dir=directory)))
  for group,inventory in archive.record['input_inventories'].items():
   for name,digest in inventory.items():
    raw=archive.get(group+'/'+name);assert H(raw)==digest
    target=root/group/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
  real_popen=subprocess.Popen
  def no_process(command,*args,**kwargs):
   attempts.append(str(command));raise AssertionError('Input-only user scope test attempted a process')
  subprocess.Popen=no_process
  try:
   for mode in ['inline','named']:
    try:load(root/'excluded'/mode,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=current.SATURATED_POLICY,water_polish_policy='strict-water-always-polish-v1')
    except ValueError as error:
     assert str(error)=='SWTILL=1 with SWBOTB=9 is excluded by explicit user scope';rejected.append(mode)
    else:raise AssertionError('User-excluded tillage9 option accepted')
   for kind in ['water','cde','age']:
    for mode in ['bbc','inline']:
     inputs=root/'ordinary'/(kind+'-'+mode);load(inputs,original_output=True,time_step_policy='original-adaptive-day-seed-v1')
     assert current.describe(inputs) is None and paired(inputs,True) is not None;ordinary.append(kind+'-'+mode)
   for seed in ['c0','c2']:
    inputs=root/'positive'/seed;project=load(inputs,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=current.SATURATED_POLICY,water_polish_policy='strict-water-always-polish-v1')
    assert old['describe'](inputs)==current.describe(inputs)
    before,after=old['source'](project),current.source(project);assert before==after
    positive.append(dict(seed=seed,generated_Fortran_sha256=H(after.encode('cp1252'))))
  finally:subprocess.Popen=real_popen
 assert not attempts and len(rejected)==2 and len(ordinary)==6 and len(positive)==2
 return dict(status='USER_EXCLUSION_TWO_REFUSALS_SIX_ORDINARY_SELECTIONS_TWO_BYTE_EXACT_RENDERERS_PASS',refused=rejected,ordinary_paired9_preserved=ordinary,positive_tillage_renderers=positive,process_attempts=attempts,compiler_executions=0,model_executions=0,excluded_combination_model_periods=0)
