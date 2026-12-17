"""Read-only authentication of retained clock actors against a fresh coherent build.

This never changes public restart admission, rewrites an old bundle, or labels
an inherited trajectory as a new model run. Old cache incoherence stays explicit.
"""
import hashlib,io,json,subprocess
from pathlib import Path
from execution_image14 import compare_images
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={'28380cbdfbeed20431f4e87c23b0a4c07c2c4c40','e4425926f3deb5a2a555b76b5c3ee1b05fa075f0'}

def authenticate(bundle):
 bundle=Path(bundle);m=json.loads((bundle/'APPLICATION.json').read_bytes());pin=m['host_source_head'];assert pin in PINS
 from verify_scope import require_commit
 require_commit(pin)
 assert m['schema']=='macro-v5-biology-season/1'and m['project']['mode']==1 and m['project']['maximum_caller_interval_days']==.001 and m['project']['complete_days']==481 and m['native_limit_seconds']==20
 assert m['project']['calendar']==[['1998-01-01','1998-09-30','wintcer1','1'],['1999-01-01','1999-04-26','wintcer2','1']]
 for name,digest in m['sources'].items():assert H((bundle/'source'/name).read_bytes())==digest
 for name,digest in m['project']['native_input_files'].items():assert H((bundle/'input/native-input'/name).read_bytes())==digest
 paths=list(dict.fromkeys([*m['host_sources'],*[r['source']for r in m['build']['compile']]]));raw=subprocess.check_output(['git','cat-file','--batch'],cwd=R,input=('\n'.join(pin+':'+p for p in paths)+'\n').encode());stream=io.BytesIO(raw);bodies={}
 for path in paths:
  header=stream.readline().split();assert len(header)==3 and header[1]==b'blob';body=stream.read(int(header[2]));assert stream.read(1)==b'\n';bodies[path]=body
 recipes={}
 for path,digest in [*m['host_sources'].items(),*[(r['source'],r['source_sha256'])for r in m['build']['compile']]]:
  body=bodies[path]
  if H(body)==digest:recipes[path]='Exact Git blob bytes'
  else:
   assert H(body.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))==digest,path
   recipes[path]='Exact Git LF blob with Windows CRLF checkout conversion'
 exe=bundle/'native-build'/Path(m['build']['executable']).name
 assert m['build']['build_complete']and H(exe.read_bytes())==m['build']['executable_sha256']
 assert m['binding']==H(json.dumps(dict(project=m['project'],sources=m['sources'],executable=m['build']['executable_sha256'],host=m['host_sources']),sort_keys=True).encode())
 return m,exe,dict(actual_source_pin=pin,actual_binding=m['binding'],exact_checkout_recipes=recipes)

def verify_equivalent(previous,current):
 from macro_biology14 import verify_bundle
 old,exe,authority=authenticate(previous);new,newexe=verify_bundle(current)
 assert old['project']==new['project']and old['sources']==new['sources']and old['material']==new['material']
 assert old['build']['compiler_sha256']==new['build']['compiler_sha256']and old['build']['optimization']==new['build']['optimization']
 assert [(r['source'],r['source_sha256'])for r in old['build']['compile']]==[(r['source'],r['source_sha256'])for r in new['build']['compile']]
 flags=lambda b:[f for f in b['flags']if not f.startswith(('-I','-J'))]
 assert flags(old['build'])==flags(new['build'])
 proof=dict(role='AUTHENTICATED_RETAINED_CLOCK_TRAJECTORY_WITH_EXACT_COHERENT_NATIVE_IMAGE_NOT_NEW_MODEL_RUN',original_actor=authority,current_binding=new['binding'],native_image=compare_images(exe,newexe),all_compiled_source_bytes_and_physical_flags_exact=True,all_scientific_input_bytes_exact=True,old_cache_coherence_claim=False,public_cross_build_restart_permission=False)
 return old,proof
