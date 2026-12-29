"""Compare genuine parent descriptor on six old inputs; inspect eight new domains."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water')]
from coefficient58_calendar import descriptor
from experimental_project import inspect
PARENT='1d2a926f014a3bcc7abc9c1b3eceb5ddc16cbea4'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--parent-inputs',type=Path,required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 old=subprocess.check_output(['git','cat-file','blob',PARENT+':app/hybrid_water/coefficient58_calendar.py'],cwd=R);namespace={};exec(compile(old,'genuine-canonical58-descriptor','exec'),namespace)
 rows=[];old_rows=json.loads((a.parent_inputs/'SOURCE.json').read_bytes())['rows'];assert len(old_rows)==6
 for row in old_rows:
  path=a.parent_inputs/row['name'];text=(path/'swap.swp').read_text(encoding='cp1252');info=inspect(path,original_output=True)
  current=descriptor(info['selectors'],info['boundary'],text);previous=namespace['descriptor'](info['selectors'],info['boundary'],text);assert current==previous
  rows.append(dict(name=row['name'],role='OLD58_SELECTOR_EXACT_UNCHANGED',descriptor=current))
 new_rows=json.loads((a.inputs/'SOURCE.json').read_bytes())['rows'];assert len(new_rows)==8
 for row in new_rows:
  path=a.inputs/row['name'];assert all(H((path/n).read_bytes())==v for n,v in row['inventory'].items());text=(path/'swap.swp').read_text(encoding='cp1252');info=inspect(path,original_output=True)
  current=descriptor(info['selectors'],info['boundary'],text);assert current['calendar59'] and current['clock'] and current['month']==1 and current['dates']==0 and current['input_domain'] in (5902,5904) and len(current['native_codec'])==8
  try:namespace['descriptor'](info['selectors'],info['boundary'],text)
  except ValueError as error:assert 'clock/month composition' in str(error)
  else:raise AssertionError('New selection was not originally refused')
  rows.append(dict(name=row['name'],role='NEW59_SEPARATE_INPUT_NATIVE_DOMAIN_NOT_RUNTIME_QUALIFIED',descriptor=current))
 report=dict(status='SIX_OLD58_DESCRIPTORS_EXACT_AND_EIGHT_NEW59_EXPLICIT_DOMAINS_PASS_SOURCE_ONLY',actual_parent=PARENT,parent_descriptor_sha256=H(old),actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),contexts=rows,compiler_executions=0,model_executions=0,excluded_tillage9_model_periods=0,canonical_admission=False)
 with a.report.open('x',encoding='utf8') as f:json.dump(report,f,indent=2);f.write('\n')
 print(report['status'])


if __name__=='__main__':main()
