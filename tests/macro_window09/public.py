"""One ordinary public wrapper continuation and unmodified old-checkpoint refusal."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--window',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads(a.build.read_text());assert r['build_complete']and H(r['executable'])==r['executable_sha256']
out=a.output;out.mkdir(parents=True,exist_ok=False);runs={}
env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'}
for label,checkpoint in [('wet',a.window/'prefix.bin'),('old-refusal',a.original)]:
 target=out/(label+'.bin');argv=list(map(str,[sys.executable,'-B',ROOT/'app/hybrid_water/macro_window09.py','--input',a.prepared/'case','--v5-declaration',a.prepared/'declaration.json','--native',r['executable'],'--work',out/(label+'-input'),'--checkpoint',checkpoint,'--output',target]))
 start=time.monotonic()
 try:q=subprocess.run(argv,capture_output=True,env=env,timeout=20);call=dict(argv=argv,returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=False)
 except subprocess.TimeoutExpired as e:call=dict(argv=argv,returncode=None,stdout=str(e.stdout),stderr=str(e.stderr),seconds=time.monotonic()-start,limit_seconds=20,censored=True)
 runs[label]=call;(out/'result.json').write_text(json.dumps(dict(complete=False,runs=runs),indent=2)+'\n')
 assert not call['censored']
 if label=='wet':assert call['returncode']==0 and target.read_bytes()==(a.window/'wet.bin').read_bytes()
 else:assert call['returncode']!=0 and not target.exists()and not Path(str(target)+'-initial.bin').exists()
result=dict(complete=True,runs=runs,public_native_complete_image_exact=True,old_refusal_no_partial_output=True,original_sha256=H(a.original),old_primary_prefix_repeated=0)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(complete=True,public_native_complete_image_exact=True,old_refusal_no_partial_output=True)))
