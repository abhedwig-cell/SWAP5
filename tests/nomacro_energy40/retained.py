"""Recover original E37 baseline and E32 contact at actual matching compiler/flags."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
from tests.nomacro_energy34.retained import archive,WIN,UBUNTU
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
E37='99ca882e0e677788db7f3ece054789fa600499a4';SCI37='cb3851a5969901ea471673826eae3d2ab18cef10'
E39='e24154f9aa7dae36df4e961ef21a467e2eeb4d1e';SCI39='a4f0d5be2a21502d4fbc88e8c634801d3704112a'
PINS={(WIN,'O0'):('16254391341','16258536087'),(WIN,'O2'):('16254032043','16258610107'),(UBUNTU,'O0'):('16253806863','16257337922'),(UBUNTU,'O2'):('16254525485','16257647644')}
def recover(output,pin,opt):
 assert (pin,opt) in PINS and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);members={};actors={}
 specs=[('previous',E37,'integration/nomacro-energy37/RAW/ENERGY37_CURRENT_RAW_V1.zip','7fd100781903acbf542efed961a0b8c93e8240a0abeab4d61f2d0f3bd486af1b','native-main/','build/',SCI37),('contact',E39,'integration/nomacro-energy39/RAW/ENERGY39_CURRENT_RAW_V1.zip','a39fc3e92987197aee783ce786993d4d429ccabbd330d9a50e57a76ea449393f','native-main/','build/',SCI39)]
 for index,(label,data,path,sha,container,prefix,source) in enumerate(specs):
  raw=archive(data,path,sha);aid=PINS[(pin,opt)][index];body=raw.read(container+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  build=json.loads(z.read(prefix+'BUILD.json'));assert build['actual_source']==source and build['compiler_sha256']==pin and build['optimization']==opt
  for item in z.infolist():
   if item.is_dir() or not item.filename.startswith(prefix):continue
   rel=pathlib.PurePosixPath(item.filename.removeprefix(prefix));assert not rel.is_absolute() and '..' not in rel.parts and item.external_attr>>16&0o170000!=0o120000
   if label=='contact' and str(rel) not in ['BUILD.json','6.o','mod_atmosphere_phase_soil39.mod','mod_soil_energy08.mod','mod_pure_water_phase31.mod','mod_phase_energy13.mod']:continue
   p=output/label/rel;assert p.resolve().is_relative_to(output.resolve());p.parent.mkdir(parents=True,exist_ok=True);b=z.read(item.filename);p.write_bytes(b)
   if sys.platform!='win32' and p.name in ['energy37-donor','day_kernel']:p.chmod(p.stat().st_mode|0o111)
   members[label+'/'+rel.as_posix()]=dict(bytes=len(b),sha256=H(b),original_HTTP_member=item.filename,original_HTTP_sha256=H(body),accepted_data=data)
  actors[label]=dict(original_scientific_source=source,compiler_sha256=pin,optimization=opt,actual_original_BUILD_sha256=H(z.read(prefix+'BUILD.json')),original_native_artifact=aid,original_HTTP_sha256=H(body),accepted_data=data)
 for n in ['mod_soil_energy08.mod','mod_pure_water_phase31.mod','mod_phase_energy13.mod']:assert (output/'previous'/n).read_bytes()==(output/'contact'/n).read_bytes()
 for n,p in members.items():assert H((output/n).read_bytes())==p['sha256']
 result=dict(status='EXACT_ORIGINAL_E37_AND_E39_NATIVE_PRODUCTS_RECOVERED_NO_OLD_EXECUTIONS',actual_recovery_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_actors=actors,files=members,compiler_executions=0,model_executions=0,original_older_E37_Ubuntu_reader_failure_role_preserved=True)
 (output/'REUSED.json').write_text(json.dumps(result,indent=2)+'\n');return result
