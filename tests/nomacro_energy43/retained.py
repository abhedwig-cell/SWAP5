"""Recover exactly accepted original E40 and E42 native compiler products."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
from tests.nomacro_energy34.retained import archive,WIN,UBUNTU
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
E40='42b23695b8106662573893a268e2f76d9ecc7923';SCI40='119435762c9c4a0894c525c11cf61785088d68de'
E42='296a2e5e2079ced7b829e68b8d7ccd0689bac9d1';SCI42='325861eae56d00f845084dc7554a051a793d59cd'
PINS={(WIN,'O0'):('16259179182','16264773991'),(WIN,'O2'):('16260127627','16265181402'),(UBUNTU,'O0'):('16260951832','16264189793'),(UBUNTU,'O2'):('16260996329','16263608697')}
def recover(output,pin,opt):
 assert (pin,opt) in PINS and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);members={};actors={}
 specs=[('previous',E40,'integration/nomacro-energy40/RAW/ENERGY40_CURRENT_RAW_V1.zip','0a7e098ad4e89a159531585685f53c84983254a45ce2898d6bd6959449f38a00','native-main/','build/',SCI40),('contact',E42,'integration/nomacro-energy42/RAW/ENERGY42_CURRENT_RAW_V1.zip','864fe72908bfb173880731aeaae8a935137d988e0a57d49786c574ae19862323','native-main/','build/',SCI42)]
 for index,(label,data,path,sha,container,prefix,source) in enumerate(specs):
  raw=archive(data,path,sha);aid=PINS[(pin,opt)][index];body=raw.read(container+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  build=json.loads(z.read(prefix+'BUILD.json'));assert build['actual_source']==source and build['compiler_sha256']==pin and build['optimization']==opt
  for item in z.infolist():
   if item.is_dir() or not item.filename.startswith(prefix):continue
   rel=pathlib.PurePosixPath(item.filename.removeprefix(prefix));assert not rel.is_absolute() and '..' not in rel.parts and item.external_attr>>16&0o170000!=0o120000
   if label=='contact' and str(rel) not in ['BUILD.json','9.o','mod_open_atmosphere_phase_soil42.mod','mod_soil_energy08.mod','mod_pure_water_phase31.mod','mod_phase_energy13.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod']:continue
   p=output/label/rel;assert p.resolve().is_relative_to(output.resolve());p.parent.mkdir(parents=True,exist_ok=True);b=z.read(item.filename);p.write_bytes(b)
   if sys.platform!='win32' and p.name in ['energy40-donor','day_kernel']:p.chmod(p.stat().st_mode|0o111)
   members[label+'/'+rel.as_posix()]=dict(bytes=len(b),sha256=H(b),original_HTTP_member=item.filename,original_HTTP_sha256=H(body),accepted_data=data)
  actors[label]=dict(original_scientific_source=source,compiler_sha256=pin,optimization=opt,actual_original_BUILD_sha256=H(z.read(prefix+'BUILD.json')),original_native_artifact=aid,original_HTTP_sha256=H(body),accepted_data=data)
 for n in ['mod_soil_energy08.mod','mod_pure_water_phase31.mod','mod_phase_energy13.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod']:assert (output/'previous'/n).read_bytes()==(output/'contact'/n).read_bytes()
 for n,p in members.items():assert H((output/n).read_bytes())==p['sha256']
 result=dict(status='EXACT_ORIGINAL_E40_AND_E42_NATIVE_PRODUCTS_RECOVERED_NO_OLD_EXECUTIONS',actual_recovery_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_actors=actors,files=members,compiler_executions=0,model_executions=0)
 (output/'REUSED.json').write_text(json.dumps(result,indent=2)+'\n');return result
