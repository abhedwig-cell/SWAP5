"""Read retained RELEASE06 bytes and the actual daily build dependency surface.

No model, compiler, imported application, or closed admission owner is executed.
This establishes applicability of existing evidence, not new physical science.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
RELEASE = "c63ba7cda085a0e7d16fb6c720bab01fd19bfa18"
BASELINE = "da3c0dded0ac0d1be62be2b113cdb6706c2f3a36"
PRODUCER = "820f3192bf5712bc3cfd5863357d44f4910d2daf"
DATA = "67d72a20d875e98b2c3c527f0d6a59cd24f36e37"
PREFIX = "integration/f-ci/nomacro-complete01/"
WRAPPER = "tools/solute/run_water.py"
CODEC = "app/hybrid_water/original_output_thermal_domain.f90"
FLAGS = ("--macro-v5-crop-phase", "--macro-v5-crop-project",
         "--macro-v5-project", "--macro-v5-water")
MODULES = ("macro_phase11", "macro_crop09", "macro_project08", "macro_project")
DISPATCH = "".join(
    f"if __name__ == '__main__' and '{flag}' in sys.argv:\n"
    f"    from {module} import main as {module}_main\n"
    f"    raise SystemExit({module}_main(sys.argv[1:]))\n"
    for flag, module in zip(FLAGS, MODULES)
).encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def body(ref, name):
    return git("show", f"{ref}:{name}")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def text_images(raw):
    """Only exact Git/LF/CRLF checkout images, never general whitespace folding."""
    lf = raw.replace(b"\r\n", b"\n")
    return {sha(raw), sha(lf), sha(lf.replace(b"\n", b"\r\n"))}


def insertion_inverse(old, new):
    require(new.count(DISPATCH) == 1, "exact four guarded macro arms absent/duplicated")
    require(new.replace(DISPATCH, b"", 1) == old, "nonmacro wrapper body changed")


def codec_inverse(old, new):
    require(old.count(b"if(numnod<1.or.") == 1, "old codec domain changed")
    require(new.count(b"if(numnod<2.or.") == 1, "new codec domain changed")
    require(new.replace(b"if(numnod<2.or.", b"if(numnod<1.or.", 1) == old,
            "thermal codec changed outside the node guard")


def kernel_paths(raw):
    tree = ast.parse(raw)
    candidates = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.List):
            values = [x.value for x in node.value.elts if isinstance(x, ast.Constant)]
            if len(values) == 12 and all(isinstance(x, str) and x.startswith("src/")
                                         and x.endswith(".f90") for x in values):
                candidates.append(values)
    require(len(candidates) == 1, "actual daily builder twelve-source list ambiguous")
    return candidates[0]


def source_review(target):
    paths = ("app", "src", "tools/solute", "reference")
    require(not git("diff", "--name-only", PRODUCER, RELEASE, "--", *paths),
            "original scientific producer and admitted practical recipe differ")
    changes = git("diff", "--name-status", "--diff-filter=MDR", RELEASE, target,
                  "--", "app", "tools/solute", "reference").decode().splitlines()
    require(set(changes) == {f"M\t{WRAPPER}", f"M\t{CODEC}"},
            "existing public application/recipe/reference surface changed")
    insertion_inverse(body(RELEASE, WRAPPER), body(target, WRAPPER))
    codec_inverse(body(RELEASE, CODEC), body(target, CODEC))
    daily = "app/hybrid_water/daily_host.py"
    selected = kernel_paths(body(target, daily))
    closure = selected + ["app/hybrid_water/donor_adapter.f90",
                          "app/hybrid_water/main.f90",
                          "app/hybrid_water/direct_day_kernel.f90"]
    for name in closure:
        require(body(RELEASE, name) == body(target, name), f"daily kernel changed: {name}")
    modified_src = git("diff", "--name-only", "--diff-filter=MDR", RELEASE,
                       target, "--", "src").decode().splitlines()
    require(not set(modified_src).intersection(closure), "changed SRC is in daily kernel")
    return {
        "actual_twelve_source_list": selected,
        "kernel_and_adapter_driver_direct_bridge": {
            name: {"blob": git("rev-parse", f"{target}:{name}").decode().strip(),
                   "sha256": sha(body(target, name))} for name in closure},
        "modified_modern_SRC_outside_this_daily_build": modified_src,
        "existing_app_tools_reference_deltas": changes,
        "original_producer_recipe_exact_to_RELEASE06": True,
        "macro_dispatch_complete_insertion_inverse": True,
        "thermal_codec_complete_single_guard_inverse": True,
        "domain": "Original qualified nonmacro CLI argv contains none of the four explicit macro flags; no all-selector claim.",
    }


def original_context(host, opt, target, sources, custody):
    stem = f"RELEASE06_PORTABLE_{host}_{opt}_ORIGINAL_HTTP_V1.zip"
    independent_name = f"RELEASE06_{host}_{opt}_INDEPENDENT_V1.json"
    raw = body(DATA, PREFIX + stem)
    locator = custody["files"][stem]
    require(len(raw) == locator["bytes"] and sha(raw) == locator["sha256"],
            "whole original HTTP ZIP identity")
    independent_raw = body(DATA, PREFIX + independent_name)
    ind_locator = custody["files"][independent_name]
    require(len(independent_raw) == ind_locator["bytes"] and
            sha(independent_raw) == ind_locator["sha256"], "original independent read identity")
    independent = json.loads(independent_raw)
    require(independent["source"] == PRODUCER and independent["artifact_sha256"] == sha(raw),
            "original producer/HTTP binding")
    require(independent["status"] == "INDEPENDENT_ORIGINAL_HTTP_ARTIFACT_ALL_MEMBERS_SOURCES_FULL_PERIODS_NATIVE_OUTPUT_LEDGERS_AND_PUBLIC_TRANSACTIONS_PASS",
            "original qualification role changed")
    z = zipfile.ZipFile(io.BytesIO(raw))
    regular = [item for item in z.infolist() if not item.is_dir()]
    require(len({x.filename for x in regular}) == len(regular), "duplicate ZIP member")
    inventory = {item.filename: {"bytes": item.file_size, "sha256": sha(z.read(item))}
                 for item in regular}
    require(inventory == independent["artifact_member_inventory"],
            "actual original members differ from accepted independent inventory")
    rows = []
    for app in independent["applications"]:
        project = app["project"]
        prefix = f"release06-proof/{project}-build/"
        build_member = prefix + "BUILD.json"
        build_raw = z.read(build_member)
        require(sha(build_raw) == app["actual_BUILD_sha256"], "actual BUILD identity")
        build = json.loads(build_raw)
        identity = build["identity"]
        require([name for name, _ in identity["kernel_sources"]] == sources,
                "recorded kernel differs from actual daily builder")
        for name, digest in identity["kernel_sources"]:
            require(digest in text_images(body(target, name)), f"kernel bytes changed: {name}")
        for key, name in [("host", "daily_host.py"), ("adapter", "donor_adapter.f90"),
                          ("driver", "main.f90")]:
            require(identity[key] in text_images(body(target, "app/hybrid_water/" + name)),
                    f"actual original build {key} mismatch")
        require(identity["kernel_flags"][0] == "-" + opt and
                identity["donor_flags"][0] == "-" + opt, "optimization identity")
        for name, digest in identity["donor_generated"].items():
            require(sha(z.read(prefix + name)) == digest, f"original emitted source: {name}")
        selected_thermal = [name for name in inventory if name.startswith(prefix)
                            and name.rsplit("/", 1)[-1].startswith("original_output_thermal_domain.")]
        require(not selected_thermal, "changed thermal codec selected in qualified cohort")
        require(build["project"]["nodes"] >= 2, "qualified input fails new node domain")
        require(app["entire_physical_suffix_exact"] and app["entire_native_endpoint_exact"]
                and app["actual_four_private_trial_native_replays_and_public_recovery_exact"],
                "existing native/recovery qualification absent")
        original_input = f"release06-proof/{project}-full/original/swap.swp"
        # prepare_column changes SWENDTYPE and, for the registered non-original
        # output route, output groups/precision. BUILD.inputs binds the source
        # case, not this prepared worker control file. Both original identities
        # remain distinct; the latter was actually read against the accepted
        # whole-artifact inventory above. Do not normalize these into equality.
        prepared_input_digest = sha(z.read(original_input))
        rows.append({
            "project": project, "original_case": build["project"]["case"],
            "nodes": build["project"]["nodes"], "days": app["days"],
            "BUILD_member": build_member, "BUILD_sha256": sha(build_raw),
            "input_swap_swp_sha256": build["inputs"]["swap.swp"],
            "prepared_worker_swap_swp_member": original_input,
            "prepared_worker_swap_swp_sha256": prepared_input_digest,
            "source_and_prepared_input_byte_equality_claimed": False,
            "compiler": identity["compiler"], "compiler_sha256": identity["compiler_sha256"],
            "target": identity["target"], "donor_flags": identity["donor_flags"],
            "kernel_flags": identity["kernel_flags"],
            "changed_thermal_codec_not_in_actual_build": True,
            "inherited_full_mass_diagnostics": app["independent_full"],
            "inherited_cold_mass_diagnostics": app["independent_cold"],
            "original_native_suffix_and_trial_recovery_exact": True,
        })
    require({x["project"] for x in rows} == {"grass", "hupsel", "saltfarm"}, "cohort set")
    return {"host": host, "optimization": opt, "actual_producer": PRODUCER,
            "data_commit": DATA, "archive_path": PREFIX + stem,
            "archive_blob": git("rev-parse", f"{DATA}:{PREFIX}{stem}").decode().strip(),
            "archive_bytes": len(raw), "archive_sha256": sha(raw),
            "independent_read_path": PREFIX + independent_name,
            "independent_read_sha256": sha(independent_raw),
            "actual_members_read_and_hashed": len(inventory), "applications": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default=BASELINE)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    target = git("rev-parse", args.target).decode().strip()
    source = source_review(target)
    custody = json.loads(body(RELEASE, PREFIX + "RELEASE06_PORTABLE_GIT_CUSTODY_V4.json"))
    contexts = [original_context(h, o, target, source["actual_twelve_source_list"], custody)
                for h in ("WINDOWS", "UBUNTU") for o in ("O0", "O2")]
    report = {
        "status": "ACTUAL_DAILY_DEPENDENCIES_AND_TWELVE_ORIGINAL_RELEASE_COHORTS_PRESERVED",
        "target": target, "practical_authority": RELEASE, "original_scientific_source": PRODUCER,
        "source": source, "contexts": contexts,
        "compiler_executions": 0, "model_executions": 0,
        "closed_source_or_scientific_owner_executions": 0,
        "excluded_pair_actual_or_negative_model_selections": 0,
        "new_physical_qualification": False, "new_general_release_admission": False,
        "whole_energy_or_historical_scientific_equivalence": "NOT_QUALIFIED",
        "runtime_boundary": "The original DailyHost is literal to RELEASE06. SCIENCE122 optional prepared-native barrier is not silently selected by this public CLI; publication-I/O recovery and all-private-state rollback must not be inferred from these old trial-recovery results.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "contexts": len(contexts),
                      "applications": sum(len(c["applications"]) for c in contexts),
                      "members": sum(c["actual_members_read_and_hashed"] for c in contexts),
                      "output_sha256": sha(args.output.read_bytes())}))


if __name__ == "__main__":
    main()
