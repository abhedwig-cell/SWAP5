"""Native constructor/full transfer-word proof. No chronological field run."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

import transfer_geometry_memo_patch as memo
import transfer_root_continuation_patch as segment


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--common", type=Path, required=True)
    ap.add_argument("--donor", type=Path, required=True)
    a = ap.parse_args()
    app = Path(__file__).resolve().parent
    repo = app.parents[1]
    root = a.output.resolve()
    if not root.is_dir():
        raise ValueError("Allocate owned output first")
    inputs = [Path(__file__), app / "transfer_geometry_memo_patch.py", app / "transfer_root_continuation_patch.py", app / "transfer_root_continuation_driver.f90"]
    initial_inputs = {p.name: sha(p) for p in inputs}
    recipes = root / "recipe"
    recipes.mkdir(exist_ok=True)
    for path in inputs:
        shutil.copyfile(path, recipes / path.name)
    compiler = Path("C:/msys64/ucrt64/bin/gfortran.exe")
    env = os.environ.copy()
    env["PATH"] = str(compiler.parent) + os.pathsep + env["PATH"]
    original = root / "segment.f90"
    original.write_bytes((repo / "src/process/mod_b2_atmospheric_transfer.f90").read_bytes())
    segment.patch_transfer(original)
    patched = root / "memo.f90"
    patched.write_bytes(original.read_bytes())
    memo.patch_transfer(patched)
    driver = (app / "transfer_root_continuation_driver.f90").read_text()
    reference = root / "reference_driver.f90"
    reference.write_text(driver)
    driver = driver.replace(" type(b2_transfer_geometry_t)::g\n", " type(b2_transfer_geometry_t)::g\n type(b2_transfer_geometry_memo_t)::workspace\n")
    driver = driver.replace("call prepare_b2_transfer_geometry(p,g,status)", "call checked(p,g,status)")
    driver = driver.replace("contains\n", """contains
 subroutine checked(p,g,status)
  type(b2_transfer_parameters_t),intent(in)::p
  type(b2_transfer_geometry_t),intent(out)::g
  integer,intent(out)::status
  type(b2_transfer_geometry_t)::direct,again
  type(b2_transfer_geometry_memo_t)::copy
  integer::s,h0,m0,h1,m1
  call prepare_b2_transfer_geometry(p,direct,s)
  call prepare_b2_transfer_geometry_memo(p,workspace,g,status)
  if(s/=status)error stop 101
  if(status/=0)return
  if(.not.same_b2_transfer_geometry_words(direct,g))error stop 102
  call observe_b2_transfer_geometry_memo(workspace,h0,m0)
  copy=workspace
  call prepare_b2_transfer_geometry_memo(p,copy,again,s)
  call observe_b2_transfer_geometry_memo(copy,h1,m1)
  if(s/=0.or.h1/=h0+1.or.m1/=m0)error stop 103
  if(.not.same_b2_transfer_geometry_words(direct,again))error stop 104
 end subroutine
""")
    candidate = root / "candidate_driver.f90"
    candidate.write_text(driver)
    fields = ["height_m", "reference_height_m", "source_height_m", "wind_m_s", "lai", "stem_area_index", "leaf_width_m", "leaf_drag", "beta_neutral_max", "ground_z0m_m", "ground_z0h_m", "blh_m", "ground_air_layer_reference_m", "beta_lower", "beta_upper", "stability_root_anchor_inv_m"]
    keytest = """program keys
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_atmospheric_transfer
 implicit none
 type(b2_transfer_parameters_t)::p,q
 type(b2_transfer_geometry_memo_t)::m
 type(b2_transfer_geometry_t)::g,d
 integer::s,h,n,old
 p%height_m=10;p%lai=2;p%source_height_m=7;p%reference_height_m=32
 p%wind_m_s=2;p%blh_m=200;p%leaf_width_m=.05d0;p%ground_air_layer_reference_m=.25d0
 call prepare_b2_transfer_geometry_memo(p,m,g,s)
 if(s/=0)error stop 201
"""
    for field in fields:
        keytest += f" q=p;q%{field}=nearest(p%{field},1d0)\n call check(q)\n"
    for field in ["canopy_active", "bonan_ground_and_beta", "stability_root_continuation"]:
        keytest += f" q=p;q%{field}=.not.p%{field}\n call check(q)\n"
    keytest += """ call prepare_b2_transfer_geometry_memo(p,m,g,s,paired_quadrature=.false.)
 call observe_b2_transfer_geometry_memo(m,h,n);old=n
 call prepare_b2_transfer_geometry_memo(p,m,g,s,paired_quadrature=.true.)
 call observe_b2_transfer_geometry_memo(m,h,n)
 if(n/=old+1.or.s/=0)error stop 202
 q=p;q%wind_m_s=ieee_value(0d0,ieee_quiet_nan)
 call prepare_b2_transfer_geometry_memo(q,m,g,s)
 if(s==0)error stop 203
 call prepare_b2_transfer_geometry_memo(q,m,g,s)
 if(s==0)error stop 204
 print *, 'PASS all complete constructor keys and failure non-caching'
contains
 subroutine check(q)
  type(b2_transfer_parameters_t),intent(in)::q
  integer::before,hh,nn,ss
  call prepare_b2_transfer_geometry_memo(p,m,g,ss)
  call observe_b2_transfer_geometry_memo(m,hh,before)
  call prepare_b2_transfer_geometry_memo(q,m,g,ss)
  call observe_b2_transfer_geometry_memo(m,hh,nn)
  if(nn/=before+1)error stop 205
  call prepare_b2_transfer_geometry(q,d,s)
  if(s/=ss)error stop 206
  if(s==0)then
   if(.not.same_b2_transfer_geometry_words(d,g))error stop 207
  endif
 end subroutine
end program
"""
    (root / "keys.f90").write_text(keytest)
    receipt = {"scope": "COMPONENT_NOT_FIELD_GO", "source_sha256": sha(original), "postimage_sha256": sha(patched), "compiler_sha256": sha(compiler), "variants": {}}
    for opt in ["O0", "O2"]:
        d = root / opt
        d.mkdir(exist_ok=True)
        outputs = {}
        for label, src, call in [("reference", original, reference), ("memo", patched, candidate), ("keys", patched, root / "keys.f90")]:
            exe = d / (label + ".exe")
            command = [str(compiler), "-" + opt, "-fcheck=all", "-ffree-line-length-none", str(src), str(call), "-o", str(exe)]
            r = subprocess.run(command, cwd=d, capture_output=True, timeout=60, env=env)
            (d / (label + "-compile.stderr")).write_bytes(r.stderr)
            r.check_returncode()
            r = subprocess.run([str(exe)], cwd=d, capture_output=True, timeout=60, env=env)
            (d / (label + ".stdout")).write_bytes(r.stdout)
            (d / (label + ".stderr")).write_bytes(r.stderr)
            r.check_returncode()
            outputs[label] = sha(d / (label + ".stdout"))
        assert outputs["reference"] == outputs["memo"]
        receipt["variants"][opt] = {"status": "PASS", "full_transfer_output_word_exact": True, "stdout_sha256": outputs}
    # Validate all three frozen-copy anchors against the ACTUAL common source.
    for name, folder, patcher in [("mod_b2_shared_surface_energy.f90", "b2_sources", memo.patch_shared), ("mod_operational_b2_boundary.f90", "operational_sources", memo.patch_boundary)]:
        path = root / name
        path.write_bytes((a.common / folder / name).read_bytes())
        patcher(path)
        receipt[name] = sha(path)
    # Full coupled component: rebuild EVERY request/result-dependent source.
    donor_receipt = json.loads((a.donor / "receipt.json").read_text())
    receipt["coupled"] = {}
    for opt in ["O0", "O2"]:
        outputs = {}
        for enabled in [False, True]:
            name = "memo" if enabled else "reference"
            d = root / ("coupled-" + opt + "-" + name)
            d.mkdir(exist_ok=True)
            src = d / "source"
            shutil.copytree(a.donor / "source", src, dirs_exist_ok=True)
            transfer = src / "mod_b2_atmospheric_transfer.f90"
            segment.patch_transfer(transfer)
            shared = src / "mod_b2_shared_surface_energy.f90"
            driver_path = src / "ground_one_newton_driver.f90"
            ds = driver_path.read_text()
            ds = ds.replace(" call trial_operational_ground_one_newton(", " r%prepare_transfer_geometry=.true.\n call trial_operational_ground_one_newton(")
            if enabled:
                memo.patch_transfer(transfer)
                memo.patch_shared(shared)
                ds = ds.replace(" use mod_b2_shared_surface_energy\n", " use mod_b2_shared_surface_energy\n use mod_b2_atmospheric_transfer,only:b2_transfer_geometry_memo_t,observe_b2_transfer_geometry_memo\n", 1)
                ds = ds.replace(" type(b2_surface_request_t)::r\n", " type(b2_surface_request_t)::r\n type(b2_transfer_geometry_memo_t),target::workspace\n integer::memo_hits,memo_misses\n")
                ds = ds.replace(" r%prepare_transfer_geometry=.true.\n", " r%prepare_transfer_geometry=.true.\n r%operational_geometry_memo=>workspace\n")
                ds = ds.replace(" close(91)", " call observe_b2_transfer_geometry_memo(workspace,memo_hits,memo_misses)\n print *, 'GEOMETRY_MEMO',memo_hits,memo_misses\n if(memo_hits<1.or.memo_misses<1)error stop 'geometry memo unexercised'\n close(91)", 1)
            driver_path.write_text(ds)
            command = [x.replace(str(a.donor), str(d)) for x in donor_receipt["command"]]
            command = ["-" + opt if x in ("-O0", "-O2") else x for x in command]
            r = subprocess.run(command, cwd=d, capture_output=True, timeout=240, env=env)
            (d / "compile.stderr").write_bytes(r.stderr)
            r.check_returncode()
            r = subprocess.run([str(d / "ground.exe")], cwd=d, capture_output=True, timeout=60, env=env)
            (d / "stdout.txt").write_bytes(r.stdout)
            (d / "stderr.txt").write_bytes(r.stderr)
            r.check_returncode()
            outputs[name] = {"physical_sha256": sha(d / "physical.dat"), "source_sha256": {p.name: sha(p) for p in src.glob("*.f90")}, "memo_counts": [line.strip() for line in r.stdout.decode().splitlines() if "GEOMETRY_MEMO" in line]}
        assert outputs["reference"]["physical_sha256"] == outputs["memo"]["physical_sha256"]
        receipt["coupled"][opt] = outputs
    receipt["status"] = "PASS"
    receipt["inputs"] = {p.name: sha(p) for p in inputs}
    assert receipt["inputs"] == initial_inputs, "Do not edit proof source during a run"
    (root / "RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "receipt": str(root / "RECEIPT.json")}))


if __name__ == "__main__":
    main()
