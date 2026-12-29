from pathlib import Path
from dataclasses import replace
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
parser=argparse.ArgumentParser(description='Output selector consumer checks; no physical model run')
parser.add_argument('--work',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
import experimental_project as project
import original_output as output
source=R/'reference/swap-4.3.1/projects/2.grassgrowth';p=project.load(source,original_output=True,soil_table_policy='original-tspack-v1');raw=(source/'swap.swp').read_bytes();baseline=output.selection(p);assert baseline is not None
root=args.work;assert root.is_dir() and not list(root.iterdir());rows=[];original=subprocess.Popen
def deny(*a,**kw):raise AssertionError('Compiler/model creation forbidden in output selector unit test')
subprocess.Popen=deny
try:
 for name,suffix,accepted in [('absent',b'',True),('explicit-zero',b'\nSWBR = 0\n',True),('explicit-one',b'\nSWBR = 1\n',False),('ambiguous',b'\nSWBR = 0\nSWBR = 1\n',False),('malformed',b'\nSWBR = invalid\n',False)]:
  case=root/name;case.mkdir();(case/'swap.swp').write_bytes(raw+suffix);subject=replace(p,input_directory=str(case));reason=None
  try:actual=output.selection(subject)
  except ValueError as error:actual=None;reason=str(error)
  assert (actual is not None)==accepted,(name,actual,reason)
  if accepted:assert actual==baseline
  rows.append(dict(case=name,accepted=accepted,reason=reason,input_sha256=hashlib.sha256(raw+suffix).hexdigest()))
finally:subprocess.Popen=original
assert (source/'swap.swp').read_bytes()==raw
q=dict(status='ORIGINAL_WATER_OUTPUT_ABSENT_INACTIVE_SELECTOR_AND_EXPLICIT_REFUSAL_UNIT_PASS',cases=rows,original_input_unchanged=True,compiler_executions=0,model_executions=0,scope='Output-selector consumer unit checks, not physical qualification')
args.report.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
