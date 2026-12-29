"""Read exact retained B1/native bytes; no model execution or actor rebinding."""
from pathlib import Path
import argparse,hashlib,io,json,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[2]
def native(body):
 with zipfile.ZipFile(io.BytesIO(body)) as z:return {k:z.read(k) for k in ['result.end','macro.bin']}
def verify(work):
 results=[]
 for opt in ['O0','O2']:
  custody=json.loads((work/('science07-local-'+opt+'-v1/RETAINED_MEMBERS.json')).read_text())
  raw=subprocess.check_output(['git','cat-file','blob',custody['archive_ref']],cwd=ROOT);assert hashlib.sha256(raw).hexdigest()==custody['archive_sha256']
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   prefix='actual-roles/release06-clean-matrix-Windows-O0-v1/proof/hupsel' if opt=='O0' else 'actual-generic'
   old=[json.loads(line) for line in z.read(prefix+'-full/daily.jsonl').splitlines()][:2]
   folder=work/('energy08-qualified-work-v1/application-'+opt+'-v4/original-control')
   current=[json.loads(line) for line in (folder/'daily.jsonl').read_text().splitlines()]
   physical=lambda rows:[{k:v for k,v in row.items() if k not in ['column','revision']} for row in rows]
   assert physical(old)==physical(current)
   assert native(z.read(prefix+'-prefix/accepted-column-1-day-2.zip'))==native((folder/'accepted-column-1-day-2.zip').read_bytes())
  results.append(dict(optimization=opt,original_source=custody['archive_ref'],original_archive_sha256=custody['archive_sha256'],all_daily_physical_fields_exact=True,complete_native_result_end_macro_bin_exact=True))
 for path in ['app/hybrid_water','reference/swap-4.3.1']:
  assert not subprocess.check_output(['git','diff','620cedde7ab87d857cfdd9f3cacfd4d5b1bb1f51','HEAD','--',path],cwd=ROOT),'Unreviewed legacy source change'
 return dict(status='PASS',contexts=results,legacy_B1_unchanged=True,scientific_equivalence_of_extended_physics_to_B1=False,new_model_executions=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=verify(a.work);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])
