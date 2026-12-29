"""Independent original-HTTP reader; no compiler, worker or closed owner."""
import io
import json
import zipfile

from tests.nomacro_science71.git_bytes import H, RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science124.independent import inspect, same


def read_native(read, head, system):
    q = json.loads(read("NATIVE124.json"))
    assert q["actual_source"] == head and q["host"] == system
    assert q["status"] == "NATIVE124_ACTUAL_PUBLIC_OWN_COLD_AND_COMPLETE_DECLARED_WARM_ENERGY_PASS"
    assert q["compiler_executions"] == q["physical_Fortran_units_compiled"] == q["old_full_periods_reexecuted"] == 0
    assert not q["original_day1_replayed"] and q["excluded_pair_actual_or_negative_model_selections"] == 0
    material = q["reused_original_inputs"]["original112"]
    pin = material["retained"]
    original = Archive(pin)
    raw = original.read("original-http/" + str(pin["original_artifact_id"]) + ".zip")
    assert H(raw) == pin["original_HTTP_sha256"]
    z = zipfile.ZipFile(io.BytesIO(raw))
    assert z.testzip() is None
    original_q = json.loads(z.read("NATIVE112.json"))
    assert original_q["actual_source"] == material["original_producer"] == "776ef25a32cd73ab85076f14642e3492b833bbd3"
    assert original_q["status"].endswith("_PASS")
    for row in [*material["materialized"].values(), *material["provider_materialized"].values()]:
        body = z.read(row["original_HTTP_member"])
        assert len(body) == row["bytes"] and H(body) == row["sha256"]
    kernels = q["reused_original_inputs"]["original116"]
    ka = RetainedArchive(kernels["retained"])
    zips = {}
    for row in kernels["files"].values():
        logical = row["archive_logical"]
        if logical not in zips:
            zips[logical] = zipfile.ZipFile(io.BytesIO(ka.read(logical)))
            assert zips[logical].testzip() is None
        body = zips[logical].read(row["member"])
        assert len(body) == row["bytes"] and H(body) == row["sha256"]

    def old(name):
        assert name.startswith("local/")
        return z.read(name.removeprefix("local/"))

    actual = inspect(read, "public", old, head)
    assert same(actual, q["independent"]) and same(actual, json.loads(read("INDEPENDENT124.json")))
    assert same(json.loads(read("public/PUBLIC124.json")), q["actual_public_commands"])
    preflight = json.loads(read("preflight/PREFLIGHT124.json"))
    assert same(preflight, q["preflight"])
    assert preflight["status"] == "ACTUAL_PUBLIC_PREFLIGHT_REFUSALS_PASS"
    assert len(preflight["controls"]) == 20 and all(c["refused"] for c in preflight["controls"])
    assert preflight["compiler_executions"] == preflight["model_executions"] == 0
    assert actual["thermal_prefixes"] == q["thermal_prefixes"]
    return dict(status="ORIGINAL_HTTP_PUBLIC_INTERFACE_NATIVE_AND_ENERGY_INDEPENDENT_PASS",
                original_producer=head, host=system, public=actual,
                preflight_refusals=20, original112_materializations_checked=len(material["materialized"]),
                original_provider_materializations_checked=len(material["provider_materialized"]),
                original116_kernel_materializations_checked=len(kernels["files"]),
                compiler_executions=0, model_executions=0,
                whole_SWAP_energy_qualified=False, historical_scientific_equivalence="NOT_QUALIFIED")
