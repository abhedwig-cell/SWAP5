"""Measure actual mean7 boundary constructor gaps against unexecuted mean2 controls."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from experimental_project import load
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--baseline-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert not a.output.exists();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 manifest=(a.inputs/'INPUTS.json').read_bytes();q=json.loads(manifest);assert len(q['cases'])==80
 report=dict(status='RUNNING_CURRENT_THERMAL_BOUNDARY65_PUBLIC_CONSTRUCTOR_SOURCE_ONLY_CONTROLS',actual_source=head,actual_input_manifest_sha256=H(manifest),cases=[],compiler_executions=0,model_executions=0,source_only_no_runtime_qualification=True,canonical_admission=False)
 for row in q['cases']:
  result=dict(name=row['name'],bottom=row['bottom'],kind=row['kind'])
  for label,root,pins in [('mean7_candidate',a.inputs/row['name'],row['input_inventory']),('mean2_source_only_control',a.baseline_root/row['name'],row['mean2_source_only_inventory'])]:
   assert all(H((root/n).read_bytes())==pin for n,pin in pins.items())
   original_popen=subprocess.Popen
   def no_process(*args,**kwargs):raise AssertionError('Source-only constructor attempted a process')
   try:
    subprocess.Popen=no_process
    project=load(root,original_output=True,soil_table_policy='original-tspack-v1',water_polish_policy='strict-water-always-polish-v1')
    result[label]=dict(accepted=True,nodes=project.nodes,input_inventory=dict(project.input_inventory))
   except (ValueError,RuntimeError) as error:result[label]=dict(accepted=False,error_type=type(error).__name__,reason=str(error))
   finally:subprocess.Popen=original_popen
   assert all(H((root/n).read_bytes())==pin for n,pin in pins.items())
  report['cases'].append(result)
 report['mean7_refusals']=sum(not r['mean7_candidate']['accepted'] for r in report['cases']);report['mean2_source_only_acceptances']=sum(r['mean2_source_only_control']['accepted'] for r in report['cases'])
 report['status']='EIGHTY_ACTUAL_THERMAL_BOUNDARY65_MEAN7_AND_SOURCE_ONLY_MEAN2_PUBLIC_CONSTRUCTOR_RESULTS_RECORDED_NOT_RUNTIME_QUALIFIED'
 a.output.write_bytes(json.dumps(report,indent=2).encode()+b'\n');print(report['status'],report['mean7_refusals'],report['mean2_source_only_acceptances'],flush=True)
if __name__=='__main__':main()
