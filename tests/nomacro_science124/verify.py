"""Current composed124 admission owner; original qualified producers stay explicit."""
import argparse
import json
import re
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path[:] = [str(R)] + [p for p in sys.path if Path(p or ".").resolve() not in (R, Path(__file__).resolve().parent)]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science124.current_scope import check, tree, META, expected_custody
from tests.nomacro_science124.evidence import selected

SEAL='197c19bf18f261fc80383936001e8dfbc0abf970'


def sealed():
    assert re.fullmatch("[0-9a-f]{40}", SEAL), "Seal the actual current124 source before admission"
    before, now = tree(SEAL), tree("HEAD")
    validate_sealed(before, now,
                    lambda p: git("show", SEAL + ":" + p),
                    lambda p: git("show", "HEAD:" + p))
    return dict(actual_seal=SEAL, only_four_own_admission_metadata_paths_excepted=True,
                only_seal_anchor_line_normalized=True)


def validate_sealed(before, now, read_before, read_now):
    assert set(before) - META == set(now) - META
    for path, entry in now.items():
        if path in META:
            continue
        if path == "tests/nomacro_science124/verify.py":
            normalize = lambda b: re.sub(br"(?m)^SEAL='[^']+'$", b"SEAL='ACTUAL_ANCHOR'", b)
            assert normalize(read_before(path)) == normalize(read_now(path))
        else:
            assert entry == before[path], ("Changed sealed current124 source", path)


def publication_dependencies_unchanged():
    check()
    sealed()
    return True


def verify(output):
    scope = check()
    seal = sealed()
    science = selected(expected_custody())
    actor = git("rev-parse", "HEAD").decode().strip()
    q = dict(status="CURRENT124_ACTUAL_PUBLIC_OWN_NATIVE_COLD_CALLER_REFUSAL_IO_RETRY_AND_COMPLETE_DECLARED_WARM_ENERGY_WITH_LITERAL_PRIOR_PRESERVATION",
             actual_head=actor, actual_tree=git("rev-parse", "HEAD^{tree}").decode().strip(),
             scope=scope, seal=seal, current_selected124=science,
             functional_release="PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED",
             bounded_science="EXPLICIT_ORIGINAL_WARM_CDE_PUBLIC_COMMAND_DAY1_TO3_AND_ACTUAL_CALLER_PREPARATION_RECOVERY_ACCEPTED_IO_RETRY_PERSISTENT_NOT_DURABLE_FAILURE",
             general_release_promotion=False, canonical_admitted=False,
             all_legacy_private_heap_qualified=False, whole_SWAP_energy_qualified=False,
             whole_crop_energy_qualified=False, original_frozen_material_full_energy_qualified=False,
             historical_scientific_equivalence="NOT_QUALIFIED",
             original_default_route_or_default_B1_equations_changed=False,
             persistent_IO_failure_is_not_physical_refusal_or_successful_publication=True,
             old_closed_owners_executed=False, old_owner_HEAD_projected=False,
             compiler_executions=0, model_executions=0,
             excluded_pair_actual_or_negative_model_selections=0, root_task_active=True)
    assert actor == git("rev-parse", "HEAD").decode().strip() and not git("status", "--porcelain")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(q, indent=2) + "\n")
    print(q["status"])
    return q


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    verify(p.parse_args().output)
