"""Recover original E36 baseline and E32 contact at actual matching compiler/flags."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
from tests.nomacro_energy34.retained import archive,WIN,UBUNTU
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
E36='a4e794773eb567c034d9104002d11fa5e3c3eedd';SCI36='569198dc71c07daae25fe627fd07f645fc695365'
E32='014b0fdc99f22d20bd1f3a9a62a8becd686647ea';SCI32='fd1cb3b01c0b754f25a10cc3c88e151b490b3db8'
PINS={(WIN,'O0'):('16250062730','16239110669'),(WIN,'O2'):('16250756462','16238317726'),(UBUNTU,'O0'):('16249624222','16238261466'),(UBUNTU,'O2'):('16249948075','16238367588')}
def recover(output,pin,opt):
 assert (pin,opt) in PINS and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);members={};actors={}
 specs=[('previous',E36,'integration/nomacro-energy36/RAW/ENERGY36_CURRENT_RAW_V1.zip','04f12db7949a2f44d06e9854109e3bb8c4f71371670241e12829248c78ace144','native-main/','build/',SCI36),('contact',E32,'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip','517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb','native/','energy32/primitive/',SCI32)]
 for index,(label,data,path,sha,container,prefix,source) in enumerate(specs):
  raw=archive(data,path,sha);aid=PINS[(pin,opt)][index];body=raw.read(container+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  build=json.loads(z.read(prefix+'BUILD.json'));assert build['actual_source']==source and build['compiler_sha256']==pin and build['optimization']==opt
  for item in z.infolist():
   if item.is_dir() or not item.filename.startswith(prefix):continue
   rel=pathlib.PurePosixPath(item.filename.removeprefix(prefix));assert not rel.is_absolute() and '..' not in rel.parts and item.external_attr>>16&0o170000!=0o120000
   if label=='contact' and str(rel) not in ['BUILD.json','6.o','mod_phase_soil_contact32.mod','mod_soil_energy08.mod','mod_pure_water_phase31.mod']:continue
   p=output/label/rel;assert p.resolve().is_relative_to(output.resolve());p.parent.mkdir(parents=True,exist_ok=True);b=z.read(item.filename);p.write_bytes(b)
   if sys.platform!='win32' and p.name in ['energy36-donor','day_kernel']:p.chmod(p.stat().st_mode|0o111)
   members[label+'/'+rel.as_posix()]=dict(bytes=len(b),sha256=H(b),original_HTTP_member=item.filename,original_HTTP_sha256=H(body),accepted_data=data)
  actors[label]=dict(original_scientific_source=source,compiler_sha256=pin,optimization=opt,actual_original_BUILD_sha256=H(z.read(prefix+'BUILD.json')),original_native_artifact=aid,original_HTTP_sha256=H(body),accepted_data=data)
 for n in ['mod_soil_energy08.mod','mod_pure_water_phase31.mod']:assert (output/'previous'/n).read_bytes()==(output/'contact'/n).read_bytes()
 for n,p in members.items():assert H((output/n).read_bytes())==p['sha256']
 result=dict(status='EXACT_ORIGINAL_E36_AND_E32_NATIVE_PRODUCTS_RECOVERED_NO_OLD_EXECUTIONS',actual_recovery_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_actors=actors,files=members,compiler_executions=0,model_executions=0,original_older_E36_Ubuntu_reader_failure_role_preserved=True)
 (output/'REUSED.json').write_text(json.dumps(result,indent=2)+'\n');return result
