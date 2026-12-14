"""New public-process suffixes using literal original host-specific providers."""
import argparse
import json
import os
from pathlib import Path
import traceback

from tests.nomacro_science71.git_bytes import git, H
from tests.nomacro_science122.native122 import prepare as retained_inputs
from tests.nomacro_science124.preflight import run as preflight
from tests.nomacro_science124.public_driver import run as public
from tests.nomacro_science124.independent import inspect

R = Path(__file__).resolve().parents[2]
BASE = "da3c0dded0ac0d1be62be2b113cdb6706c2f3a36"


def scope():
    assert not git("status", "--porcelain")
    actor = git("rev-parse", "HEAD").decode().strip()
    selection = json.loads((R / "tests/nomacro_science124/SELECT_NATIVE124.json").read_bytes())
    if os.environ.get("GITHUB_ACTIONS") == "true":
        git("fetch", "--no-tags", "--filter=blob:none", "origin", *selection["fetch_refs"])
    assert selection["baseline"] == BASE
    assert git("show", "-s", "--format=%P", actor).decode().split() == [selection["qualified_parent"]]
    assert git("diff", "--name-only", selection["qualified_parent"], actor).decode().splitlines() == ["tests/nomacro_science124/SELECT_NATIVE124.json"]
    def tree(ref):
        return {p: v for row in git("ls-tree", "-r", "-z", ref).split(b"\0") if row for v, p in [row.split(b"\t", 1)]}
    old, now = tree(BASE), tree(actor)
    assert all(now.get(p) == v for p, v in old.items()), "Changed admitted prior source/owner/evidence"
    assert all(p.startswith(("app/joint_native124/", "tests/nomacro_science124/",
                             "integration/nomacro-science124/", "integration/nomacro-release-current123/"))
               or p in (".github/workflows/nomacro-science124.yml",
                        ".github/workflows/nomacro-science124-windows-diagnostic.yml")
               for p in git("diff", "--name-only", BASE, actor).decode().splitlines())
    for path, digest in selection["source_sha256"].items():
        body = git("show", actor + ":" + path)
        assert H(body) == digest and body.replace(b"\r\n", b"\n") == (R / path).read_bytes().replace(b"\r\n", b"\n")
    return actor, selection


def main(output):
    output.mkdir()
    actor, selection = scope()
    system = "Windows" if os.name == "nt" else "Ubuntu"
    q = dict(actual_source=actor, host=system, status="BEFORE_ORIGINAL_INPUT_DECODE",
             compiler_executions=0, physical_Fortran_units_compiled=0,
             old_full_periods_reexecuted=0, original_day1_replayed=False,
             excluded_pair_actual_or_negative_model_selections=0,
             whole_SWAP_energy_qualified=False, whole_crop_energy_qualified=False,
             historical_scientific_equivalence="NOT_QUALIFIED")

    def save():
        (output / "NATIVE124.json").write_text(json.dumps(q, indent=2) + "\n")

    save()
    try:
        work = output / "work"
        work.mkdir()
        read, q["reused_original_inputs"] = retained_inputs(work, system)
        save()
        preflight(work, output / "preflight")
        q["preflight"] = json.loads((output / "preflight/PREFLIGHT124.json").read_bytes())
        q["actual_public_commands"] = public(work, output / "public", original_read=read)
        q["independent"] = inspect(lambda n: (output / n).read_bytes(), "public", read, actor)
        (output / "INDEPENDENT124.json").write_text(json.dumps(q["independent"], indent=2) + "\n")
        assert scope()[0] == actor
        q.update(status="NATIVE124_ACTUAL_PUBLIC_OWN_COLD_AND_COMPLETE_DECLARED_WARM_ENERGY_PASS",
                 actual_public_processes=4, accepted_changed_suffix_days=4,
                 original_native_pairs_equal=4,
                 thermal_prefixes=q["actual_public_commands"]["thermal_prefixes"])
        save()
        print(q["status"])
    except Exception:
        q.update(status="NATIVE124_FAILED_NOT_QUALIFIED", exception=traceback.format_exc())
        save()
        raise
    return q


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    main(a.output)
