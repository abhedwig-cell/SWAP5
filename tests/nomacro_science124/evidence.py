"""Original retained public science, with immutable prior qualification inheritance."""
import json
from decimal import Decimal
from pathlib import Path

from tests.nomacro_science71.git_bytes import git, H, RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science124.independent import inspect, same
from tests.nomacro_science124.fresh_native import read_native
from tests.nomacro_science124.caller_faults_read import inspect as inspect_faults
from tests.nomacro_science124.current_scope import BASE, QUALIFIED


def previous122(pin):
    raw = git("show", pin["data"] + ":" + pin["path"])
    assert len(raw) == pin["bytes"] and H(raw) == pin["sha256"]
    final = json.loads(raw)
    receipt = json.loads(git("show", BASE + ":integration/nomacro-science122/CANONICAL_ADMISSION_RECEIPT.json"))
    assert final["canonical_metadata"] == BASE and final["actual_metadata"]["M"] == BASE
    assert final["actual_code"]["M"] == receipt["qualified_code_M"] == "b63858535d51bca5eb540041900ed8cc0bacb16d"
    q = final["qualification"]
    assert q["total_profiles"] == q["actual_preparation_aborts"] == q["actual_accepted_publication_failures_and_retries"] == 6
    assert q["full_native_pairs_equal_original"] == q["accepted_changed_suffix_days"] == 18
    assert q["actual_original_thermal_prefixes"] == receipt["actual_original_thermal_prefixes"] == 9108
    assert q["source_controls_per_actor"] == receipt["coherent_source_controls_per_actor"] == 514
    assert receipt["PR_selected_terminal_success"] == 11 and receipt["canonical_selected_terminal_success"] == 4
    assert receipt["joint_native_publication_qualified"] is True
    confirmed = final["all_eight_primary_custody_Git_bytes_and_remote_refs_verified"]
    assert len(confirmed) == 8 and all(v["actual_Git_whole_bytes_read"] is True and
                                     v["remote_retained_ref_exact"] is True for v in confirmed.values())
    assert final["all_legacy_private_heap_qualified"] is final["whole_SWAP_energy_qualified"] is False
    return dict(status="ACTUAL_ADMITTED122_QUALIFICATION_INHERITED_WITH_ALL_PRIOR_SOURCE_LITERAL",
                actual_code=final["actual_code"], actual_metadata=final["actual_metadata"],
                original_qualification=q, whole_SWAP_energy_qualified=False,
                original_private_B1_rollback_authority="SCIENCE121_UNCHANGED", old_owner_executed=False)


def selected(pins):
    local_archive = RetainedArchive(pins["local_public124"])
    original_pin = local_archive.manifest["original112_input_binding"]["retained"]
    original = Archive(original_pin)
    local = inspect(local_archive.read, "raw/local", original.read,
                    "017943514cdbc2f5aa45b4a8e71b51d4739399e0")
    assert same(local, local_archive.manifest["independent_read"] if "independent_read" in local_archive.manifest else local_archive.manifest["independent"])
    first = RetainedArchive(pins["first_native124"])
    ubuntu_body = first.read("original-http/16787836488.zip")
    import io, zipfile
    ubuntu_zip = zipfile.ZipFile(io.BytesIO(ubuntu_body))
    assert H(ubuntu_body) == "5a1b563b0d660eebb47d38734d585e1d695fb3cd6681d9d532c925d84e9bc4fa"
    ubuntu = read_native(ubuntu_zip.read, "4c741c19c22811234cda458d97a55b394ae7713a", "Ubuntu")
    assert same(ubuntu, first.manifest["independent_Ubuntu"])
    assert first.manifest["Windows_qualified"] is False
    assert first.manifest["Windows_unequal_original_native_finding"]["files"]["result.end"]["different_byte_count"] > 0
    completed = RetainedArchive(pins["completed_native124"])
    windows_body = completed.read("original-http/matching-Windows/16790005718.zip")
    windows_zip = zipfile.ZipFile(io.BytesIO(windows_body))
    assert H(windows_body) == "73f0bbdef3b5ae1b93cc0e91e74ad0c63980f824ab9bc4849ca4ea433223d135"
    windows = read_native(windows_zip.read, "03682aa42047e8c8c4469b1a20deb924da0c0d54", "Windows")
    assert same(windows, completed.manifest["matching_Windows_independent"])
    diagnostic = completed.manifest["Windows2022_diagnostic_independent"]
    assert diagnostic["all_three_actual_complete_pairs_equal"] is True
    assert diagnostic["all_three_archival_pairs_unequal"] is True
    assert diagnostic["new_scientific_qualification"] is False
    assert completed.manifest["source_sparse_preflight_refusal_preserved_before_model"] is True
    faults_archive = RetainedArchive(pins["caller_faults124"])
    faults = inspect_faults(faults_archive.read, "caller-faults", original.read,
                           "9be915255c722b2326fb62dc985c1fb1b71e54ea")
    assert same(faults, faults_archive.manifest["independent"])
    assert faults_archive.manifest["persistent_accepted_pair_evidence_is_not_a_durable_publication"] is True
    assert faults_archive.manifest["first_preparation_refused_trace_is_tentative_not_accepted"] is True
    # This is an explicitly parameterized repository-byte reader, not an old
    # sealed scientific/admission owner. Its subject is the actual current HEAD.
    path = "integration/nomacro-release-current123/read_preservation.py"
    root = Path(__file__).resolve().parents[2]
    namespace = {"__file__": str(root / path), "__name__": "retained_parameterized_release123_reader"}
    exec(compile(git("show", QUALIFIED + ":" + path), "retained-parameterized-release123-reader", "exec"), namespace)
    practical_source = namespace["source_review"]("HEAD")
    for name in ("RELEASE06_CURRENT_DEPENDENCIES_V1.json", "READER_REFUSAL_CONTROLS_V1.json"):
        raw = completed.read("raw-current123-review/" + name)
        recorded = json.loads(git("show", QUALIFIED + ":integration/nomacro-release-current123/" + name))
        assert same(json.loads(raw), recorded)  # Distinct raw/Git text images, not byte equality.
    prior = previous122(pins["previous_actual122_recovery"])
    normal_prefixes = local["thermal_prefixes"] + ubuntu["public"]["thermal_prefixes"] + windows["public"]["thermal_prefixes"]
    assert normal_prefixes == 3544 and faults["actual_accepted_thermal_prefixes"] == 2778
    maximum = max(Decimal(s) for s in (local["maximum_prefix_residual_J_cm2"], ubuntu["public"]["maximum_prefix_residual_J_cm2"], windows["public"]["maximum_prefix_residual_J_cm2"], faults["maximum_prefix_residual_J_cm2"]))
    assert maximum < Decimal("1e-9")
    return dict(normal_profiles=6, actual_normal_public_processes=12,
                original_native_pairs_equal=12, normal_thermal_prefixes=normal_prefixes,
                caller_error_path_contexts=6, caller_accepted_thermal_prefixes=2778,
                normal_and_control_accepted_thermal_prefixes=6322,
                actual_preparation_refusals=2, actual_successful_same_pair_publication_retries=2,
                actual_persistent_accepted_not_durable_failures=2,
                actual_caller_durable_endpoints=4, actual_unpublished_accepted_pair_evidence_capsules=2,
                maximum_prefix_energy_residual_J_cm2=str(maximum), energy_gate_J_cm2="1e-9",
                local=local, native_Ubuntu=ubuntu, native_Windows=windows, caller_faults=faults,
                practical_release_source_preservation=practical_source,
                Windows2022_archival_unequal_and_diagnostic_roles_preserved=True,
                original_matching_host_sparse_refusal_before_model_preserved=True,
                previous122=prior, whole_SWAP_energy_qualified=False,
                whole_crop_energy_qualified=False, original_frozen_material_full_energy_qualified=False,
                historical_scientific_equivalence="NOT_QUALIFIED", old_closed_owners_executed=False,
                compiler_executions=0, model_executions=0)
