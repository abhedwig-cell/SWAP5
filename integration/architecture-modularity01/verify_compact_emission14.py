"""Literal default/full-private emitted Fortran versus the admitted canonical host."""
import argparse,hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];BASE='2dfc7795026ed71a220659a8d79c18513eedaf1d'
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in ('provider','case','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();a.output.mkdir()
 sys.path.insert(0,str(R/'app/hybrid_water'))
 import daily_host as host
 from experimental_project import load,inspect
 from implicit_groundwater_state import enabled
 project=load(a.case,original_output=True);retry=project.solute or project.age or enabled(project) or inspect(project.input_directory)['boundary']['SWBOTB']!=1
 owner='app/hybrid_water/daily_host.py';raw=subprocess.check_output(['git','show',BASE+':'+owner],cwd=R);source=a.output/'canonical_daily_host14.py';source.write_bytes(raw)
 spec=importlib.util.spec_from_file_location('canonical_host14',source);old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old);old.ROOT=R;old.APP=R/'app/hybrid_water'
 report=dict(status='RUNNING',base=BASE,canonical_host_blob=subprocess.check_output(['git','rev-parse',BASE+':'+owner],cwd=R,text=True).strip(),canonical_host_sha256=H(source),current_host_sha256=H(host.__file__),policies={},compiler_executions=0,model_executions=0)
 for label,policy in [('default',None),('full-private','original-private-crop-root-heat-v1')]:
  values=[]
  for role,module in [('canonical',old),('current',host)]:
   out=a.output/(label+'-'+role);out.mkdir()
   result=module.build(a.provider,out,budget_retry=retry,runtime_checkpoint=True,project=project,kernel_opt=a.opt,donor_opt=a.opt,source_only=True,private_state_policy=policy)
   assert result['compiler_executions']==result['model_executions']==0;values.append(result)
  keys=('generated','donor_flags','unchanged_donor_objects','donor_modules','ttutil_modules','ttutil_library')
  assert all(values[0][k]==values[1][k]for k in keys),label
  report['policies'][label]={k:values[0][k]for k in keys}
 report['status']='ACTUAL_DEFAULT_AND_FULL_PRIVATE_COMPILE_INPUTS_LITERAL_TO_CANONICAL'
 (a.output/'EMISSION14.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'])
if __name__=='__main__':main()
