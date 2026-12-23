"""Explicit public caller of the qualified warm E112/116/122 native runtime.

Run with python -B -m app.joint_native124.original_project --help.
The original practical release command and all underlying physics stay literal.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import hashlib
import json
from pathlib import Path
import sys
import zipfile

from app.coupled_recovery116.host import AcceptedOrigin116, kernel_identity
from app.joint_native122.host import (
    AcceptedPublicationPending122, CASES, JointNativeHost122, source_composition122,
)
from app.joint_native122.native import OWNER, canonical
from app.soil_energy112.original_project import host, identity

H = lambda body: hashlib.sha256(body).hexdigest()
DOMAIN = "original-E112-warm-CDE-native122-public124-day1-to3-v1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def domain(restart_day, end_day, publication_retries):
    require(type(restart_day) is int and type(end_day) is int and
            1 <= restart_day < end_day <= 3,
            "Qualified public124 endpoints require an accepted day1/day2 origin and end day2/day3")
    require(type(publication_retries) is int and 0 <= publication_retries <= 2,
            "Publication retry count must be an integer from0 through2")


def original_binding(binding, base, control, joint, depth=0):
    """Keep every original physical/input/bundle field, and explicit ancestry.

    This is trusted scientific checkpoint custody, not a signature/authentication
    boundary against a malicious caller who can replace its own build metadata.
    """
    require(type(binding) is dict and depth <= 2, "Invalid accepted origin ancestry")
    candidate = copy.deepcopy(binding)
    build = candidate.get("build")
    require(type(build) is dict, "Missing original accepted build binding")
    recovery = build.pop("coupled_recovery116", None)
    native = build.pop("joint_native122", None)
    if recovery is not None or native is not None:
        require(type(recovery) is dict and native == joint,
                "Foreign native runtime binding")
        parent = recovery.get("parent_binding")
        require({k: v for k, v in recovery.items() if k != "parent_binding"} == control,
                "Foreign abort/recovery kernel binding")
        require(build.get("actual_kernel_sha256") == control["executable_sha256"],
                "Native origin and current abort kernel differ")
        original_binding(parent, base, control, joint, depth + 1)
        build["actual_kernel_sha256"] = base["build"]["actual_kernel_sha256"]
    require(candidate == base, "Changed original physical, input or build association")


def prepare(bundle, case, forcing, kernel, kernel_record, origin, restart_day,
            end_day, publication_retries):
    domain(restart_day, end_day, publication_retries)
    base, project = identity(bundle, case, forcing)
    require(project.case in CASES and project.solute and not project.age and not project.macro,
            "Unsupported public124 original warm profile")
    meta = json.loads((Path(bundle) / "BUILD.json").read_bytes())
    opt = meta["optimization"]
    require(opt in ("O0", "O2"), "Unsupported build optimization")
    protocol = json.loads(Path(kernel_record).read_bytes())
    record = protocol["observations"][opt]
    require(record["flags"][0] == "-" + opt, "Kernel/donor optimization mismatch")
    control = kernel_identity(kernel, record)
    control.update(trial_observer_sha256=None, observer_role=None)
    _, _, inverses = source_composition122()
    module_dir = Path(__file__).resolve().parents[1] / "joint_native122"
    root = Path(__file__).resolve().parents[2]
    joint = dict(owner=OWNER, source_inverses=inverses,
                 sources={p.relative_to(root).as_posix(): H(p.read_bytes().replace(b"\r\n", b"\n"))
                          for p in sorted(module_dir.glob("*.py"))})
    raw_origin = Path(origin).read_bytes()
    with zipfile.ZipFile(Path(origin)) as z:
        require(sorted(z.namelist()) == ["checkpoint.json", "macro.bin", "result.end"],
                "Accepted origin requires exactly the three complete native package members")
        manifest = json.loads(z.read("checkpoint.json"))
    binding = manifest["binding"]
    original_binding(binding, base, control, joint)
    require(manifest["receipt"].get("day") == restart_day and
            manifest["receipt"].get("column") == 1 and
            manifest["receipt"].get("committed") is True,
            "Accepted origin receipt differs from the requested day/column")
    return project, binding, record, H(raw_origin)


def run(bundle, case, forcing, kernel, kernel_record, origin, output, *,
        restart_day, end_day, publication_retries=2):
    project, binding, record, origin_sha = prepare(
        bundle, case, forcing, kernel, kernel_record, origin,
        restart_day, end_day, publication_retries)
    output = Path(output)
    require(not output.exists(), "Public124 output must be a fresh owned directory")
    q = dict(status="PREPARED_NOT_EXECUTED", domain=DOMAIN,
             source_sha256=H(Path(__file__).read_bytes().replace(b"\r\n", b"\n")),
             start_day=restart_day, end_day=end_day, origin_sha256=origin_sha,
             origin_binding=binding, accepted_receipts=[], recovery_events=[],
             publication_retries=[], compiler_executions=0,
             original_day1_replayed=False, old_full_period_replayed=False,
             whole_SWAP_energy_qualified=False, whole_crop_energy_qualified=False,
             historical_scientific_equivalence="NOT_QUALIFIED",
             default_practical_route_changed=False,
             excluded_pair_actual_or_negative_model_selections=0)
    runner = None

    def save():
        (output / "RUN124.json").write_bytes(canonical(q) + b"\n")

    try:
        with contextlib.ExitStack() as stack:
            runner = JointNativeHost122(
                stack, host.executable(Path(bundle), "energy26-donor"), Path(kernel),
                Path(case), output, project, binding,
                [AcceptedOrigin116(Path(origin), restart_day, binding)], record, Path(forcing))
            q.update(status="RUNNING", actual_runtime_binding=runner.binding)
            save()
            with (output / "daily124.jsonl").open("w", encoding="utf-8") as journal:
                for day in range(restart_day + 1, end_day + 1):
                    while True:
                        try:
                            row = runner.step(1, checkpoint=True)
                        except AcceptedPublicationPending122:
                            barrier = runner.barriers122[0]
                            q.update(status="PHYSICALLY_ACCEPTED_NOT_DURABLE",
                                     pending_receipt=json.loads(barrier.receipt_json))
                            save()
                            for attempt in range(publication_retries):
                                try:
                                    retried = runner.retry_publication(1)
                                except OSError as error:
                                    q["publication_retries"].append(dict(day=day,
                                        attempt=attempt + 1, durable=False, detail=str(error)))
                                    save()
                                else:
                                    q["publication_retries"].append(retried)
                                    row = json.loads(barrier.receipt_json)
                                    q.pop("pending_receipt", None)
                                    break
                            else:
                                raise AcceptedPublicationPending122(
                                    "Physical interval accepted; bounded same-process publication retries exhausted")
                        if row.get("committed") is True:
                            break
                        if row.get("worker_trial_aborted") is not True:
                            raise RuntimeError("Physical step refused; no accepted interval published")
                        q["recovery_events"].append(dict(refusal=row, recovery=runner.recover(1)))
                        save()
                    require(row["day"] == day, "Actual accepted day differs from requested endpoint")
                    q["accepted_receipts"].append(row)
                    q.update(status="RUNNING", last_durable_checkpoint=str(runner.columns[0].last_checkpoint))
                    journal.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
                    journal.flush()
                    save()
            runner.close()
            require(H(Path(origin).read_bytes()) == origin_sha, "Accepted origin changed during execution")
            q.update(status="REQUESTED_BOUNDED_WARM_NATIVE_INTERVALS_DURABLY_COMPLETED",
                     accepted_days=len(q["accepted_receipts"]), model_intervals_accepted=len(q["accepted_receipts"]))
            save()
    except Exception as error:
        pending = runner is not None and any(b.phase == "PENDING_PUBLICATION" for b in runner.barriers122)
        q.update(status="PHYSICALLY_ACCEPTED_NOT_DURABLE" if pending else "FAILED_NOT_QUALIFIED",
                 error_type=type(error).__name__, detail=str(error))
        if output.is_dir():
            try:
                save()
            except OSError:
                # The filesystem may itself be the failure. Never emit a PASS
                # merely because its error record could not be made durable.
                pass
        raise
    return q


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("build-bundle", "project", "forcing", "kernel", "kernel-record", "restart", "output"):
        parser.add_argument("--" + flag, type=Path, required=True)
    parser.add_argument("--restart-day", type=int, required=True)
    parser.add_argument("--end-day", type=int, required=True)
    parser.add_argument("--publication-retries", type=int, default=2)
    a = parser.parse_args(argv)
    try:
        result = run(a.build_bundle, a.project, a.forcing, a.kernel, a.kernel_record,
                     a.restart, a.output, restart_day=a.restart_day, end_day=a.end_day,
                     publication_retries=a.publication_retries)
    except Exception as error:
        print(json.dumps(dict(status="PUBLIC124_FAILED_NO_SUCCESS_CLAIM",
                              error_type=type(error).__name__, detail=str(error))), file=sys.stderr)
        return 1
    print(json.dumps({k: result[k] for k in ("status", "domain", "accepted_days", "last_durable_checkpoint")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
