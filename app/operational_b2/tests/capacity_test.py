"""Actual full1035-day native Darcy-capacity read-only/OFF gate (<60s).

Only BoundTop and its observer are built O0/O2; the other 215 original objects
remain immutable O2. Scientific native outputs go to a new unregistered root.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from capacity_patch import generate


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("build", type=Path)
    p.add_argument("--baseline", type=Path, required=True)
    p.add_argument("--evidence", type=Path, required=True)
    p.add_argument("--case", type=Path, action="append", required=True)
    a = p.parse_args()
    assert not a.evidence.exists(), "Never overwrite unique scientific native evidence"
    a.evidence.mkdir(parents=True)
    a.build.mkdir(parents=True, exist_ok=True)
    baseline = json.loads((a.baseline / "BUILD_OPERATIONAL.json").read_text())
    original = a.baseline / "gnu"
    compiler = baseline["compiler"]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1")
    env["PATH"] = str(Path(compiler).parent) + os.pathsep + env["PATH"]
    receipt = {"scope": "ACTUAL_NATIVE_CAPACITY_OBSERVER_AND_ORIGINAL_OFF_NOT_B2_FIELD_GATE",
               "compiler_sha256": sha(Path(compiler)), "baseline_executable_sha256": baseline["executable_sha256"],
               "runner_sha256": sha(Path(__file__)), "commands": [], "runs": [], "status": "RUNNING"}
    def save():
        (a.evidence / "CAPACITY_TEST.json").write_text(json.dumps(receipt, indent=2))
    def run(cmd, cwd):
        receipt["commands"].append(cmd)
        save()
        cp = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, timeout=120)
        if cp.returncode not in (0, 100):
            receipt.update(status="FAILED", stderr=cp.stderr.decode(errors="replace"), exit_code=cp.returncode)
            save()
            raise RuntimeError(receipt["stderr"])
        return cp
    objects = None
    for cmd in reversed(baseline["commands"]):
        if cmd[-1].endswith(".exe") and "-o" in cmd:
            objects = cmd[1:cmd.index("-o")]
            break
    assert objects is not None and len(objects) == 216
    receipt["native_object_sha256"] = {Path(f).name: sha(Path(f)) for f in objects}
    try:
        for variant in ("O0", "O2"):
            build = a.build / variant
            build.mkdir(exist_ok=True)
            receipt["patch"] = generate(original / "source/boundtop.f90", build / "boundtop.f90")
            observer = Path(__file__).with_name("capacity_observer.f90")
            shutil.copyfile(observer, build / observer.name)
            for name in ("boundtop", "capacity_observer"):
                run([compiler, "-" + variant, "-ffree-line-length-none", "-fcheck=all", "-I", str(build),
                     "-I", str(original), "-J", str(build), "-c", str(build / (name + ".f90")),
                     "-o", str(build / (name + ".o"))], build)
            linked = [str(build / "boundtop.o") if Path(f).name == "boundtop.o" else f for f in objects]
            linked.append(str(build / "capacity_observer.o"))
            rsp = build / "objects.rsp"
            rsp.write_text("\n".join('"' + Path(f).as_posix() + '"' for f in linked))
            exe = build / "swap_capacity.exe"
            run([compiler, "@" + str(rsp), "-Wl,--wrap=__mod_top_MOD_boundtop", "-o", str(exe)], build)
            for reference in a.case:
                case = a.evidence / (variant + "-" + reference.name)
                case.mkdir()
                manifest = json.loads((reference / "input_manifest.json").read_text())
                for name, digest in manifest["input_sha256"].items():
                    assert sha(reference / name) == digest, name
                    shutil.copyfile(reference / name, case / name)
                started = time.perf_counter()
                cp = run([str(exe)], case)
                elapsed = time.perf_counter() - started
                (case / "stdout.txt").write_bytes(cp.stdout)
                (case / "stderr.txt").write_bytes(cp.stderr)
                actual = (case / "result_output.csv").read_bytes()
                expected = (reference / "result_output.csv").read_bytes()
                physical = lambda b: b"\n".join(s for s in b.splitlines() if not s.startswith(b"* Generated at:"))
                assert physical(actual) == physical(expected), "Actual original 1035-day physical CSV changed"
                assert all(sha(case / n) == h for n, h in manifest["input_sha256"].items())
                receipt["runs"].append({"variant": variant, "case": str(reference), "seconds": elapsed,
                    "executable_sha256": sha(exe), "full1035_physical_csv_exact": True,
                    "input_hashes_unchanged": True, "observer": (case / "capacity_observer.txt").read_text().strip(),
                    "output_sha256": sha(case / "result_output.csv")})
                save()
        receipt["status"] = "PASS"
    except Exception as exc:
        receipt.update(status="FAILED", error=repr(exc))
        raise
    finally:
        save()
    print(json.dumps({k: receipt[k] for k in ("scope", "status", "runs")}, indent=2))


if __name__ == "__main__":
    main()
