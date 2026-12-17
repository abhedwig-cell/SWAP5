"""Authenticate the actual original14 TSUM actor; never label it a newer model run."""
import hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2];PIN='6cf789861deaacd1faee520187e839a3d921afc0';H=lambda b:hashlib.sha256(b).hexdigest()
def verify_prior(bundle):
 from verify_scope import require_commit
 require_commit(PIN)
 bundle=Path(bundle);m=json.loads((bundle/'APPLICATION.json').read_bytes());assert m['schema']=='macro-v5-biology-season/1'and m['project']['mode']==2 and m['project']['profile']=='fixed-IDEV2-Andelst-DVS-roots'and m['project']['complete_days']==481 and m['native_limit_seconds']==20
 assert m['project']['calendar']==[['1998-01-01','1998-08-20','wintcer1','1'],['1999-01-01','1999-04-26','wintcer2','1']]
 for name,digest in m['sources'].items():assert H((bundle/'source'/name).read_bytes())==digest
 for name,digest in m['project']['native_input_files'].items():assert H((bundle/'input/native-input'/name).read_bytes())==digest
 # One batch retrieves the immutable actual source actor, with no projected
 # execution of old guards and no alternate/moving provider checkout.
 paths=list(dict.fromkeys([*m['host_sources'],*[r['source']for r in m['build']['compile']]]));keys=[PIN+':'+p for p in paths];raw=subprocess.check_output(['git','cat-file','--batch'],cwd=R,input=('\n'.join(keys)+'\n').encode());import io
 stream=io.BytesIO(raw);bodies={}
 for path in paths:
  header=stream.readline().split();assert len(header)==3 and header[1]==b'blob';body=stream.read(int(header[2]));assert stream.read(1)==b'\n';bodies[path]=body
 recipes={}
 def exact_checkout(path,digest):
  raw=bodies[path]
  if H(raw)==digest:recipes[path]='Exact Git blob bytes';return
  crlf=raw.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
  assert H(crlf)==digest,('Actual source bytes differ beyond explicit Windows checkout EOL recipe',path)
  recipes[path]='Exact Git LF blob with Windows CRLF checkout conversion'
 for name,digest in m['host_sources'].items():exact_checkout(name,digest)
 for row in m['build']['compile']:exact_checkout(row['source'],row['source_sha256'])
 exe=bundle/'native-build'/Path(m['build']['executable']).name;assert m['build']['build_complete']and H(exe.read_bytes())==m['build']['executable_sha256']
 assert m['binding']==H(json.dumps(dict(project=m['project'],sources=m['sources'],executable=m['build']['executable_sha256'],host=m['host_sources']),sort_keys=True).encode())
 return m,dict(role='AUTHENTICATED_ACTUAL_ORIGINAL_TSUM_ACTOR_NOT_CURRENT_MODEL_PASS',source_pin=PIN,actual_binding=m['binding'],compiled_sources=len(m['build']['compile']),all_original_host_source_and_executable_bytes_bound=True,exact_checkout_recipes=recipes)
