"""One isolated, source-pinned transfer candidate; no live main-file reads.

Recompile ALL frozen source postimages in original order/flags. Exactly two
postimages change: the Git-pinned transfer generator output and a mode string.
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
    p.add_argument("--base", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--base-ref", required=True)
    p.add_argument("--generator-ref", required=True)
    p.add_argument("--kind", choices=["transfer", "dry-graph"], default="transfer")
    a = p.parse_args()
    repo = Path(__file__).resolve().parents[2]
    base, out = a.base.resolve(), a.output.resolve()
    old = json.loads((base / "BUILD_OPERATIONAL.json").read_text())
    old_scv = json.loads((base / "COMPILED_SOURCE_VERIFICATION.json").read_text())
    assert old["status"] == "BUILT" and old_scv["status"] == "PASS"
    assert old_scv.get("source_ref", old_scv.get("candidate_generator_ref", old_scv.get("transfer_generator_ref"))) == a.base_ref
    assert sha(Path(old["executable"])) == old["executable_sha256"]
    assert sha(Path(old["compiler"])) == old["compiler_sha256"]
    assert out.is_dir() and not (out / "gnu").exists(), "Allocate a NEW owned build root"
    for name, digest in old["compiled_source_sha256"].items():
        assert sha(base / "gnu/source" / name) == digest, name
    shutil.copytree(base / "gnu/source", out / "gnu/source")
    shutil.copytree(base / "ttutil/TTUTIL", out / "ttutil/TTUTIL")
    frozen = out / "operational_sources"
    frozen.mkdir()
    def blob(ref, name):
        return subprocess.check_output(["git", "show", ref + ":" + name], cwd=repo)
    generator_name = "app/operational_b2/" + ("transfer_root_continuation_patch.py" if a.kind == "transfer" else "dry_graph_material_patch.py")
    generator = frozen / Path(generator_name).name
    generator.write_bytes(blob(a.generator_ref, generator_name))
    source_name = "src/process/mod_b2_atmospheric_transfer.f90"
    native = blob(a.generator_ref, source_name) if a.kind == "transfer" else b""
    transfer = out / "gnu/source/mod_b2_atmospheric_transfer.f90"
    if a.kind == "transfer":
        transfer.write_bytes(native)
    namespace = {"__file__": str(generator)}
    exec(compile(generator.read_text(), str(generator), "exec"), namespace)
    if a.kind == "transfer":
        namespace["patch_transfer"](transfer)
    else:
        namespace["patch_shared"](out / "gnu/source/mod_b2_shared_surface_energy.f90")
    mode = out / "gnu/source/native_dispatch.f90"
    text = mode.read_text()
    before = '"transfer_root_selection":"EXPERIMENTAL_IMMUTABLE_PREVIOUS_ACCEPTED_CONTINUATION"'
    after = '"transfer_root_selection":"EXPERIMENTAL_IMMUTABLE_NATIVE_SAMPLED_SEGMENT"'
    if a.kind == "dry-graph":
        before = '''  write(u,'(a)')'"water_corrector_hint":"CURRENT_INTERVAL_PRODUCED_COORDINATES",' '''.rstrip()
        after = '''  write(u,'(a)')'"dry_material_numerics":"SELECTED_GRAPH_EC0_RAW_GRADIENT_FINAL_SIGN",'
''' + before
    assert text.count(before) == 1
    mode.write_text(text.replace(before, after, 1), newline="\n")
    changed = [name for name, digest in old["compiled_source_sha256"].items()
               if sha(out / "gnu/source" / name) != digest]
    expected_owner = "mod_b2_atmospheric_transfer.f90" if a.kind == "transfer" else "mod_b2_shared_surface_energy.f90"
    assert sorted(changed) == [expected_owner, "native_dispatch.f90"]
    post = {name: sha(out / "gnu/source" / name) for name in old["compiled_source_sha256"]}
    manifest = {"schema": "OPERATIONAL_DUAL_SOURCE_TRANSFER_CANDIDATE_V1",
                "scope": "ISOLATED_CANDIDATE_NOT_POPULATION_GO", "base_ref": a.base_ref,
                "base_build_receipt_sha256": sha(base / "BUILD_OPERATIONAL.json"),
                "base_source_verification_sha256": sha(base / "COMPILED_SOURCE_VERIFICATION.json"),
                "base_compiled_source_sha256": old["compiled_source_sha256"],
                "candidate_kind": a.kind,
                "generator_ref": a.generator_ref, "generator_path": generator_name,
                "generator_sha256": sha(generator),
                "native_transfer_path": source_name if native else "BASE_COMPILED_POSTIMAGE/mod_b2_atmospheric_transfer.f90",
                "native_transfer_sha256": hashlib.sha256(native).hexdigest() if native else old["compiled_source_sha256"][transfer.name],
                "metadata_only_mode_change": {"before": before, "after": after},
                "changed_postimages": changed, "compiled_source_sha256": post,
                "recipe_sha256": sha(Path(__file__)), "compiler_sha256": old["compiler_sha256"]}
    (out / "DUAL_SOURCE_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    def relocate(value):
        return value.replace(str(base), str(out)).replace(base.as_posix(), out.as_posix())
    commands = [[relocate(v) for v in cmd] for cmd in old["commands"] if "-c" in cmd]
    assert len(commands) == old["object_count"] == len(post)
    response = out / "link_objects.rsp"
    response.write_text(relocate((base / "link_objects.rsp").read_text()))
    commands.append([relocate(v) for v in old["commands"][-1]])
    env = dict(os.environ)
    env["PATH"] = str(Path(old["compiler"]).parent) + os.pathsep + env["PATH"]
    started = time.monotonic()
    receipt = dict(old, status="BUILDING", commands=commands,
                   operational_base_ref=a.base_ref, candidate_generator_ref=a.generator_ref,
                   candidate_kind=a.kind,
                   dual_source_manifest_sha256=sha(out / "DUAL_SOURCE_MANIFEST.json"),
                   compiled_source_sha256=post, script_sha256=sha(Path(__file__)))
    def save():
        (out / "BUILD_OPERATIONAL.json").write_text(json.dumps(receipt, indent=2) + "\n")
    save()
    try:
        for i, cmd in enumerate(commands):
            remaining = 360 - (time.monotonic() - started)
            if remaining <= 0:
                raise subprocess.TimeoutExpired(cmd, 360)
            with (out / "compiler.stdout.txt").open("ab") as stdout, (out / "compiler.stderr.txt").open("ab") as stderr:
                process = subprocess.Popen(cmd, cwd=out / "gnu", env=env, stdout=stdout, stderr=stderr)
                try:
                    code = process.wait(timeout=remaining)
                except subprocess.TimeoutExpired:
                    subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True)
                    process.wait()
                    raise
            if code:
                raise subprocess.CalledProcessError(code, cmd)
            receipt["completed_commands"] = i + 1
        exe = out / "gnu/swap_gnu_output_fixed_windows.exe"
        for name, digest in post.items():
            assert sha(out / "gnu/source" / name) == digest
        objects = {f.name: sha(f) for f in (out / "gnu").glob("*.o")}
        assert len(objects) == old["object_count"]
        receipt.update(status="BUILT", executable=str(exe), executable_sha256=sha(exe),
                       seconds=time.monotonic() - started, object_sha256=objects,
                       link_response_sha256=sha(response))
        save()
        scv = {"status": "PASS", "scope": "EXPLICIT_DUAL_SOURCE_NO_LIVE_MAIN_FILES",
               "operational_base_ref": a.base_ref, "candidate_generator_ref": a.generator_ref,
               "candidate_kind": a.kind,
               "compiled_source_count": len(post), "object_count": len(objects),
               "dual_source_manifest_sha256": sha(out / "DUAL_SOURCE_MANIFEST.json"),
               "executable_sha256": sha(exe)}
        (out / "COMPILED_SOURCE_VERIFICATION.json").write_text(json.dumps(scv, indent=2) + "\n")
    except Exception as e:
        receipt.update(status="COMPILER_HOST_CENSORED" if isinstance(e, subprocess.TimeoutExpired) else "FAILED",
                       error=repr(e), seconds=time.monotonic() - started)
        save()
        raise


if __name__ == "__main__":
    main()
