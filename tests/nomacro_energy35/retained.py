"""Recover actual E34 native products at accepted original compiler identities."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
from tests.nomacro_energy34.retained import archive,WIN,UBUNTU
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='9e75b04eb5dc7dbec03b2077ffe04108169cbbf6';SOURCE='d3371a24dfde57df504fb4dd2d59c27bc7093b07'
SHA='fb2445b89230aa24c29ab637b5193ab6620be86dc9e6469361d497b021578c92'
PINS={(WIN,'O0'):'16244266754',(WIN,'O2'):'16244521363',(UBUNTU,'O0'):'16242894224',(UBUNTU,'O2'):'16244208711'}
def recover(output,pin,opt):
 assert (pin,opt) in PINS and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);raw=archive(DATA,'integration/nomacro-energy34/RAW/ENERGY34_CURRENT_RAW_V1.zip',SHA)
 aid=PINS[(pin,opt)];body=raw.read('native-main/'+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 meta=json.loads(z.read('build/BUILD.json'));assert meta['actual_source']==SOURCE and meta['compiler_sha256']==pin and meta['optimization']==opt
 members={}
 for item in z.infolist():
  if item.is_dir() or not item.filename.startswith('build/'):continue
  rel=pathlib.PurePosixPath(item.filename.removeprefix('build/'));assert not rel.is_absolute() and '..' not in rel.parts and item.external_attr>>16&0o170000!=0o120000
  p=output/'previous'/rel;assert p.resolve().is_relative_to(output.resolve());p.parent.mkdir(parents=True,exist_ok=True);b=z.read(item.filename);p.write_bytes(b)
  if sys.platform!='win32' and p.name in ['energy34-donor','day_kernel']:p.chmod(p.stat().st_mode|0o111)
  members['previous/'+rel.as_posix()]=dict(bytes=len(b),sha256=H(b),original_HTTP_member=item.filename)
 for n,pin0 in members.items():assert H((output/n).read_bytes())==pin0['sha256']
 r=dict(status='EXACT_ORIGINAL_E34_NATIVE_PRODUCTS_RECOVERED_NO_OLD_EXECUTIONS',original_scientific_source=SOURCE,compiler_sha256=pin,optimization=opt,actual_original_BUILD_sha256=H(z.read('build/BUILD.json')),original_native_artifact=aid,original_HTTP_sha256=H(body),accepted_data=DATA,accepted_current_SHA256=SHA,files=members,compiler_executions=0,model_executions=0,old_identity_changed=False)
 (output/'REUSED.json').write_text(json.dumps(r,indent=2)+'\n');return r
