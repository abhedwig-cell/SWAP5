"""Select unchanged legacy seasons only by closed source and actual emission."""
import argparse,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir()
 from verify_scope import check
 closed=check()
 case=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
 subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('verify_compact_emission14.py')),'--provider',str(a.provider),'--case',str(case),'--opt',a.opt,'--output',str(a.output/'emission')],cwd=R,check=True)
 emission=json.loads((a.output/'emission/EMISSION14.json').read_bytes());assert emission['status']=='ACTUAL_DEFAULT_AND_FULL_PRIVATE_COMPILE_INPUTS_LITERAL_TO_CANONICAL'
 report=dict(status='NOT_SELECTED_IMPACT_UNCHANGED_FULL_REFERENCE_EMISSION',source_guard=closed,emission=emission,full_legacy_seasons_selected=False,new_compact_science_owner='.github/workflows/architecture-compact-state14.yml',reason='Default and full-private generated Fortran, flags and original object/module/library inputs are literal to admitted canonical. Changed compact state is qualified by its own actual annual/restart/refusal campaign; no unchanged five-year replay for this optional seam.',legacy_model_periods_reexecuted=0,planned_unchanged_warm_reference_days_not_selected_per_opt=4*1827,not_a_new_scientific_pass=True)
 (a.output/'SELECTION14.json').write_text(json.dumps(report,indent=2)+'\n')
 if os.environ.get('GITHUB_OUTPUT'):
  with open(os.environ['GITHUB_OUTPUT'],'a')as f:f.write('full_legacy_seasons=false\n')
 print(report['status'])
if __name__=='__main__':main()
