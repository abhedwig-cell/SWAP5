"""Recover six exact accepted E45/E15/E32 objects and module interfaces."""
import io,json,pathlib,subprocess,sys,zipfile,hashlib
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy39.retained import archive,WIN,UBUNTU
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='9dd0cd23cf90d73781babdc4c97607f5c39ec5d4';SCI='bfbc097e450ef717e86bd18707116e056f74c236';SHA='9aa63f66eeb43a9564937f04db2d5ceaeee5264ab66845de6bfbbbc5d9f6f1e9'
PINS={(WIN,'O0'):('16278919746','d707fb0f8e5de8b0d62b22230291b895320ef5cc14a83db02666928764ee4885'),(WIN,'O2'):('16280955670','075d535d867b5295f69372c491c87528f85a2ad68d0ab671f075ab917a1ffef5'),(UBUNTU,'O0'):('16280795803','7cb2c037d90a31a21422f892ff9e7c2565cd2d9129228592d7611a660ca149bb'),(UBUNTU,'O2'):('16280350942','16b9f17f0eee86e18d074b4f9c4ec50f81254e6645cec9627a6d263ba4923d8a')}
def recover(output,pin,opt):
 z=archive(DATA,'integration/nomacro-energy45/RAW/ENERGY45_CURRENT_RAW_V1.zip',SHA);aid,sha=PINS[pin,opt];body=z.read('native-main/'+aid+'.zip');assert H(body)==sha;n=zipfile.ZipFile(io.BytesIO(body));assert n.testzip() is None;bm=json.loads(n.read('build/BUILD.json'));assert bm['actual_source']==SCI and bm['compiler_sha256']==pin and bm['optimization']==opt
 output.mkdir(exist_ok=False)
 for member in n.namelist():
  p=pathlib.PurePosixPath(member)
  if len(p.parts)==2 and p.parts[0]=='build' and (p.suffix in ['.o','.mod'] or p.name=='BUILD.json'):(output/p.name).write_bytes(n.read(member))
 for name,sha in bm['objects'].items():assert H((output/name).read_bytes())==sha
 r=dict(status='ACTUAL_ACCEPTED_E45_NATIVE_COMPILER_PRODUCTS_RECOVERED_NO_OLD_EXECUTION',data=DATA,archive_sha256=SHA,original_HTTP_id=int(aid),original_HTTP_sha256=H(body),original_actual_compilation_source=SCI,original_BUILD_sha256=H(n.read('build/BUILD.json')),compiler_sha256=pin,optimization=opt,compiler_executions=0,model_executions=0)
 (output/'RECOVERED.json').write_text(json.dumps(r,indent=2)+'\n');return r
