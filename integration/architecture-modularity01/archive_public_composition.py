"""Retain actual public-composition output and exact compilation source views."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

R = Path(__file__).resolve().parents[2]
H = lambda body: hashlib.sha256(body).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--build', type=Path, required=True)
    a = p.parse_args()
    build = a.build.resolve()
    report = json.loads((build / 'COMPOSITION.json').read_text())
    assert report['status'] == 'PASS'
    identity = json.loads((build / 'build/BUILD.json').read_text())['identity']
    out = R / 'integration/architecture-modularity01'
    name = 'PUBLIC_COMPOSITION_' + report['optimization'] + '_RAW'
    target = out / (name + '.zip')
    assert not target.exists()
    source_views = {}
    actor = report['source_head']
    kernel = identity['kernel_sources']
    paths = dict(kernel)
    paths['app/hybrid_water/daily_host.py'] = identity['host']
    paths['app/hybrid_water/donor_adapter.f90'] = identity['adapter']
    paths['app/hybrid_water/main.f90'] = identity['driver']
    members = {}
    with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED) as z:
        for path in sorted(build.rglob('*')):
            if not path.is_file():
                continue
            member = 'raw/' + path.relative_to(build).as_posix()
            body = path.read_bytes()
            members[member] = H(body)
            z.writestr(member, body)
        for path, digest in paths.items():
            raw = subprocess.check_output(['git', 'show', actor + ':' + path], cwd=R)
            views = [('raw_git', raw), ('LF_to_CRLF', raw.replace(b'\n', b'\r\n'))]
            view, body = next((view, body) for view, body in views if H(body) == digest)
            member = 'exact-compiled-source/' + path
            z.writestr(member, body)
            members[member] = H(body)
            source_views[path] = {'sha256': digest, 'view': view, 'retained_ref': actor,
                'git_blob': subprocess.check_output(['git', 'rev-parse', actor + ':' + path], cwd=R).decode().strip()}
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert all(H(z.read(member)) == digest for member, digest in members.items())
    rows = [json.loads(line) for line in (build / 'direct/daily.jsonl').read_text().splitlines()]
    provider = build.parent / 'arch-mod01-original-input-cache'
    provenance = json.loads((provider / 'PROVENANCE.json').read_text())
    receipt = {'archive': target.name, 'bytes': target.stat().st_size, 'sha256': H(target.read_bytes()),
        'all_member_CRC_and_SHA256_readbacks': True, 'result': report,
        'actual_total_drainage_outward_cm': sum(row['drainage_outward_cm'] for row in rows),
        'accepted_tillage_density_witnesses': {str(row['day']): row['active_tillage_memory'] for row in rows
            if row['day'] in (1, 5, 9, 15, 20, 25, 30, 35)},
        'compiled_source_views': source_views,
        'immutable_provider_recovery': provenance,
        'provider_reused_after_actual_current_toolchain_validation': True,
        'new_production_physics_or_solver_tolerance_change': False,
        'public_donor_typed_solver_unification_claim': False}
    (out / (name + '.json')).write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(target.name, target.stat().st_size, receipt['sha256'], flush=True)


if __name__ == '__main__':
    main()
