"""Compile actual common memo binding and every modern dependent module."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
import transfer_geometry_memo_patch as memo
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--common',type=Path,required=True)
    a=ap.parse_args();root=a.output.resolve()
    if not root.is_dir():raise ValueError('Allocate own output first')
    env=os.environ.copy();env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
    receipt={'scope':'COMMON_BINDING_COMPILE_ONLY_NOT_FIELD_GO'}
    # Compile the actual common owner/binding and all its modern dependencies.
    # Original-kernel modules are read-only inputs; no original object is linked.
    d = root / "common-compile-O0"
    src = d / "source"
    src.mkdir(parents=True, exist_ok=True)
    for path in (a.common / "gnu" / "source").iterdir():
        if path.is_file():shutil.copyfile(path,src/path.name)
    for folder in ["b2_sources", "operational_sources"]:
        for path in (a.common / folder).glob("*.f90"):
            shutil.copyfile(path, src / path.name)
    for pattern in ["*.mod","*.smod"]:
        for path in (a.common / "gnu").glob(pattern):
            shutil.copyfile(path, d / path.name)
    memo.patch_transfer(src / "mod_b2_atmospheric_transfer.f90")
    memo.patch_shared(src / "mod_b2_shared_surface_energy.f90")
    memo.patch_boundary(src / "mod_operational_b2_boundary.f90")
    common_build = json.loads((a.common / "BUILD_OPERATIONAL.json").read_text())
    compiled = []
    after_transfer=False
    for original_command in common_build["commands"]:
        if "-c" not in original_command:
            continue
        source = Path(original_command[original_command.index("-c") + 1])
        if source.name=='mod_b2_atmospheric_transfer.f90':after_transfer=True
        if not after_transfer or not (src / source.name).is_file():
            continue
        command = list(original_command)
        command[command.index("-c") + 1] = str(src / source.name)
        command[command.index("-o") + 1] = str(d / (source.stem + ".o"))
        command[command.index("-J") + 1] = str(d)
        command = ["-O0" if x == "-O2" else x for x in command]
        command = [str(d) if x == str(a.common / "gnu") else x for x in command]
        r = subprocess.run(command, cwd=d, capture_output=True, timeout=180, env=env)
        (d / (source.name + ".stderr")).write_bytes(r.stderr)
        r.check_returncode()
        compiled.append({"file": source.name, "sha256": sha(src / source.name), "command": command})
    assert any(p["file"] == "mod_operational_b2_boundary.f90" for p in compiled)
    receipt["actual_common_binding_compile"] = compiled
    receipt['status']='PASS'
    receipt['generator_sha256']=sha(Path(memo.__file__))
    receipt['recipe_sha256']=sha(Path(__file__))
    (root/'COMMON_COMPILE.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'status':'PASS','receipt':str(root/'COMMON_COMPILE.json')}))
if __name__=='__main__':main()
