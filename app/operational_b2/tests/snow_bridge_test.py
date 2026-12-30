"""Small actual native snow/PW31 adapter gate, no full column solve (<20s).

Original 216 O2 objects are reused read-only. Only the new bridge and driver
are compiled at each selected optimization; this is not an all-source O0 test.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--native", type=Path, required=True)
    p.add_argument("--phase", type=Path, required=True)
    a = p.parse_args()
    root = a.out.resolve()
    root.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parent
    native = a.native.resolve()
    phase = a.phase.resolve()
    compiler = Path(r"C:\msys64\ucrt64\bin\gfortran.exe")
    env = dict(os.environ, OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    env["PATH"] = str(compiler.parent) + os.pathsep + env["PATH"]
    files = [source / "snow_bridge_driver.f90", source.parent / "mod_operational_b2_snow.f90"]
    for f in files:
        shutil.copyfile(f, root / f.name)
    # Actual legacy objects, including the actual MOD_snow globals. Exclude
    # only the original main program; no copied native globals or test mocks.
    objects = sorted(f for f in native.glob("*.o") if f.name.lower() != "swap_main.o")
    assert len(objects) == 215, len(objects)
    objects += [phase / (name + ".o") for name in (
        "mod_phase_energy13", "mod_pure_water_phase31", "mod_b2_surface_phase_pool")]
    for f in objects:
        assert f.is_file(), f
    (root / "objects.rsp").write_text("\n".join('"' + f.as_posix() + '"' for f in objects))
    receipt = {"scope": "MASS_ONLY_ADAPTER_NOT_FULL_COLUMN_OR_FIELD_QUALIFICATION",
               "runner_sha256": sha(Path(__file__)),
               "native_build_manifest_sha256": sha(native.parent / "BUILD_OPERATIONAL.json"),
               "phase_build_manifest_sha256": sha(phase / "BUILD_VEGETATION.json"),
               "compiler_sha256": sha(compiler), "source_sha256": {f.name: sha(f) for f in files},
               "linked_objects_sha256": {str(f): sha(f) for f in objects}, "runs": []}
    def checked(command):
        cp = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
        if cp.returncode:
            receipt["build_error"] = {"command": command, "exit_code": cp.returncode,
                                      "stdout": cp.stdout, "stderr": cp.stderr}
            (root / "SNOW_BRIDGE_TEST.json").write_text(json.dumps(receipt, indent=2))
            print(cp.stderr)
            raise SystemExit(cp.returncode)
    for variant in ("O0", "O2"):
        started = time.perf_counter()
        commands = []
        for f in reversed(files):
            cmd = [str(compiler), "-" + variant, "-ffree-line-length-none", "-fcheck=all",
                   "-I" + str(native), "-I" + str(phase), "-I" + str(root), "-J" + str(root),
                   "-c", str(root / f.name), "-o", str(root / (f.stem + ".o"))]
            commands.append(cmd)
            checked(cmd)
        exe = root / ("snow_bridge_" + variant + ".exe")
        cmd = [str(compiler), str(root / "snow_bridge_driver.o"),
               str(root / "mod_operational_b2_snow.o"), "@objects.rsp", "-o", str(exe)]
        commands.append(cmd)
        checked(cmd)
        built = time.perf_counter()
        cp = subprocess.run([str(exe)], cwd=root, env=env, capture_output=True, text=True, timeout=20)
        item = {"variant": variant, "commands": commands, "build_seconds": built - started,
                "native_seconds": time.perf_counter() - built, "exit_code": cp.returncode,
                "stdout": cp.stdout, "stderr": cp.stderr, "executable_sha256": sha(exe)}
        receipt["runs"].append(item)
        (root / "SNOW_BRIDGE_TEST.json").write_text(json.dumps(receipt, indent=2))
        print(json.dumps({k: item[k] for k in ("variant", "build_seconds", "native_seconds", "exit_code", "stdout", "stderr")}))
        if cp.returncode:
            raise SystemExit(cp.returncode)


if __name__ == "__main__":
    main()
