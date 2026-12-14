"""Current composed124 source contract; prior source and closed owners literal."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from functools import lru_cache

from tests.nomacro_science71.git_bytes import git, H, blobs

R = Path(__file__).resolve().parents[2]
BASE = "da3c0dded0ac0d1be62be2b113cdb6706c2f3a36"
QUALIFIED = "40b9bc74411ae94665a41c82df438457fb10dc59"
CONTRACT = "tests/nomacro_science124/CURRENT_SOURCE_CONTRACT_V1.json"
PREFIX = "integration/nomacro-science124/"
META = {PREFIX + n for n in ("STATUS.json", "RECOVERY.md", "CANONICAL_ADMISSION_RECEIPT.json", "CI_CUSTODY.json")}
DISPATCH = {".github/workflows/fci-canonical.yml", ".github/workflows/joint-rc1-admission.yml",
            ".github/workflows/fci96-fross12-postimage-preservation.yml",
            "tests/nomacro_drainage/frost_publication_scope.py"}
OWNER = {"tests/nomacro_science124/" + n for n in ("current_scope.py", "verify.py", "evidence.py",
          "test_current_scope.py", "unchanged_fross.py", "CURRENT_SOURCE_CONTRACT_V1.json")} | {PREFIX + "CURRENT_CUSTODY_V1.json"}


def tree(ref):
    return {p.decode(): v.decode() for row in git("ls-tree", "-r", "-z", ref).split(b"\0")
            if row for v, p in [row.split(b"\t", 1)]}


def blob_entry(body):
    return "100644 blob " + hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()


def same_json(a, b):
    return json.dumps(a, sort_keys=True, separators=(",", ":")) == json.dumps(b, sort_keys=True, separators=(",", ":"))


@lru_cache(maxsize=1)
def baseline_tree():
    return tree(BASE)


@lru_cache(maxsize=1)
def baseline_dispatch():
    return blobs(BASE, sorted(DISPATCH))


@lru_cache(maxsize=1)
def qualified_paths():
    return sorted(p for p in git("diff", "--name-only", BASE, QUALIFIED).decode().splitlines()
                  if p not in META | OWNER | DISPATCH)


@lru_cache(maxsize=1)
def fixed_source():
    previous = json.loads(git("show", BASE + ":tests/nomacro_science122/CURRENT_SOURCE_CONTRACT_V1.json"))["fixed_source_sha256"]
    return {**previous, **{p: H(b) for p, b in blobs(QUALIFIED, qualified_paths()).items()}}


@lru_cache(maxsize=1)
def expected_custody():
    return json.loads(git("show", QUALIFIED + ":" + PREFIX + "CURRENT_CUSTODY_V1.json"))


@lru_cache(maxsize=1)
def expected_status():
    return json.loads(git("show", QUALIFIED + ":" + PREFIX + "STATUS.json"))


def expected_recovery():
    return git("show", QUALIFIED + ":" + PREFIX + "RECOVERY.md")


def pending_receipt():
    return json.loads(git("show", QUALIFIED + ":" + PREFIX + "CANONICAL_ADMISSION_RECEIPT.json"))


@lru_cache(maxsize=1)
def retained_commits():
    pins = expected_custody()
    previous = pins["previous_actual122_recovery"]
    raw = git("show", previous["data"] + ":" + previous["path"])
    assert len(raw) == previous["bytes"] and H(raw) == previous["sha256"]
    final = json.loads(raw)
    assert final["actual_metadata"]["M"] == BASE
    extra = [v["data"] for v in pins.values() if isinstance(v, dict) and "data" in v]
    # Fetch the actual current readers' closure, rather than all302 historical
    # data refs from the preceding owner. Old qualification is inherited by its
    # exact canonical receipt/signature and unchanged prior dependency surface.
    return sorted({BASE, QUALIFIED, "f300667d0a23d00339c7334c04dbec406893ec3a",
                   "c63ba7cda085a0e7d16fb6c720bab01fd19bfa18",
                   "820f3192bf5712bc3cfd5863357d44f4910d2daf",
                   "1688d5eed12b2794a6b8f0663a9df221a588fc45",
                   "2a79818fb1241f8a902d020fca3ae282d8c9838c",
                   "9845948760a6f44f1b3a7a934d0ab2f33c42e4ac",
                   "4688fd3ea7ccbc92bf8183ff8838e77142d18ff2",
                   "bea0a3188afb3197395a4c1ea59acb6819438c25",
                   "11b518d640a645bab8b7168b0cd195c750f7bca5",
                   "017943514cdbc2f5aa45b4a8e71b51d4739399e0",
                   "4c741c19c22811234cda458d97a55b394ae7713a",
                   "03682aa42047e8c8c4469b1a20deb924da0c0d54",
                   "9be915255c722b2326fb62dc985c1fb1b71e54ea", *extra})


def insertions():
    return {
        ".github/workflows/fci-canonical.yml": [
            'if [[ -f tests/nomacro_science124/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_science124/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-science124.json"\n          el',
            '${{ runner.temp }}/modular-feedback/nomacro-science124.json\n            ',
        ],
        ".github/workflows/joint-rc1-admission.yml": [
            '/integration/nomacro-science124/*.json\n            /integration/nomacro-release-current123/\n            ',
            "if Path('tests/nomacro_science124/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_science124/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_science124/verify.py','--output',str(out/'RESULT.json')]]\n          el",
        ],
        ".github/workflows/fci96-fross12-postimage-preservation.yml": [
            'if [[ -f tests/nomacro_science124/verify.py ]]; then\n            python3 -B tests/nomacro_science124/unchanged_fross.py --output "$RUNNER_TEMP/science102-fross-source.json"\n          el',
        ],
        "tests/nomacro_drainage/frost_publication_scope.py": [
            "    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science124/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science124/verify.py'\n        spec=importlib.util.spec_from_file_location('science124_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n",
        ],
    }


def expected_contract():
    return dict(baseline=BASE, qualified_source=QUALIFIED, qualified_paths=qualified_paths(),
                fixed_source_sha256=fixed_source(), shared_inverse_insertions=insertions(),
                retained_commits=retained_commits(), scientific_custody=expected_custody())


def validate(now, read):
    old = baseline_tree()
    for path, entry in old.items():
        if path in DISPATCH:
            body = read(path)
            assert now[path] == blob_entry(body)
            for chunk in insertions()[path]:
                raw = chunk.encode()
                assert body.count(raw) == 1, ("Missing/duplicated current dispatch insertion", path)
                body = body.replace(raw, b"", 1)
            assert body == baseline_dispatch()[path], ("Changed prior dispatch body", path)
        else:
            assert now.get(path) == entry, ("Changed prior source/input/evidence/closed owner", path)
    added = set(now) - set(old)
    wanted = set(qualified_paths()) | OWNER | META
    assert added == wanted, ("Uncontracted new source path", added ^ wanted)
    for path, digest in fixed_source().items():
        assert now[path] == blob_entry(read(path)) and H(read(path)) == digest, ("Changed qualified/inherited dependency", path)
    assert same_json(json.loads(read(CONTRACT)), expected_contract()), "Changed current source contract"
    assert same_json(json.loads(read(PREFIX + "CURRENT_CUSTODY_V1.json")), expected_custody()), "Changed source/data/failure-role custody"
    assert same_json(json.loads(read(PREFIX + "STATUS.json")), expected_status()), "Changed scientific fact/count/type/promotion"
    assert read(PREFIX + "RECOVERY.md") == expected_recovery(), "Changed recorded recovery"
    for name in ("CANONICAL_ADMISSION_RECEIPT.json", "CI_CUSTODY.json"):
        assert same_json(json.loads(read(PREFIX + name)), pending_receipt()), "Premature or altered admission receipt"
    return dict(all_prior_source_input_evidence_and_closed_owners_literal_except_four_inverse_dispatch_groups=True,
                all_four_dispatch_groups_complete_inverse=True,
                qualified_and_inherited_fixed_source_files=len(fixed_source()),
                current_public_caller_literal_to_actual_qualified_producers=True,
                all_actual_failure_censor_tentative_and_unpublished_roles_preserved=True,
                new_paths=sorted(added), whole_SWAP_energy_qualified=False)


def check():
    if os.environ.get("GITHUB_ACTIONS") == "true":
        def missing(refs):
            absent = [r for r in refs if subprocess.run(["git", "cat-file", "-e", r + "^{commit}"], cwd=R,
                capture_output=True, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"}).returncode]
            if absent:
                subprocess.run(["git", "fetch", "--no-tags", "--filter=blob:none", "origin", *absent], cwd=R, check=True)
        missing([BASE, QUALIFIED])
        missing(retained_commits())
    actor = git("rev-parse", "HEAD").decode().strip()
    assert not git("status", "--porcelain") and not git("for-each-ref", "--format=%(refname)", "refs/replace")
    subprocess.run(["git", "merge-base", "--is-ancestor", BASE, actor], cwd=R, check=True)
    paths = sorted(set(fixed_source()) | DISPATCH | META | {CONTRACT, PREFIX + "CURRENT_CUSTODY_V1.json"})
    bodies = blobs(actor, paths)
    result = validate(tree(actor), bodies.__getitem__)
    for path in ("reference", "src", "app/hybrid_water"):
        assert git("rev-parse", actor + ":" + path) == git("rev-parse", BASE + ":" + path)
    for path, raw in bodies.items():
        physical = R / path
        if physical.is_file():
            assert physical.read_bytes().replace(b"\r\n", b"\n") == raw.replace(b"\r\n", b"\n"), ("Changed materialized source", path)
    sys.path.insert(0, str(R / "app/hybrid_water"))
    from fortran_build import closure
    units, _ = closure("app/hybrid_water/project_window.f90")
    default = [p.relative_to(R).as_posix() for p in units]
    old, now = baseline_tree(), tree(actor)
    assert len(default) == 290 and all(now[p] == old[p] for p in default)
    assert actor == git("rev-parse", "HEAD").decode().strip() and not git("status", "--porcelain")
    return dict(**result, baseline=BASE, default_application_compile_closure_files=290,
                all290_default_compile_inputs_literal=True, compiler_executions=0, model_executions=0)
