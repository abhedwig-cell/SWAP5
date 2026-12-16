"""One predeclared isolated compile discriminator, never a budget extension."""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();work=a.root.resolve();ev=work/'macro-general07-evidence';old_path=work/'macro-general07-O2/public001/native-build/BUILD.json';old=json.loads(old_path.read_text());row=old['compile'][-1]
assert row['source']=='src/runtime/mod_fmr_production_application_bootstrap.f90'and row['command']['censored']and row['command']['limit_seconds']==60
assert H((ROOT/row['source']).read_bytes())==row['source_sha256']
build=work/'macro-general07-O2/isolated-bootstrap001';build.mkdir();obj=build/'bootstrap.o';argv=row['command']['argv'].copy();argv=[x for x in argv if not x.startswith('-J')];argv.insert(1,'-J'+str(build));argv[-1]=str(obj)
start=time.monotonic()
try:
 q=subprocess.run(argv,cwd=build,env={**os.environ,'PATH':str(Path(argv[0]).parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60);c=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
except subprocess.TimeoutExpired as e:c=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
c.update(argv=argv,seconds=time.monotonic()-start,limit_seconds=60)
r=dict(scope='One isolated unchanged-source compile only. Original censor retained; no numerical PASS or compiler budget change.',source=row['source'],source_sha256=row['source_sha256'],original_producer=old['source_head'],compiler_sha256=old['compiler_sha256'],command=c,complete=c['returncode']==0 and not c['censored']and c['seconds']<=60)
if r['complete']:
 r['object_sha256']=H(obj.read_bytes())
 for prior in old['compile'][:-1]:
  assert prior.get('object_sha256')and H(Path(prior['object']).read_bytes())==prior['object_sha256']and H((ROOT/prior['source']).read_bytes())==prior['source_sha256']
 row=dict(row,object=str(obj),object_sha256=r['object_sha256'],command=c);old['compile'][-1]=row;old['status']='VERIFIED_PARTIAL_OBJECT_REUSE_ONLY';old['build_complete']=False
 (ev/'isolated-bootstrap001-REUSE.json').write_text(json.dumps(old,indent=2)+'\n')
(ev/'isolated-bootstrap001-RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));raise SystemExit(0 if r['complete']else 1)
