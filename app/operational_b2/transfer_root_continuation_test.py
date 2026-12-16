"""Focused actual public transfer tuple, original-off parity and branch controls.

Output is a caller-allocated reproducible resource; no model chronology runs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

import transfer_root_continuation_patch as patch


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--source", type=Path, required=True)
    a.add_argument("--output", type=Path, required=True)
    a.add_argument("--compiler", type=Path, default=Path("C:/msys64/ucrt64/bin/gfortran.exe"))
    a = a.parse_args()
    root = a.output.resolve()
    if not root.is_dir():
        raise ValueError("Allocate owned output before this test")
    app = Path(__file__).resolve().parent
    original = root / "original.f90"
    original.write_bytes(a.source.read_bytes())
    modified = root / "patched.f90"
    modified.write_bytes(a.source.read_bytes())
    patch.patch_transfer(modified)
    driver = (app / "transfer_root_continuation_driver.f90").read_text()
    (root / "driver.f90").write_text(driver)
    start = driver.index(" ! All THREE")
    end = driver.index("contains\n", start)
    (root / "baseline_driver.f90").write_text(driver[:start] + "contains\n" + driver[end + len("contains\n"):])
    env = os.environ.copy()
    env["PATH"] = str(a.compiler.parent) + os.pathsep + env["PATH"]
    receipt = {"scope": "ACTUAL_TRANSFER_COMPONENT_NOT_FIELD_GO", "source": str(a.source),
               "source_sha256": sha(original), "postimage_sha256": sha(modified),
               "compiler_sha256": sha(a.compiler), "inputs": {}, "variants": {}}
    for file in [Path(__file__), app / "transfer_root_continuation_patch.py", app / "transfer_root_continuation_driver.f90"]:
        receipt["inputs"][file.name] = sha(file)
    for opt in ["O0", "O2"]:
        d = root / opt
        d.mkdir(exist_ok=True)
        rows = []
        for name, source, caller in [("original", original, root / "baseline_driver.f90"),
                                     ("patched", modified, root / "driver.f90")]:
            exe = d / (name + ".exe")
            cmd = [str(a.compiler), "-" + opt, "-fcheck=all", "-ffree-line-length-none", str(source), str(caller), "-o", str(exe)]
            r = subprocess.run(cmd, cwd=d, capture_output=True, timeout=60, env=env)
            (d / (name + "-compile.stderr")).write_bytes(r.stderr)
            r.check_returncode()
            r = subprocess.run([str(exe), "disabled"], cwd=d, capture_output=True, timeout=30, env=env)
            (d / (name + "-disabled.stdout")).write_bytes(r.stdout)
            (d / (name + "-disabled.stderr")).write_bytes(r.stderr)
            r.check_returncode()
            rows.append({"command": cmd, "exe_sha256": sha(exe)})
        assert (d / "original-disabled.stdout").read_bytes() == (d / "patched-disabled.stdout").read_bytes()
        r = subprocess.run([str(d / "patched.exe")], cwd=d, capture_output=True, timeout=30, env=env)
        (d / "enabled.stdout").write_bytes(r.stdout)
        (d / "enabled.stderr").write_bytes(r.stderr)
        r.check_returncode()
        assert b"PASS actual root branches" in r.stdout
        receipt["variants"][opt] = {"status": "PASS", "disabled_full_words_exact": True,
                                    "commands": rows, "enabled_stdout_sha256": sha(d / "enabled.stdout")}
    assert (root / "O0/enabled.stdout").read_bytes() == (root / "O2/enabled.stdout").read_bytes()
    receipt["status"] = "PASS"
    (root / "RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "receipt": str(root / "RECEIPT.json")}))


if __name__ == "__main__":
    main()
