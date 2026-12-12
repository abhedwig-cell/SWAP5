"""Verify already executed native results; preserve original failed postchecks."""
import argparse,json,struct,zlib
from pathlib import Path
from run import sha

def words(path):
 b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
 return struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4])
def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 records=[]
 for opt in ('O0','O2'):
  directory=raw/f'matrix-origin-{opt}-087';old=json.loads((directory/'result.json').read_text());assert not old['complete'] and old['build_complete']
  r=next(iter(old['runs'].values()));assert r['returncode']==0 and 'ANDELST_BOOTSTRAP_FIRST_DAY_PASS' in r['stdout'] and r['seconds']<20
  before=words(directory/'next-day-checkpoint.bin');restored=words(directory/'forcing-window-day-cold-next2-final.bin-restored-initial.bin')
  assert [i for i,(l,r)in enumerate(zip(before,restored))if l!=r]==[3] and (before[3],restored[3])==(509101,509201)
  observed=raw/f'matrix-origin-observe-{opt}-088';d=json.loads((observed/'result.json').read_text());assert d['complete'] and d['explicit_parameter_identity_transition']['all_other_native_words_exact']
  final='forcing-window-day-cold-next2-final.bin';assert (directory/final).read_bytes()==(observed/final).read_bytes()
  text=next(iter(d['runs'].values()))['stdout'];rows=[list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_ENTRY_STATE ')]
  context=json.loads((raw/f'hydraulic-context-{opt}-086/result.json').read_text())['node48'];assert rows[0][5]==context['refusal_conductivity_cm_day']
  K=sorted(set(x[5]for x in rows));assert context['initial_conductivity_cm_day'] not in K
  baseline=json.loads((raw/f'gwl-standard-final-{opt}-046/result.json').read_text());current=json.loads((raw/f'matrix-default-{opt}-090/result.json').read_text())
  assert current['complete'] and len(current['runs'])==19
  for name in baseline['files']:
   assert (raw/f'gwl-standard-final-{opt}-046'/name).read_bytes()==(raw/f'matrix-default-{opt}-090'/name).read_bytes(),name
  records.append(dict(optimization=opt,native_execution_seconds=r['seconds'],parameter_transition_only_word=3,old_parameter=509101,new_parameter=509201,
    final_sha256=sha(directory/final),initial_actual_K_cm_day=rows[0][5],observed_atomic_origin_K_values_cm_day=K,observer_rows=len(rows),standard_routes_unchanged=19,
    original_incomplete_receipt_sha256=sha(directory/'result.json'),observer_receipt_sha256=sha(observed/'result.json')))
 assert records[0]['final_sha256']==records[1]['final_sha256']
 result=dict(outcome='ACTUAL_NATIVE_EXECUTIONS_AND_EXPLICIT_IDENTITY_TRANSITION_POSTCHECK_PASS_O0_O2',records=records,
  scope='Corrected read-only verification of existing087executions plus independent088live observation and090standard preservation. Original087incomplete receipt bytes are retained; no physical replay to repair its obsolete identity assertion.',complete=True,full_goal_achieved=False)
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
