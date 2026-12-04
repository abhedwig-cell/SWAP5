"""Selected new CDE compositions; retain every original outcome without fallback."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess,sys,time
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference-work','build','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--case',action='append');p.add_argument('--days',choices=[3,35],type=int,default=3);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir()) and not a.output.exists();a.output.mkdir()
 source=json.loads((a.inputs/'SOURCE.json').read_bytes());rows=[v for v in source['rows'] if not a.case or v['name'] in a.case];assert rows and (not a.case or {v['name'] for v in rows}==set(a.case))
 q=dict(status='RUNNING_SELECTED_NEW_CDE56_COMPOSITIONS_NOT_ADMITTED',actual_source=head,optimization=a.optimization,selected_days=a.days,actual_input_manifest_sha256=H((a.inputs/'SOURCE.json').read_bytes()),selected_contexts=[v['name'] for v in rows],contexts=[],unchanged_qualified_full_periods_reexecuted=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 for row in rows:
  name=row['name'];inputs=a.inputs/name
  for filename,digest in row['inventory'].items():assert H((inputs/filename).read_bytes())==digest
  text=(inputs/'swap.swp').read_text(encoding='cp1252')
  def selector(key):
   v=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([+-]?\d+)\s*(?:!.*)?$',text);assert len(v)==1,key;return int(v[0])
  sorption=selector('SWSP');assert sorption in (0,1)
  soil='original-external-affine-cde-nonlinear-stock-polish56-v1' if sorption else 'original-external-affine-coefficients-exact-derivative-input-witness55-v1'
  water='coefficient-strict-water-1e-12-rollback-retry55-v2' if selector('SWKIMPL')==0 else 'strict-water-always-polish-v1'
  build=a.build/name;build.mkdir();output=a.output/name
  cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/coefficient56_feedback.py','--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--output',output,'--optimization',a.optimization,'--days',str(a.days),'--soil-table-policy',soil,'--water-polish-policy',water]
  item=dict(name=name,command=list(map(str,cmd)),explicit_soil_policy=soil,explicit_water_policy=water,status='RUNNING_NOT_QUALIFIED');q['contexts'].append(item);save();started=time.perf_counter()
  try:
   with (a.output/(name+'.stdout')).open('xb') as out,(a.output/(name+'.stderr')).open('xb') as err:v=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=420)
   item['returncode']=v.returncode
  except subprocess.TimeoutExpired as error:item.update(returncode=None,error=repr(error))
  item['seconds']=time.perf_counter()-started
  if (output/'RESULT.json').exists():
   raw=(output/'RESULT.json').read_bytes();value=json.loads(raw);item.update(actual_result_sha256=H(raw),original_result_status=value['status'],actual_BUILD_sha256=value.get('actual_BUILD_sha256'),actual_binary_producer=value['actual_source'])
  item['status']='LEDGER_NATIVE_OUTPUT_PASS_INDEPENDENT_INVENTORY_PENDING' if item.get('returncode')==0 else 'FAILED_OR_CENSORED_NOT_QUALIFIED';save();print('CDE56_SELECTED_CONTEXT',a.optimization,name,item['status'],flush=True)
 q.update(status='SELECTED_NEW_CDE56_COMPOSITIONS_TERMINAL_ALL_ORIGINAL_ROLES_RETAINED',successful_ledger_native_contexts=sum(v['returncode']==0 for v in q['contexts']),failed_or_censored_contexts=sum(v['returncode']!=0 for v in q['contexts']));save()
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 print(q['status'],q['successful_ledger_native_contexts'],q['failed_or_censored_contexts'],flush=True)


if __name__=='__main__':main()
