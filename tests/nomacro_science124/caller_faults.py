"""Real worker/kernel/public caller error paths with owned native/I/O controls."""
import argparse
import io
import json
from pathlib import Path
import struct
import traceback
from unittest.mock import patch
import zipfile

from app.joint_native124 import original_project as public
from app.joint_native122.host import JointNativeHost122, AcceptedPublicationPending122
from app.joint_native122.native import SCHEMA, canonical
from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science71.git_bytes import git, H

COLLISION = b"OWNED_TEST_ONLY_PUBLIC124_PUBLICATION_COLLISION"


def controlled_class(mode, instances):
    class Controlled122(JointNativeHost122):
        def __init__(self, *args, **kwargs):
            self.injected124 = False
            self.io_snapshots124 = []
            super().__init__(*args, **kwargs)
            instances.append(self)

        def _prepare_native122(self, column, current, day, stocks, hydraulic, solute_budget):
            if mode == "preparation" and not self.injected124:
                self.injected124 = True
                native = current.directory / "macro.bin"
                original = native.read_bytes()
                (current.directory / "BEFORE_NATIVE_CLOCK_FAULT124.bin").write_bytes(original)
                bad = bytearray(original)
                struct.pack_into("<d", bad, 12, self.project.start_clock + day - 1)
                native.write_bytes(bad)
            return super()._prepare_native122(column, current, day, stocks, hydraulic, solute_budget)

        def _publish_native122(self, column, current, budget):
            if mode in ("publication-once", "publication-persistent") and not self.injected124:
                self.injected124 = True
                target = self.output / f"accepted-column-{column}-day-{budget['day']}.zip"
                assert not target.exists() and target.resolve().is_relative_to(self.output.resolve())
                target.write_bytes(COLLISION)
            return super()._publish_native122(column, current, budget)

        def retry_publication(self, column):
            before = self.host.snapshot(column)
            if mode == "publication-once" and not self.io_snapshots124:
                target = self.output / f"accepted-column-{column}-day-{self.columns[column-1].day}.zip"
                assert target.resolve().is_relative_to(self.output.resolve())
                assert target.read_bytes() == COLLISION
                target.unlink()  # Only this exact, owned negative fixture.
            try:
                return super().retry_publication(column)
            finally:
                after = self.host.snapshot(column)
                self.io_snapshots124.append(dict(before=before, after=after))
                assert before == after, "I/O retry changed the accepted physical kernel"
    return Controlled122


def run(work, raw):
    assert not git("status", "--porcelain"), "Persist the exact caller-control source first"
    assert raw.is_dir() and not list(raw.iterdir())
    actor = git("rev-parse", "HEAD").decode().strip()
    cache = work / "science121-retained-energy112-cache-v1"
    kernels = work / "science122-retained-kernel116-cache-v1"
    material = json.loads((cache / "MATERIALIZATION116.json").read_bytes())
    archive = Archive(material["retained"])
    local, _, _ = local_reader()
    q = dict(actual_source=actor, public_source_sha256=H(git("show", actor + ":app/joint_native124/original_project.py")),
             status="BEFORE_ACTUAL_PUBLIC_CALLER_ERROR_PATHS", contexts={},
             compiler_executions=0, physical_units_compiled=0,
             original_day1_replayed=False, old_full_period_replayed=False,
             whole_SWAP_energy_qualified=False, all_legacy_private_heap_qualified=False,
             excluded_pair_actual_or_negative_model_selections=0)

    def save():
        (raw / "CALLER_FAULTS124.json").write_text(json.dumps(q, indent=2) + "\n")

    save()
    try:
        for opt in ("O0", "O2"):
            origin = cache / opt / "accepted-day1.zip"
            origin_sha = H(origin.read_bytes())
            teacher_logical = f"local/{opt}/public/application/selected/full/accepted-column-1-day-2.zip"
            teacher_body = archive.read(teacher_logical)
            teacher = zipfile.ZipFile(io.BytesIO(teacher_body))
            for mode in ("preparation", "publication-once", "publication-persistent"):
                label = mode + "-" + opt
                output = raw / label
                instances = []
                failure = None
                with patch.object(public, "JointNativeHost122", controlled_class(mode, instances)):
                    try:
                        result = public.run(cache / opt / "selected", cache / "application/case",
                            cache / "application/energy26.dat", kernels / f"products/{opt}/day-abort116.exe",
                            kernels / "raw/PROTOCOL116.json", origin, output,
                            restart_day=1, end_day=2, publication_retries=2)
                    except AcceptedPublicationPending122 as error:
                        failure = str(error)
                        assert mode == "publication-persistent"
                    else:
                        assert mode != "publication-persistent"
                assert len(instances) == 1
                runner = instances[0]
                actual = json.loads((output / "RUN124.json").read_bytes())
                assert runner.injected124 and H(origin.read_bytes()) == origin_sha
                assert runner.host.process.poll() is not None and all(c.worker.poll() is not None for c in runner.columns)
                assert all(row["before"] == row["after"] for row in runner.io_snapshots124)
                barrier = runner.barriers122[0]
                if mode == "publication-persistent":
                    assert failure and actual["status"] == "PHYSICALLY_ACCEPTED_NOT_DURABLE"
                    assert not actual["accepted_receipts"] and not actual["recovery_events"]
                    assert len(actual["publication_retries"]) == len(runner.io_snapshots124) == 2
                    assert all(r.get("durable") is False for r in actual["publication_retries"])
                    assert barrier.phase == "PENDING_PUBLICATION" and barrier.last_durable is None
                    assert (output / "accepted-column-1-day-2.zip").read_bytes() == COLLISION
                    assert (output / "daily124.jsonl").read_bytes() == b""
                    pair = barrier.accepted
                    receipt = json.loads(barrier.receipt_json)
                    assert receipt == actual["pending_receipt"] and receipt["day"] == 2 and receipt["committed"] is True
                    endpoint = output / "UNPUBLISHED_ACCEPTED_PAIR_EVIDENCE.zip"
                    manifest = dict(schema=SCHEMA, binding=json.loads(pair.binding_json),
                                    receipt=receipt, files=pair.file_hashes)
                    with zipfile.ZipFile(endpoint, "w") as z:
                        z.writestr("result.end", pair.result_end)
                        z.writestr("macro.bin", pair.macro)
                        z.writestr("checkpoint.json", canonical(manifest))
                    endpoint_role = "IN_MEMORY_ACCEPTED_PAIR_EVIDENCE_NOT_A_DURABLE_PUBLIC_ENDPOINT"
                else:
                    assert actual["status"] == "REQUESTED_BOUNDED_WARM_NATIVE_INTERVALS_DURABLY_COMPLETED"
                    assert actual["accepted_days"] == len(actual["accepted_receipts"]) == 1
                    assert barrier.phase == "IDLE"
                    endpoint = output / "accepted-column-1-day-2.zip"
                    endpoint_role = "ACTUAL_DURABLE_PUBLIC_ENDPOINT"
                    if mode == "preparation":
                        assert len(actual["recovery_events"]) == 1 and not actual["publication_retries"]
                        assert actual["recovery_events"][0]["refusal"]["worker_trial_aborted"]
                    else:
                        assert not actual["recovery_events"] and len(actual["publication_retries"]) == 1
                        assert actual["publication_retries"][0]["model_reexecuted"] is False
                        assert len(runner.io_snapshots124) == 1
                native = {}
                with zipfile.ZipFile(endpoint) as z:
                    for name in ("result.end", "macro.bin"):
                        body = z.read(name)
                        assert body == teacher.read(name)
                        native[name] = dict(bytes=len(body), sha256=H(body), original_equal=True)
                directory = runner.columns[0].directory
                energy = prefix_audit(directory, origin, endpoint)
                leaf = local(directory, initial_temperature=native_state(origin)[1])
                accepted_frames = list(frames(directory / "energy08-trace.txt"))
                q["contexts"][label] = dict(mode=mode, opt=opt, public_record=actual,
                    expected_public_error=failure, kernel_snapshots_across_io_retry=runner.io_snapshots124,
                    endpoint_role=endpoint_role, endpoint=str(endpoint.relative_to(raw)),
                    endpoint_sha256=H(endpoint.read_bytes()), full_native_original_equal=native,
                    accepted_directory=str(directory.relative_to(raw)),
                    actual_accepted_thermal_prefixes=len(accepted_frames), energy=energy, local=leaf,
                    original_teacher=dict(logical=teacher_logical, bytes=len(teacher_body), sha256=H(teacher_body)),
                    actual_origin_sha256=origin_sha, actual_all_workers_stopped_after_return=True,
                    original_refused_preparation_trace_role="TENTATIVE_NOT_ACCEPTED" if mode == "preparation" else None)
                save()
        q.update(status="ACTUAL_PUBLIC_CALLER_PREPARATION_RECOVERY_IO_RETRY_AND_PERSISTENT_NOT_DURABLE_FAILURE_PASS",
                 contexts_count=6, actual_native_preparation_refusals=2,
                 actual_successful_same_pair_publication_retries=2,
                 actual_persistent_accepted_not_durable_failures=2,
                 actual_durable_endpoints=4, actual_unpublished_accepted_pair_evidence_capsules=2,
                 actual_accepted_thermal_prefixes=sum(r["actual_accepted_thermal_prefixes"] for r in q["contexts"].values()))
        save()
    except Exception:
        q.update(status="ACTUAL_PUBLIC_CALLER_ERROR_PATH_FAILED_NOT_QUALIFIED", exception=traceback.format_exc())
        save()
        raise
    print(json.dumps({k: q[k] for k in ("status", "contexts_count", "actual_accepted_thermal_prefixes")}))
    return q


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    run(a.work, a.output)
