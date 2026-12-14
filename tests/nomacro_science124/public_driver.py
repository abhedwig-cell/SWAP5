"""Exercise the actual new public process, then read independent old science."""
import argparse
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
import zipfile

from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath
from tests.nomacro_science71.git_bytes import git, H

R = Path(__file__).resolve().parents[2]


def run(work, raw, original_read=None):
    assert not git("status", "--porcelain"), "Persist the actual tested source first"
    source = git("rev-parse", "HEAD").decode().strip()
    cache = work / "science121-retained-energy112-cache-v1"
    kernels = work / "science122-retained-kernel116-cache-v1"
    material = json.loads((cache / "MATERIALIZATION116.json").read_bytes())
    read = original_read or Archive(material["retained"]).read
    local, _, _ = local_reader()
    q = dict(actual_source=source, status="BEFORE_ACTUAL_PUBLIC_COMMAND",
             contexts={}, compiler_executions=0, old_physical_units_compiled=0,
             original_day1_replayed=False, old_full_period_replayed=False,
             whole_SWAP_energy_qualified=False, whole_crop_energy_qualified=False,
             historical_scientific_equivalence="NOT_QUALIFIED",
             excluded_pair_actual_or_negative_model_selections=0)
    raw.mkdir(exist_ok=False)

    def save():
        (raw / "PUBLIC124.json").write_text(json.dumps(q, indent=2) + "\n")

    save()
    try:
        for opt in ("O0", "O2"):
            base = raw / opt
            base.mkdir()
            origin = cache / opt / "accepted-day1.zip"
            observations = []
            original_frames = list(frames(LogicalPath(read,
                f"local/{opt}/public/application/selected/full/original/energy08-trace.txt")))
            for day in (2, 3):
                start = time.perf_counter()
                output = base / f"day{day}"
                origin_sha = H(origin.read_bytes())
                command = [sys.executable, "-B", "-m", "app.joint_native124.original_project",
                    "--build-bundle", str(cache / opt / "selected"),
                    "--project", str(cache / "application/case"),
                    "--forcing", str(cache / "application/energy26.dat"),
                    "--kernel", str(kernels / "products" / opt / ("day-abort116.exe" if os.name == "nt" else "day-abort116")),
                    "--kernel-record", str(kernels / "raw/PROTOCOL116.json"),
                    "--restart", str(origin), "--restart-day", str(day - 1),
                    "--end-day", str(day), "--output", str(output)]
                (base / f"day{day}-COMMAND.json").write_text(json.dumps(command, indent=2) + "\n")
                with (base / f"day{day}-stdout.txt").open("wb") as stdout, (base / f"day{day}-stderr.txt").open("wb") as stderr:
                    result = subprocess.run(command, cwd=R, stdout=stdout, stderr=stderr,
                        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}, timeout=180)
                assert result.returncode == 0, (opt, day, result.returncode)
                public = json.loads((output / "RUN124.json").read_bytes())
                assert public["status"] == "REQUESTED_BOUNDED_WARM_NATIVE_INTERVALS_DURABLY_COMPLETED"
                assert public["accepted_days"] == public["model_intervals_accepted"] == 1
                assert not public["recovery_events"] and not public["publication_retries"]
                checkpoint = output / f"accepted-column-1-day-{day}.zip"
                logical = f"local/{opt}/public/application/selected/full/accepted-column-1-day-{day}.zip"
                teacher = read(logical)
                native = {}
                with zipfile.ZipFile(checkpoint) as new, zipfile.ZipFile(io.BytesIO(teacher)) as old:
                    for name in ("result.end", "macro.bin"):
                        body = new.read(name)
                        assert body == old.read(name), (opt, day, name)
                        native[name] = dict(bytes=len(body), sha256=H(body), actual_original_equal=True)
                directory = output / "original"
                actual = list(frames(directory / "energy08-trace.txt"))
                assert actual and actual == [v for v in original_frames if actual[0][0] <= v[0] <= actual[-1][0]]
                energy = prefix_audit(directory, origin, checkpoint)
                residuals = local(directory, initial_temperature=native_state(origin)[1])
                assert energy["prefix111"]["thermal_prefixes"] == len(actual)
                assert H(origin.read_bytes()) == origin_sha
                observations.append(dict(day=day, origin_sha256=origin_sha,
                    actual_public_receipt=public, complete_native_original_equal=native,
                    original_teacher=dict(logical=logical, bytes=len(teacher), sha256=H(teacher)),
                    checkpoint_sha256=H(checkpoint.read_bytes()),
                    thermal_prefixes=len(actual), unchanged_original_frames=True,
                    energy=energy, local=residuals, seconds=time.perf_counter() - start))
                q["contexts"][opt] = observations
                save()
                origin = checkpoint
        q.update(status="ACTUAL_PUBLIC_COMMAND_OWN_NATIVE_COLD_AND_COMPLETE_DECLARED_WARM_ENERGY_PASS",
                 actual_public_processes=4, actual_new_worker_children=4,
                 actual_new_kernel_children=4, accepted_changed_suffix_days=4,
                 original_native_pairs_equal=4,
                 thermal_prefixes=sum(r["thermal_prefixes"] for rows in q["contexts"].values() for r in rows))
        save()
    except Exception:
        q.update(status="ACTUAL_PUBLIC_COMMAND_FAILED_NOT_QUALIFIED", exception=traceback.format_exc())
        save()
        raise
    print(json.dumps({k: q[k] for k in ("status", "actual_public_processes", "thermal_prefixes")}))
    return q


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    run(a.work, a.output)
