"""Recover actual original E43 products, matching original compiler and flags."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
from tests.nomacro_energy34.retained import archive,WIN,UBUNTU
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='3996f1865117766ff2d76e780257305257b1abbb';SCI='6e9a5b4451a2799309b4a2f3b764a9bc53962b65'
PINS={(WIN,'O0'):'16270556269',(WIN,'O2'):'16269434385',(UBUNTU,'O0'):'16268598859',(UBUNTU,'O2'):'16270685517'}
def recover(output,pin,opt):
 assert (pin,opt) in PINS and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 raw=archive(DATA,'integration/nomacro-energy43/RAW/ENERGY43_CURRENT_RAW_V1.zip','dc8fc9889e6b3ae613bd77400a449649caa892cda15bb73811e3c3bb5a67e7ae')
 aid=PINS[(pin,opt)];body=raw.read('native-main/'+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 meta=json.loads(z.read('build/BUILD.json'));assert meta['actual_source']==SCI and meta['compiler_sha256']==pin and meta['optimization']==opt and not meta['retained_baseline_has_different_optimization']
 output.mkdir(exist_ok=False);members={}
 for info in z.infolist():
  if info.is_dir() or not info.filename.startswith('build/'):continue
  rel=pathlib.PurePosixPath(info.filename.removeprefix('build/'));assert not rel.is_absolute() and '..' not in rel.parts and info.external_attr>>16&0o170000!=0o120000
  p=output/'application'/rel;assert p.resolve().is_relative_to(output.resolve());p.parent.mkdir(parents=True,exist_ok=True);b=z.read(info.filename);p.write_bytes(b);members[rel.as_posix()]={'bytes':len(b),'sha256':H(b)}
 for name,sha in meta['objects'].items():assert H((output/'application'/name).read_bytes())==sha
 result=dict(status='EXACT_ORIGINAL_E43_NATIVE_MATCHING_COMPILER_PRODUCTS_RECOVERED',original_scientific_source=SCI,original_HTTP_id=int(aid),original_HTTP_sha256=H(body),original_BUILD_sha256=H(z.read('build/BUILD.json')),accepted_data=DATA,compiler_sha256=pin,optimization=opt,files=members,compiler_executions=0,model_executions=0)
 (output/'REUSED.json').write_text(json.dumps(result,indent=2)+'\n');return result
