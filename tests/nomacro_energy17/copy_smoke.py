"""Current Windows native build/copy launch only; zero repeated physical periods."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy17 import original_project as model
H=lambda b:hashlib.sha256(b).hexdigest();p=argparse.ArgumentParser();p.add_argument('--parent-run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();origin=a.parent_run.resolve();output=a.output.resolve()
old=subprocess.check_output(['git','cat-file','blob','d4ec67033fae4d890c4c84071e82d4e01208dd44:app/soil_energy17/original_project.py'],cwd=ROOT)
actual=(ROOT/'app/soil_energy17/original_project.py').read_bytes().replace(b'\r\n',b'\n')
before=b"shutil.copyfile(host.executable(parent,'day_kernel'),kernel)";after=b"shutil.copy2(host.executable(parent,'day_kernel'),kernel)"
assert old.count(before)==1 and old.replace(before,after)==actual
meta=model.build(origin/'parent',origin/'provider/build',output,a.opt,origin/'case',origin/'energy17.dat')
binary=model.host.executable(output,'day_kernel');parent=model.host.executable(origin/'parent','day_kernel');assert H(binary.read_bytes())==H(parent.read_bytes())
model.identity(output,origin/'case',origin/'energy17.dat')
# EOF is intentionally no physical input: process creation demonstrates actual
# OS launch, while no model day or kernel state update is requested.
q=subprocess.run([str(binary)],input=b'',capture_output=True,timeout=10);(output/'COPY_LAUNCH.stdout').write_bytes(q.stdout);(output/'COPY_LAUNCH.stderr').write_bytes(q.stderr)
result=dict(status='CURRENT_NATIVE_COPY_IDENTITY_AND_OS_PROCESS_CREATION_PASS',actual_source=meta['actual_source'],optimization=a.opt,one_line_complete_source_inverse=True,kernel_bytes_equal_original_parent=True,kernel_sha256=H(binary.read_bytes()),kernel_mode=oct(binary.stat().st_mode),source_parent_mode=oct(parent.stat().st_mode),process_created=True,EOF_exit_code=q.returncode,EOF_role='Expected launch-only observation; not a successful physical model calculation',model_periods_executed=0,whole_SWAP_energy_qualified=False)
(output/'COPY_SMOKE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
