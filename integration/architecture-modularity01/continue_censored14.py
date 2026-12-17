"""One ordinary same-build cold continuation; no automatic retry loop or new budget."""
import argparse,hashlib,json,os,subprocess,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_biology14 import verify_bundle
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in('bundle','prefix','previous-run','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();m,_=verify_bundle(a.bundle);result=json.loads((a.previous_run/'RESULT.json').read_bytes());assert result['status']=='NATIVE_CENSORED'and result['binding']==m['binding']and not a.output.exists()
 checkpoint=a.previous_run/'latest-accepted.zip'
 with zipfile.ZipFile(checkpoint)as z:r=json.loads(z.read('record.json'));assert r['day']==result['accepted_day']and r['binding']==m['binding']and len(r['rows'])==r['day']
 receipt=dict(role='EXACT_IMAGE_TEST_ONLY_WOFOST_RESUMPTION_NOT_NEW_FULL_RUN',through_day=r['day'],previous_run=str(a.previous_run.resolve()),previous_prefix=str(a.prefix.resolve()),ordinary_same_build_cold_continuation=True,automatic_retries=0,native_limit_seconds=20,prior_censored_attempt_retained=True,origin_sha256=H(checkpoint.read_bytes()),reason='One predeclared ordinary continuation with no other local model/compiler/source-test/archive-pack workload; timing refusal stays a distinct failed attempt.')
 argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--macro-biology','wofost','--build-bundle',a.bundle,'--restart',checkpoint,'--output',a.output]
 a.output.with_suffix('.authority.json').write_text(json.dumps(receipt,indent=2)+'\n')
 with a.output.with_suffix('.stdout').open('wb')as so,a.output.with_suffix('.stderr').open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
 assert H(checkpoint.read_bytes())==receipt['origin_sha256'];receipt['returncode']=q.returncode
 if a.output.exists():(a.output/'INHERITED_SEGMENT14.json').write_text(json.dumps(receipt,indent=2)+'\n')
 a.output.with_suffix('.authority.json').write_text(json.dumps(receipt,indent=2)+'\n');raise SystemExit(q.returncode)
if __name__=='__main__':main()
