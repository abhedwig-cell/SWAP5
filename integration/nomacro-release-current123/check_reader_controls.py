"""Counterfactual dependency/custody refusals; no model inputs are selected."""
import importlib.util
import json
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("preservation123", Path(__file__).with_name("read_preservation.py"))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


def main():
    old = p.body(p.RELEASE, p.WRAPPER)
    new = p.body(p.BASELINE, p.WRAPPER)
    old_codec = p.body(p.RELEASE, p.CODEC)
    new_codec = p.body(p.BASELINE, p.CODEC)
    daily = p.body(p.BASELINE, "app/hybrid_water/daily_host.py")
    p.insertion_inverse(old, new)
    p.codec_inverse(old_codec, new_codec)
    sources = p.kernel_paths(daily)
    controls = []

    def reject(name, operation):
        try:
            operation()
        except ValueError as exc:
            controls.append({"control": name, "refused": True, "reason": str(exc)})
        else:
            raise AssertionError("counterfactual accepted: " + name)

    reject("macro arm selects imported modules", lambda: p.insertion_inverse(
        old, new.replace(b"__name__ == '__main__' and", b"__name__ == '__main__' or", 1)))
    reject("duplicate macro arm", lambda: p.insertion_inverse(old, new + p.DISPATCH))
    reject("unaccounted nonmacro body change", lambda: p.insertion_inverse(old, new + b"\nraise RuntimeError('changed')\n"))
    reject("thermal node guard tightened beyond accepted inverse", lambda: p.codec_inverse(
        old_codec, new_codec.replace(b"numnod<2", b"numnod<3")))
    reject("unaccounted thermal codec body change", lambda: p.codec_inverse(
        old_codec, new_codec.replace(b"header,witness", b"witness,header")))
    reject("different daily kernel list", lambda: p.kernel_paths(
        daily.replace(('        "' + sources[0] + '",\n').encode(), b"", 1)))
    original_body = p.body

    def changed_kernel(ref, name):
        result = original_body(ref, name)
        return result + b"\n! counterfactual changed physical source\n" if ref == p.BASELINE and name == sources[0] else result

    with patch.object(p, "body", side_effect=changed_kernel):
        reject("changed actually selected kernel source", lambda: p.source_review(p.BASELINE))

    custody = json.loads(original_body(p.RELEASE, p.PREFIX + "RELEASE06_PORTABLE_GIT_CUSTODY_V4.json"))
    archive_path = p.PREFIX + "RELEASE06_PORTABLE_WINDOWS_O2_ORIGINAL_HTTP_V1.zip"
    raw = original_body(p.DATA, archive_path)
    corrupt = raw[:-1] + bytes([raw[-1] ^ 1])

    def corrupted_archive(ref, name):
        return corrupt if ref == p.DATA and name == archive_path else original_body(ref, name)

    with patch.object(p, "body", side_effect=corrupted_archive):
        reject("same-sized altered original HTTP artifact", lambda: p.original_context(
            "WINDOWS", "O2", p.BASELINE, sources, custody))

    report = {"status": "DEPENDENCY_AND_ORIGINAL_BYTE_CORRUPTIONS_REFUSED",
              "controls": controls, "model_executions": 0, "compiler_executions": 0,
              "excluded_pair_actual_or_negative_model_selections": 0}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
