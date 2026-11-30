"""Explicit ordered original TSPACK numerical corrections; no curve substitution."""
from pathlib import Path
import hashlib,importlib.util,json
ROOT=Path(__file__).resolve().parents[2]
POLICY='original-tspack-optional-and-workspace-corrected-v1'
PATCHES=('NOMACRO-TSPACK-OPTIONAL-COSH-01','NOMACRO-TSPACK-WORKSPACE-01')


def identity():
    sha=lambda p:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    result=dict(policy=POLICY,generator_sha256=sha(Path(__file__)),ordered_patches=[])
    for name in PATCHES:
        root=ROOT/'reference/swap-4.3.1/patches'/name
        result['ordered_patches'].append(dict(audit_id=name,source_sha256=sha(root/'source.py'),manifest_sha256=sha(root/'manifest.json')))
    return result


def source(original):
    result=original
    for name in PATCHES:
        path=ROOT/'reference/swap-4.3.1/patches'/name/'source.py'
        spec=importlib.util.spec_from_file_location('explicit_'+name,path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        result=module.source(result)
    return result

# NEVER MERGE actual source identity negative
