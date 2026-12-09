"""Recover actual E32 products and E39 compiler TYPE interface, without old executions."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy39.retained import recover as closed,archive,WIN,UBUNTU
H=lambda b:hashlib.sha256(b).hexdigest();DATA39='e24154f9aa7dae36df4e961ef21a467e2eeb4d1e';SCI39='a4f0d5be2a21502d4fbc88e8c634801d3704112a'
PINS={(WIN,'O0'):'16258536087',(WIN,'O2'):'16258610107',(UBUNTU,'O0'):'16257337922',(UBUNTU,'O2'):'16257647644'}
def recover(output,pin,opt):
 output.mkdir(exist_ok=False);cr=closed(output/'closed',pin,opt);z=archive(DATA39,'integration/nomacro-energy39/RAW/ENERGY39_CURRENT_RAW_V1.zip','a39fc3e92987197aee783ce786993d4d429ccabbd330d9a50e57a76ea449393f');aid=PINS[(pin,opt)];body=z.read('native-main/'+aid+'.zip');n=zipfile.ZipFile(io.BytesIO(body));assert n.testzip() is None;bm=json.loads(n.read('build/BUILD.json'));assert bm['actual_source']==SCI39 and bm['compiler_sha256']==pin and bm['optimization']==opt
 cmd=bm['commands'][0];assert '-c' in cmd and cmd[cmd.index('-c')+1].replace('\\','/').endswith('src/process/mod_atmosphere_phase_soil39.f90') and '-'+opt in cmd
 assert subprocess.check_output(['git','cat-file','blob',SCI39+':src/process/mod_atmosphere_phase_soil39.f90'],cwd=ROOT)==subprocess.check_output(['git','cat-file','blob','HEAD:src/process/mod_atmosphere_phase_soil39.f90'],cwd=ROOT)
 target=output/'interface';target.mkdir();(target/'BUILD.json').write_bytes(n.read('build/BUILD.json'));b=n.read('build/mod_atmosphere_phase_soil39.mod');(target/'mod_atmosphere_phase_soil39.mod').write_bytes(b)
 receipt=dict(original_actual_compilation_source=SCI39,unit='src/process/mod_atmosphere_phase_soil39.f90',module_sha256=H(b),original_HTTP_id=int(aid),original_HTTP_sha256=H(body),original_BUILD_sha256=H(n.read('build/BUILD.json')),actual_compile_argv=cmd,compiler_sha256=pin,optimization=opt,type_interface_only=True,old_atmosphere39_runtime_linked=False)
 (target/'TYPE_INTERFACE.json').write_text(json.dumps(receipt,indent=2)+'\n');r=dict(closed=cr,interface=receipt,compiler_executions=0,model_executions=0);(output/'REUSED.json').write_text(json.dumps(r,indent=2)+'\n');return r
