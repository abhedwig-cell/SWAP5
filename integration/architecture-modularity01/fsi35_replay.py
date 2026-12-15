"""Run the unchanged F-SI35 native matrix after exact successor admission checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import time

R = Path(__file__).resolve().parents[2]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    out = a.output.resolve()
    assert R != out and R not in out.parents
    out.mkdir(parents=True, exist_ok=False)
    proof = runpy.run_path(str(R / 'tests/fci/verify_fsi35_nomacro_source.py'))
    source = proof['verify_source']()
    contract = json.loads((R / proof['CONTRACT']).read_text())
    path = contract['runner']['path']
    # This is the entire original oracle/compile/lineage body, not a rewrite
    # of the old drivers. Only output allocation and retention are changed.
    original = subprocess.check_output(['git', 'show', contract['baseline'] + ':' + path], cwd=R)
    # Anchor the assignment line: the earlier progress message also contains
    # the word POSTIMAGE= and must never become executable source.
    assert original.count(b'\nPOSTIMAGE=') == 1
    body = b'POSTIMAGE=' + original.split(b'\nPOSTIMAGE=', 1)[1]
    replacements = {
        b'BUILD="${RUNNER_TEMP:-/tmp}/fci93-historical-identities-${GITHUB_RUN_ID:-local}-$$"':
            b'BUILD="${SWAP5_FSI35_OUTPUT}/native"',
        b'rm -rf "$BUILD"; mkdir -p "$BUILD"': b'mkdir -p "$BUILD"',
        b'BUILD=$(mktemp -d /tmp/swap5-fci93-fixed-k.XXXXXX)': b'BUILD="${SWAP5_FSI35_OUTPUT}/native-matrix"\nmkdir -p "$BUILD"',
        b'trap \'rm -rf "$BUILD"\' EXIT': b'# Raw native outputs retained for scientific custody.',
    }
    for before, after in replacements.items():
        expected = 2 if before.startswith(b'trap ') else 1
        assert body.count(before) == expected, (before, body.count(before))
        body = body.replace(before, after)
    header = b'#!/usr/bin/env bash\nset -euo pipefail\nROOT="$PWD"\nBASE=d8414c1ba11bee9f061622fd2495f631a57d2383\nfail(){ echo "FCI93_FAIL $*" >&2; exit 93; }\n'
    script = out / 'immutable-native-replay.sh'
    script.write_bytes(header + body)
    subprocess.run(['bash','-n',str(script)],cwd=R,check=True)
    start = time.monotonic()
    q = subprocess.run(['bash', str(script)], cwd=R, capture_output=True, timeout=240,
        env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'SWAP5_FSI35_OUTPUT': str(out),
             'OMP_NUM_THREADS': '1', 'OMP_DYNAMIC': 'false'})
    (out / 'stdout.txt').write_bytes(q.stdout)
    (out / 'stderr.txt').write_bytes(q.stderr)
    result = dict(source_guard=source, source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),
        original_runner_ref=contract['baseline'], original_runner_path=path,
        original_runner_sha256=hashlib.sha256(original).hexdigest(),
        actual_script_sha256=hashlib.sha256(script.read_bytes()).hexdigest(),
        operational_replacements=[dict(before=x.decode(), after=y.decode()) for x,y in replacements.items()],
        native_matrix_oracles_flags_and_acceptance_body_literal=True,
        returncode=q.returncode, seconds=time.monotonic()-start,
        status='PASS' if q.returncode==0 else 'ACTUAL_NATIVE_FAILURE_RETAINED')
    (out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(q.stdout.decode(errors='replace'))
    if q.returncode: print(q.stderr.decode(errors='replace')[-10000:])
    raise SystemExit(q.returncode)


if __name__ == '__main__':
    main()
