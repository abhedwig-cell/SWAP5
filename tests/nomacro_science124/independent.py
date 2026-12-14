"""Read actual public artifacts and reassemble independent native/energy proof."""
import io
import json
from decimal import Decimal
import zipfile

from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_science112.inspect import LogicalPath
from tests.nomacro_science71.git_bytes import git, H


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def inspect(read, prefix, original_read, expected_source):
    public = json.loads(read(prefix + "/PUBLIC124.json"))
    assert public["actual_source"] == expected_source
    assert public["status"] == "ACTUAL_PUBLIC_COMMAND_OWN_NATIVE_COLD_AND_COMPLETE_DECLARED_WARM_ENERGY_PASS"
    assert public["actual_public_processes"] == public["accepted_changed_suffix_days"] == public["original_native_pairs_equal"] == 4
    assert public["compiler_executions"] == public["old_physical_units_compiled"] == 0
    assert not public["original_day1_replayed"] and not public["old_full_period_replayed"]
    assert public["excluded_pair_actual_or_negative_model_selections"] == 0
    source_sha = H(git("show", expected_source + ":app/joint_native124/original_project.py").replace(b"\r\n", b"\n"))
    local, _, _ = local_reader()
    results = []
    for opt in ("O0", "O2"):
        rows = public["contexts"][opt]
        assert [r["day"] for r in rows] == [2, 3]
        original_frames = list(frames(LogicalPath(original_read,
            f"local/{opt}/public/application/selected/full/original/energy08-trace.txt")))
        origin = LogicalPath(original_read,
            f"local/{opt}/public/application/selected/full/accepted-column-1-day-1.zip")
        for row in rows:
            day = row["day"]
            output = f"{prefix}/{opt}/day{day}"
            run = json.loads(read(output + "/RUN124.json"))
            assert same(run, row["actual_public_receipt"]) and run["source_sha256"] == source_sha
            assert run["status"] == "REQUESTED_BOUNDED_WARM_NATIVE_INTERVALS_DURABLY_COMPLETED"
            assert run["accepted_days"] == run["model_intervals_accepted"] == 1
            assert not run["recovery_events"] and not run["publication_retries"]
            assert row["origin_sha256"] == run["origin_sha256"] == H(origin.read_bytes())
            checkpoint = LogicalPath(read, output + f"/accepted-column-1-day-{day}.zip")
            assert H(checkpoint.read_bytes()) == row["checkpoint_sha256"]
            teacher = original_read(row["original_teacher"]["logical"])
            assert len(teacher) == row["original_teacher"]["bytes"] and H(teacher) == row["original_teacher"]["sha256"]
            with zipfile.ZipFile(io.BytesIO(checkpoint.read_bytes())) as actual, zipfile.ZipFile(io.BytesIO(teacher)) as original:
                for name in ("result.end", "macro.bin"):
                    body = actual.read(name)
                    assert body == original.read(name)
                    assert len(body) == row["complete_native_original_equal"][name]["bytes"]
                    assert H(body) == row["complete_native_original_equal"][name]["sha256"]
                manifest = json.loads(actual.read("checkpoint.json"))
            assert same(manifest["binding"], run["actual_runtime_binding"])
            assert same(manifest["receipt"], run["accepted_receipts"][0])
            directory = LogicalPath(read, output + "/original")
            actual_frames = list(frames(directory / "energy08-trace.txt"))
            assert len(actual_frames) == row["thermal_prefixes"] and actual_frames
            assert actual_frames == [v for v in original_frames if actual_frames[0][0] <= v[0] <= actual_frames[-1][0]]
            energy = prefix_audit(directory, origin, checkpoint)
            residuals = local(directory, initial_temperature=native_state(origin)[1])
            assert same(energy, row["energy"]) and same(residuals, row["local"])
            assert energy["prefix111"]["precision_digits"] == residuals["precision_digits"] == 100
            assert energy["prefix111"]["fixed_prefix_and_local_gate_J_cm2"] == energy["fixed_period_gate_J_cm2"] == "1e-9"
            assert not energy["reported_residual_used_as_closing_term"]
            results.append(dict(opt=opt, day=day, thermal_prefixes=len(actual_frames),
                complete_native_pair_original_equal=True, origin_sha256=H(origin.read_bytes()),
                checkpoint_sha256=H(checkpoint.read_bytes()),
                max_prefix_residual_J_cm2=energy["prefix111"]["maximum_absolute_prefix_residual_J_cm2"],
                max_local_residual_J_cm2=energy["prefix111"]["maximum_absolute_local_residual_J_cm2"],
                original_thermal_frames_unchanged=True, local_and_fixed_origin_energy_recomputed=True))
            origin = checkpoint
    assert sum(r["thermal_prefixes"] for r in results) == public["thermal_prefixes"]
    return dict(status="INDEPENDENT_ACTUAL_PUBLIC_COMPLETE_NATIVE_AND_DECLARED_ENERGY_PASS",
                actual_original_source=expected_source, contexts=results, public_processes=4,
                native_pairs_original_equal=4, thermal_prefixes=public["thermal_prefixes"],
                maximum_prefix_residual_J_cm2=str(max(Decimal(r["max_prefix_residual_J_cm2"]) for r in results)),
                compiler_executions=0, model_executions=0,
                whole_SWAP_energy_qualified=False, historical_scientific_equivalence="NOT_QUALIFIED")
