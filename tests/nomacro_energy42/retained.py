"""Select actual six E32 compiler outputs and three E40 archived products."""
import hashlib,io,json,pathlib,subprocess,zipfile
from tests.nomacro_energy39.retained import recover as closed_recover
from tests.nomacro_energy34.retained import archive,WIN,UBUNTU
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='42b23695b8106662573893a268e2f76d9ecc7923';SCI='119435762c9c4a0894c525c11cf61785088d68de'
PINS={(WIN,'O0'):'16259179182',(WIN,'O2'):'16260127627',(UBUNTU,'O0'):'16260951832',(UBUNTU,'O2'):'16260996329'}
def recover(output,pin,opt):
 assert (pin,opt) in PINS and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);closed=closed_recover(output/'closed',pin,opt)
 raw=archive(DATA,'integration/nomacro-energy40/RAW/ENERGY40_CURRENT_RAW_V1.zip','0a7e098ad4e89a159531585685f53c84983254a45ce2898d6bd6959449f38a00');aid=PINS[(pin,opt)];body=raw.read('native-main/'+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;bm=json.loads(z.read('build/BUILD.json'));assert bm['actual_source']==SCI and bm['compiler_sha256']==pin and bm['optimization']==opt
 previous=output/'application';previous.mkdir();members={}
 for n in z.namelist():
  if n.startswith('build/') and not n.endswith('/'):
   rel=n.removeprefix('build/')
   if '/' not in rel and (rel in ['BUILD.json','open_water33.o','atmosphere39.o','observer.o'] or rel.endswith('.mod')):
    b=z.read(n);(previous/rel).write_bytes(b);members[rel]=dict(bytes=len(b),sha256=H(b))
 for n in ['open_water33.o','atmosphere39.o','observer.o']:assert H((previous/n).read_bytes())==bm['objects'][n]
 for n in ['mod_soil_energy08.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod']:assert (previous/n).read_bytes()==(output/'closed'/n).read_bytes()
 result=dict(status='ACTUAL_E32_SIX_COMPILED_PRODUCTS_AND_EXACT_THREE_E40_PRODUCTS_RECOVERED_NO_OLD_EXECUTIONS',actual_recovery_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),closed=closed,application_scientific_source=SCI,application_HTTP_id=int(aid),application_HTTP_sha256=H(body),actual_application_BUILD_sha256=H(z.read('build/BUILD.json')),accepted_application_data=DATA,compiler_sha256=pin,optimization=opt,files=members,compiler_executions=0,model_executions=0)
 (output/'REUSED.json').write_text(json.dumps(result,indent=2)+'\n');return result
