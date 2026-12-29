"""Actual public preflight counterexamples; no worker/model is launched."""
import argparse
import copy
import json
import os
from pathlib import Path
import zipfile

from app.joint_native124.original_project import domain, prepare


def run(work, output):
    cache = work / "science121-retained-energy112-cache-v1"
    kernels = work / "science122-retained-kernel116-cache-v1"
    output.mkdir(exist_ok=False)
    controls = []

    def reject(name, fn):
        try:
            fn()
        except ValueError as error:
            controls.append(dict(name=name, refused=True, reason=str(error)))
        else:
            raise AssertionError("Counterfactual accepted: " + name)

    for label, args in [
        ("unqualified day0 origin", (0, 2, 2)),
        ("unqualified later endpoint", (1, 4, 2)),
        ("reversed interval", (2, 1, 2)),
        ("boolean origin day", (True, 2, 2)),
        ("boolean endpoint day", (1, True, 2)),
        ("unbounded publication retries", (1, 2, 3)),
        ("negative publication retries", (1, 2, -1)),
        ("boolean publication retry policy", (1, 2, True)),
    ]:
        reject(label, lambda args=args: domain(*args))

    for opt in ("O0", "O2"):
        bundle = cache / opt / "selected"
        case = cache / "application/case"
        forcing = cache / "application/energy26.dat"
        kernel = kernels / "products" / opt / ("day-abort116.exe" if os.name == "nt" else "day-abort116")
        protocol = kernels / "raw/PROTOCOL116.json"
        origin = cache / opt / "accepted-day1.zip"
        prepare(bundle, case, forcing, kernel, protocol, origin, 1, 2, 2)
        with zipfile.ZipFile(origin) as z:
            members = {n: z.read(n) for n in z.namelist()}
        original = json.loads(members["checkpoint.json"])
        changes = [
            ("foreign source case binding", lambda d: d["binding"].update(case="foreign-case")),
            ("foreign input inventory", lambda d: d["binding"]["inputs"].update(counterfactual="0" * 64)),
            ("foreign donor image", lambda d: d["binding"]["build"].update(actual_energy_donor_sha256="0" * 64)),
            ("partial foreign controller", lambda d: d["binding"]["build"].update(joint_native122={"owner": "foreign"})),
            ("wrong accepted origin day", lambda d: d["receipt"].update(day=2)),
            ("unaccepted origin", lambda d: d["receipt"].update(committed=False)),
        ]
        for number, (name, mutate) in enumerate(changes):
            manifest = copy.deepcopy(original)
            mutate(manifest)
            counterfactual = output / f"{opt}-{number}-metadata-counterfactual.zip"
            with zipfile.ZipFile(counterfactual, "w") as z:
                for n, b in members.items():
                    z.writestr(n, json.dumps(manifest).encode() if n == "checkpoint.json" else b)
            reject(opt + ": " + name, lambda c=counterfactual: prepare(
                bundle, case, forcing, kernel, protocol, c, 1, 2, 2))
    report = dict(status="ACTUAL_PUBLIC_PREFLIGHT_REFUSALS_PASS", controls=controls,
                  valid_original_profiles=2, compiler_executions=0, model_executions=0,
                  excluded_pair_actual_or_negative_model_selections=0)
    (output / "PREFLIGHT124.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "controls": len(controls)}))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    run(a.work, a.output)
