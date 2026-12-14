"""One affected Windows interval: old112 CLI, direct122, and new124 CLI.

A completed diagnostic job is a causal observation, never qualification of an
unequal original native endpoint. No equation, tolerance or input is changed.
"""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import traceback
import zipfile

from app.coupled_recovery116.host import AcceptedOrigin116
from app.joint_native122.host import JointNativeHost122
from app.soil_energy112.original_project import host, identity
from tests.nomacro_science122.native122 import prepare as retained_inputs
from tests.nomacro_science71.git_bytes import git, H
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science112.inspect import LogicalPath
from app.soil_energy08.protocol import frames

R = Path(__file__).resolve().parents[2]
PREVIOUS = "4c741c19c22811234cda458d97a55b394ae7713a"


def module_identities(pid):
    result = subprocess.run(["pwsh", "-NoProfile", "-Command",
        f"@(Get-Process -Id {int(pid)} | Select-Object -ExpandProperty Modules | Select-Object -ExpandProperty FileName) | ConvertTo-Json -Compress"],
        capture_output=True, text=True, encoding="utf-8", check=True, timeout=30)
    paths = json.loads(result.stdout)
    if isinstance(paths, str):
        paths = [paths]
    names = {"libgfortran-5.dll", "libquadmath-0.dll", "libgcc_s_seh-1.dll",
             "libwinpthread-1.dll", "ucrtbase.dll", "msvcrt.dll"}
    return [{"path": name, "bytes": Path(name).stat().st_size,
             "sha256": H(Path(name).read_bytes())}
            for name in paths if Path(name).name.lower() in names]


def main(output):
    assert os.name == "nt" and not git("status", "--porcelain")
    actor = git("rev-parse", "HEAD").decode().strip()
    selection = json.loads((R / "tests/nomacro_science124/SELECT_WINDOWS_DIAGNOSTIC124.json").read_bytes())
    if os.environ.get("GITHUB_ACTIONS") == "true":
        git("fetch", "--no-tags", "--filter=blob:none", "origin", *selection["fetch_refs"])
    assert git("show", "-s", "--format=%P", actor).decode().split() == [selection["qualified_parent"]]
    assert git("diff", "--name-only", selection["qualified_parent"], actor).decode().splitlines() == ["tests/nomacro_science124/SELECT_WINDOWS_DIAGNOSTIC124.json"]
    assert not git("diff", "--name-only", PREVIOUS, actor, "--", "app", "src", "reference", "tools/solute"), "No production change selected by this diagnostic"
    output.mkdir()
    q = dict(actual_source=actor, previous_unequal_producer=PREVIOUS,
             status="BEFORE_CAUSAL_WINDOWS_COMPARISON", host=platform.platform(),
             processor=platform.processor(), runner_image=os.environ.get("ImageVersion"),
             compiler_executions=0, physical_units_compiled=0,
             original_day1_replayed=False, original_full_period_replayed=False,
             general_scientific_qualification=False, whole_SWAP_energy_qualified=False,
             excluded_pair_actual_or_negative_model_selections=0, observations={})

    def save():
        (output / "WINDOWS_DIAGNOSTIC124.json").write_text(json.dumps(q, indent=2) + "\n")

    save()
    try:
        work = output / "work"
        work.mkdir()
        read, q["reused_original_inputs"] = retained_inputs(work, "Windows")
        save()
        cache = work / "science121-retained-energy112-cache-v1"
        kernels = work / "science122-retained-kernel116-cache-v1"
        bundle = cache / "O0/selected"
        case = cache / "application/case"
        forcing = cache / "application/energy26.dat"
        origin = cache / "O0/accepted-day1.zip"
        protocol = json.loads((kernels / "raw/PROTOCOL116.json").read_bytes())["observations"]["O0"]
        teacher = read("local/O0/public/application/selected/full/accepted-column-1-day-2.zip")
        old_native = zipfile.ZipFile(io.BytesIO(teacher))
        original_frames = list(frames(LogicalPath(read,
            "local/O0/public/application/selected/full/original/energy08-trace.txt")))
        local, _, _ = local_reader()
        for route in ("old112-cli", "direct122", "new124-cli"):
            target = output / route
            if route == "direct122":
                binding, project = identity(bundle, case, forcing)
                with contextlib.ExitStack() as stack:
                    runner = JointNativeHost122(stack, host.executable(bundle, "energy26-donor"),
                        kernels / "products/O0/day-abort116.exe", case, target, project, binding,
                        [AcceptedOrigin116(origin, 1, binding)], protocol, forcing)
                    q["actual_direct_worker_loaded_runtime_images"] = module_identities(runner.columns[0].worker.pid)
                    save()
                    row = runner.step(1, checkpoint=True)
                    assert row["committed"] and row["day"] == 2
                    runner.close()
            else:
                command = [sys.executable, "-B", "-m",
                    "app.soil_energy112.original_project" if route == "old112-cli" else "app.joint_native124.original_project",
                    "--build-bundle", str(bundle), "--project", str(case), "--forcing", str(forcing),
                    "--output", str(target), "--restart", str(origin), "--restart-day", "1"]
                if route == "old112-cli":
                    command += ["--days", "2"]
                else:
                    command += ["--end-day", "2", "--kernel", str(kernels / "products/O0/day-abort116.exe"),
                                "--kernel-record", str(kernels / "raw/PROTOCOL116.json")]
                (output / (route + "-COMMAND.json")).write_text(json.dumps(command, indent=2) + "\n")
                with (output / (route + "-stdout.txt")).open("wb") as stdout, (output / (route + "-stderr.txt")).open("wb") as stderr:
                    result = subprocess.run(command, cwd=R, stdout=stdout, stderr=stderr, timeout=180)
                assert result.returncode == 0, (route, result.returncode)
            checkpoint = target / "accepted-column-1-day-2.zip"
            with zipfile.ZipFile(checkpoint) as z:
                native = {n: z.read(n) for n in ("result.end", "macro.bin")}
            energy = prefix_audit(target / "original", origin, checkpoint)
            residuals = local(target / "original", initial_temperature=native_state(origin)[1])
            actual_frames = list(frames(target / "original/energy08-trace.txt"))
            observation = dict(checkpoint_sha256=H(checkpoint.read_bytes()),
                original_native_equal={n: b == old_native.read(n) for n, b in native.items()},
                actual_native={n: dict(bytes=len(b), sha256=H(b)) for n, b in native.items()},
                original_thermal_frames_equal=actual_frames == [v for v in original_frames if actual_frames[0][0] <= v[0] <= actual_frames[-1][0]],
                energy=energy, local=residuals, thermal_prefixes=len(actual_frames))
            q["observations"][route] = observation
            save()
        q["pairwise_complete_native_equal"] = {}
        for a, b in [("old112-cli", "direct122"), ("old112-cli", "new124-cli"), ("direct122", "new124-cli")]:
            q["pairwise_complete_native_equal"][a + "--" + b] = all(
                q["observations"][a]["actual_native"][n] == q["observations"][b]["actual_native"][n]
                for n in ("result.end", "macro.bin"))
        q.update(status="CAUSAL_WINDOWS_COMPARISON_MEASURED_NOT_NEW_QUALIFICATION",
                 changed_reference_diagnostic_intervals=3,
                 original_archival_unequal_role_preserved=True)
        save()
        print(json.dumps({"status": q["status"], "pairwise": q["pairwise_complete_native_equal"],
                          "original_equal": {k: v["original_native_equal"] for k, v in q["observations"].items()}}))
    except Exception:
        q.update(status="CAUSAL_WINDOWS_DIAGNOSTIC_FAILED_NOT_QUALIFIED", exception=traceback.format_exc())
        save()
        raise


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    main(p.parse_args().output)
