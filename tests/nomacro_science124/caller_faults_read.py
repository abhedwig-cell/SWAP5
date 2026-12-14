"""Independent accepted-state, I/O-role, native and energy read of caller faults."""
import io
import json
import struct
from decimal import Decimal
import zipfile

from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_science112.inspect import LogicalPath
from tests.nomacro_science71.git_bytes import git, H
from tests.nomacro_science124.independent import same


def inspect(read, prefix, original_read, expected_source):
    q = json.loads(read(prefix + "/CALLER_FAULTS124.json"))
    assert q["actual_source"] == expected_source
    assert q["status"] == "ACTUAL_PUBLIC_CALLER_PREPARATION_RECOVERY_IO_RETRY_AND_PERSISTENT_NOT_DURABLE_FAILURE_PASS"
    assert q["compiler_executions"] == q["physical_units_compiled"] == q["excluded_pair_actual_or_negative_model_selections"] == 0
    assert not q["original_day1_replayed"] and not q["old_full_period_replayed"]
    assert H(git("show", expected_source + ":app/joint_native124/original_project.py")) == q["public_source_sha256"]
    assert set(q["contexts"]) == {m + "-" + o for m in ("preparation", "publication-once", "publication-persistent") for o in ("O0", "O2")}
    local, _, _ = local_reader()
    rows = []
    logical = lambda name: prefix + "/" + name.replace("\\", "/")
    for label, row in q["contexts"].items():
        opt, mode = row["opt"], row["mode"]
        public = json.loads(read(prefix + "/" + label + "/RUN124.json"))
        assert same(public, row["public_record"])
        origin = LogicalPath(original_read, f"local/{opt}/public/application/selected/full/accepted-column-1-day-1.zip")
        assert row["actual_origin_sha256"] == public["origin_sha256"] == H(origin.read_bytes())
        endpoint = LogicalPath(read, logical(row["endpoint"]))
        assert H(endpoint.read_bytes()) == row["endpoint_sha256"]
        teacher_body = original_read(row["original_teacher"]["logical"])
        assert len(teacher_body) == row["original_teacher"]["bytes"] and H(teacher_body) == row["original_teacher"]["sha256"]
        with zipfile.ZipFile(io.BytesIO(endpoint.read_bytes())) as z, zipfile.ZipFile(io.BytesIO(teacher_body)) as old:
            manifest = json.loads(z.read("checkpoint.json"))
            for name in ("result.end", "macro.bin"):
                body = z.read(name)
                assert body == old.read(name)
                assert len(body) == row["full_native_original_equal"][name]["bytes"] and H(body) == row["full_native_original_equal"][name]["sha256"]
        assert same(manifest["binding"], public["actual_runtime_binding"])
        snapshots = row["kernel_snapshots_across_io_retry"]
        for state in snapshots:
            assert state["before"] == state["after"]
            assert state["before"]["ticket"] == manifest["receipt"]["day"] == 2
            assert state["before"]["revision"] == manifest["receipt"]["revision"]
        if mode == "preparation":
            assert public["status"] == "REQUESTED_BOUNDED_WARM_NATIVE_INTERVALS_DURABLY_COMPLETED"
            assert len(public["recovery_events"]) == 1 and not public["publication_retries"] and not snapshots
            event = public["recovery_events"][0]
            refusal, recovery = event["refusal"], event["recovery"]
            assert refusal["committed"] is False and refusal["worker_trial_aborted"] is True
            assert refusal["scientific_mass_result_available"] is False
            assert refusal["kernel_before"] == refusal["kernel_after"] == recovery["kernel_before"] == recovery["kernel_after"]
            assert refusal["kernel_pid"] == recovery["kernel_pid"]
            assert recovery["replacement_worker_pid"] != recovery["retired_worker_pid"]
            assert recovery["same_legacy_worker_private_heap_restored"] is False
            assert recovery["accepted_checkpoint_sha256"] == H(origin.read_bytes())
            before = read(prefix + "/" + label + "/original/BEFORE_NATIVE_CLOCK_FAULT124.bin")
            bad = read(prefix + "/" + label + "/original/macro.bin")
            assert before[:12] == bad[:12] and before[20:] == bad[20:]
            assert struct.unpack_from("<d", before, 12)[0] - struct.unpack_from("<d", bad, 12)[0] == 1
            assert same(manifest["receipt"], public["accepted_receipts"][0])
        elif mode == "publication-once":
            assert public["status"] == "REQUESTED_BOUNDED_WARM_NATIVE_INTERVALS_DURABLY_COMPLETED"
            assert not public["recovery_events"] and len(public["publication_retries"]) == len(snapshots) == 1
            assert public["publication_retries"][0]["model_reexecuted"] is False
            assert same(manifest["receipt"], public["accepted_receipts"][0])
        else:
            assert row["endpoint_role"] == "IN_MEMORY_ACCEPTED_PAIR_EVIDENCE_NOT_A_DURABLE_PUBLIC_ENDPOINT"
            assert public["status"] == "PHYSICALLY_ACCEPTED_NOT_DURABLE"
            assert not public["accepted_receipts"] and not public["recovery_events"]
            assert len(public["publication_retries"]) == len(snapshots) == 2
            assert all(v.get("durable") is False for v in public["publication_retries"])
            assert same(manifest["receipt"], public["pending_receipt"])
            assert read(prefix + "/" + label + "/accepted-column-1-day-2.zip") == b"OWNED_TEST_ONLY_PUBLIC124_PUBLICATION_COLLISION"
            assert read(prefix + "/" + label + "/daily124.jsonl") == b""
            assert snapshots[0]["before"] == snapshots[-1]["after"]
        directory = LogicalPath(read, logical(row["accepted_directory"]))
        energy = prefix_audit(directory, origin, endpoint)
        leaf = local(directory, initial_temperature=native_state(origin)[1])
        assert same(energy, row["energy"]) and same(leaf, row["local"])
        assert energy["prefix111"]["fixed_prefix_and_local_gate_J_cm2"] == energy["fixed_period_gate_J_cm2"] == "1e-9"
        assert not energy["reported_residual_used_as_closing_term"]
        count = len(list(frames(directory / "energy08-trace.txt")))
        assert count == row["actual_accepted_thermal_prefixes"] == energy["prefix111"]["thermal_prefixes"]
        rows.append(dict(mode=mode, opt=opt, thermal_prefixes=count,
                         original_native_pair_equal=True, endpoint_role=row["endpoint_role"],
                         max_prefix_residual_J_cm2=energy["prefix111"]["maximum_absolute_prefix_residual_J_cm2"],
                         energy_independently_recomputed=True))
    assert sum(r["thermal_prefixes"] for r in rows) == q["actual_accepted_thermal_prefixes"] == 2778
    return dict(status="INDEPENDENT_ACTUAL_CALLER_PREPARATION_RECOVERY_SAME_PAIR_RETRY_AND_PERSISTENT_UNPUBLISHED_ENERGY_PASS",
                actual_original_source=expected_source, contexts=rows, context_count=6,
                actual_preparation_refusals=2, actual_successful_same_pair_publication_retries=2,
                actual_persistent_accepted_not_durable_failures=2,
                actual_durable_endpoints=4, actual_unpublished_accepted_pair_evidence_capsules=2,
                actual_accepted_thermal_prefixes=2778,
                maximum_prefix_residual_J_cm2=str(max(Decimal(r["max_prefix_residual_J_cm2"]) for r in rows)),
                same_legacy_worker_private_heap_restored=False,
                compiler_executions=0, model_executions=0, whole_SWAP_energy_qualified=False)
