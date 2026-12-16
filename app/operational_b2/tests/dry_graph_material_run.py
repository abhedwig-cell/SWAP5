"""Actual wet-material regression and unchanged context-free Shared reference."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--build", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    app = Path(__file__).resolve().parents[1]
    repo = app.parents[1]
    b, out = a.build.resolve(), a.out.resolve()
    assert out.is_dir()
    spec = importlib.util.spec_from_file_location("packing", app / "dry_graph_material_patch.py")
    patch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(patch)
    source = b / "gnu/source"
    owners = {}
    for path in source.iterdir():
        for name in re.findall(r"^\s*module\s+(\w+)", path.read_text(errors="replace"), re.M | re.I):
            owners[name.lower()] = path
    ordered, seen = [], set()
    def visit(name):
        if name in seen or name in ("iso_fortran_env", "ieee_arithmetic", "iso_c_binding"):
            return
        seen.add(name)
        path = owners[name]
        for dep in re.findall(r"^\s*use(?:\s*,[^:\n]+::)?\s*(\w+)", path.read_text(), re.M | re.I):
            visit(dep.lower())
        if path not in ordered:
            ordered.append(path)
    visit("mod_operational_b2_wet_callback")
    visit("mod_b2_saturation_vapor")
    compiler = Path("C:/msys64/ucrt64/bin/gfortran.exe")
    env = dict(os.environ)
    env["PATH"] = str(compiler.parent) + os.pathsep + env["PATH"]
    receipt = {"scope": "ACTUAL_NATIVE_WET_O0_O2_AND_SHARED_DEFAULT_OWNER_PARITY",
               "compiler_sha256": sha(compiler), "source_sha256": {x.name: sha(x) for x in ordered},
               "generator_sha256": sha(app / "dry_graph_material_patch.py"),
               "driver_sha256": sha(app / "tests/dry_graph_material_driver.f90"), "variants": {}}
    def run(cmd, cwd, name, timeout=120):
        result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, timeout=timeout)
        (cwd / (name + ".stdout")).write_bytes(result.stdout)
        (cwd / (name + ".stderr")).write_bytes(result.stderr)
        result.check_returncode()
        return result.stdout
    original = out / "shared_original.f90"
    modified = out / "shared_packed.f90"
    original.write_bytes((source / "mod_b2_shared_surface_energy.f90").read_bytes())
    modified.write_bytes(original.read_bytes())
    patch.patch_shared(modified)
    assert modified.read_text().count("ec0*r%seconds,can%dry_condensation_mm") == 2
    objects = [s for s in (b / "link_objects.rsp").read_text().splitlines()
               if not s.endswith('/swap_main.o"') and not s.endswith('/mod_b2_shared_surface_energy.o"')]
    assert len(objects) == 268
    for opt in ["O0", "O2"]:
        d = out / opt
        d.mkdir(exist_ok=True)
        phase = d / "native_phase"
        phase.mkdir(exist_ok=True)
        phase_objects = []
        for path in ordered:
            obj = phase / (path.stem + ".o")
            cmd = [str(compiler), "-" + opt, "-fcheck=all", "-ffree-line-length-none", "-J", str(phase),
                   "-I", str(phase), "-c", str(path), "-o", str(obj)]
            run(cmd, phase, path.stem)
            phase_objects.append(str(obj))
        driver = app / "tests/dry_graph_material_driver.f90"
        run([str(compiler), "-" + opt, "-fcheck=all", "-ffree-line-length-none", "-I", str(phase),
             str(driver), *phase_objects, "-o", str(phase / "regression.exe")], phase, "link")
        payload = run([str(phase / "regression.exe")], phase, "native", 30)
        assert b"PASS exact actual graph packing repaired" in payload
        defaults = []
        # Only the changed Shared owner differs; its other dependencies are the
        # SAME frozen O2 image in both variants. Native wet owners above are all
        # genuinely rebuilt at each opt, not claimed inherited O0 qualification.
        for label, src in [("original", original), ("packed", modified)]:
            v = d / label
            v.mkdir(exist_ok=True)
            flags = ["-" + opt, "-fcheck=all", "-ffree-line-length-none", "-J", str(v), "-I", str(v), "-I", str(b / "gnu")]
            run([str(compiler), *flags, "-c", str(src), "-o", str(v / "shared.o")], v, "shared_compile")
            run([str(compiler), *flags, "-c", str(repo / "tests/b2-native/surface_driver.f90"), "-o", str(v / "driver.o")], v, "driver_compile")
            response = v / "objects.rsp"
            response.write_text('\n'.join(objects + ['"' + (v / "shared.o").as_posix() + '"', '"' + (v / "driver.o").as_posix() + '"']) + '\n')
            run([str(compiler), "@" + str(response), "-o", str(v / "reference.exe")], v, "default_link")
            defaults.append(run([str(v / "reference.exe")], v, "default", 30))
        assert defaults[0] == defaults[1]
        receipt["variants"][opt] = {"status": "PASS", "native_phase_source_count": len(ordered),
                                   "native_stdout_sha256": hashlib.sha256(payload).hexdigest(),
                                   "default_shared_stdout_exact": True,
                                   "default_shared_stdout_sha256": hashlib.sha256(defaults[0]).hexdigest(),
                                   "expected_internal_allocation_zero_signs_only": ["dry_condensation_mm", "dew_mm"]}
    receipt.update(status="PASS", patched_shared_sha256=sha(modified))
    (out / "RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "receipt": str(out / "RECEIPT.json")}))


if __name__ == "__main__":
    main()
