"""Compile local canopy/ground owners against actual retained shared objects.

No soil-water or heat-profile solver is invoked by this driver. This is a
component contract, not qualification of the patched operational root callback.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--phase", type=Path, required=True)
    p.add_argument("--callback", action="store_true")
    p.add_argument("--optimization", choices=("O0", "O2"), default="O2")
    a = p.parse_args()
    source = Path(__file__).resolve().parents[1]
    repo = source.parents[1]
    root = a.out.resolve()
    root.mkdir(exist_ok=True, parents=True)
    phase = a.phase.resolve()
    files = [source / "mod_operational_b2_canopy_closure.f90", source / "mod_operational_b2_ground_closure.f90",
             source / "tests/ground_closure_driver.f90"]
    receipt_name = "GROUND_CLOSURE_TEST.json"
    if a.callback:
        files.insert(1, source / "mod_operational_b2_ground_callback.f90")
        files[-1] = source / "tests/ground_callback_driver.f90"
        receipt_name = "GROUND_CALLBACK_TEST.json"
    providers = {}
    for f in (repo / "src").rglob("*.f90"):
        for module in re.findall(r"^\s*module\s+(?!procedure\b)(\w+)", f.read_text(errors="replace"), re.I | re.M):
            providers[module.lower()] = f
    selected = {}
    pending = []
    for f in files:
        pending.extend(re.findall(r"^\s*use\s+(\w+)", f.read_text(), re.I | re.M))
        shutil.copyfile(f, root / f.name)
    while pending:
        name = pending.pop().lower()
        if name in selected or name not in providers:
            continue
        f = providers[name]
        selected[name] = f
        pending.extend(re.findall(r"^\s*use\s+(\w+)", f.read_text(errors="replace"), re.I | re.M))
    objects = sorted({phase / (f.stem + ".o") for f in selected.values()})
    for f in objects:
        assert f.is_file(), f
    compiler = Path(r"C:\msys64\ucrt64\bin\gfortran.exe")
    env = dict(os.environ, OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    env["PATH"] = str(compiler.parent) + os.pathsep + env["PATH"]
    receipt = {"scope": "LOCAL_SURFACE_COMPONENT_NOT_FULL_NATIVE_COLUMN", "optimization": a.optimization, "compiler_sha256": sha(compiler),
               "runner_sha256": sha(Path(__file__)), "source_sha256": {f.name: sha(f) for f in files},
               "linked_objects_sha256": {str(f): sha(f) for f in objects}, "commands": []}
    (root / "objects.rsp").write_text("\n".join('"' + f.as_posix() + '"' for f in objects))
    started = time.perf_counter()
    for f in files:
        cmd = [str(compiler), "-" + a.optimization, "-ffree-line-length-none", "-fcheck=all", "-I" + str(phase),
               "-I" + str(root), "-J" + str(root), "-c", str(root / f.name), "-o", str(root / (f.stem + ".o"))]
        receipt["commands"].append(cmd)
        cp = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True)
        if cp.returncode:
            receipt["compile_error"] = cp.stderr
            (root / receipt_name).write_text(json.dumps(receipt, indent=2))
            print(cp.stderr)
            raise SystemExit(cp.returncode)
    exe = root / "ground_closure.exe"
    cmd = [str(compiler)] + [str(root / (f.stem + ".o")) for f in files] + ["@objects.rsp", "-o", str(exe)]
    receipt["commands"].append(cmd)
    cp = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True)
    if cp.returncode:
        receipt["link_error"] = cp.stderr
        (root / receipt_name).write_text(json.dumps(receipt, indent=2))
        print(cp.stderr)
        raise SystemExit(cp.returncode)
    built = time.perf_counter()
    cp = subprocess.run([str(exe)], cwd=root, env=env, capture_output=True, text=True, timeout=60)
    receipt.update(build_seconds=built-started, native_seconds=time.perf_counter()-built,
                   exit_code=cp.returncode, stdout=cp.stdout, stderr=cp.stderr, executable_sha256=sha(exe))
    (root / receipt_name).write_text(json.dumps(receipt, indent=2))
    print(json.dumps({k: receipt[k] for k in ("build_seconds", "native_seconds", "exit_code", "stdout", "stderr")}))
    raise SystemExit(cp.returncode)


if __name__ == "__main__":
    main()
