"""Preserve every actual original-provider bridge actor, including failed ones."""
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
    p.add_argument('--name', required=True)
    p.add_argument('--base-archive', type=Path)
    a = p.parse_args()
    build = a.build.resolve()
    output = R / 'integration/architecture-modularity01' / (a.name + '.zip')
    assert not output.exists()
    manifest = {'build': str(build), 'members': {}, 'source_views': [],
                'scientific_admission_or_original_donor_unification_claim': False}
    base, base_members = None, {}
    if a.base_archive:
        path = a.base_archive.resolve()
        relative = path.relative_to(R).as_posix()
        head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip()
        assert subprocess.check_output(['git', 'show', head + ':' + relative], cwd=R) == path.read_bytes()
        base = zipfile.ZipFile(path)
        assert base.testzip() is None
        old = json.loads(base.read('MANIFEST.json'))
        assert not old.get('central_base'), 'Only a complete retained base is allowed'
        base_members = old['members']
        manifest['central_base'] = dict(retained_ref=head, path=relative, sha256=H(path.read_bytes()),
            git_blob=subprocess.check_output(['git','rev-parse',head+':'+relative],cwd=R).decode().strip())
        manifest['inherited_members'] = {}
    with zipfile.ZipFile(output, 'x', zipfile.ZIP_DEFLATED) as z:
        def add(name, body):
            if name in manifest['members']:
                assert manifest['members'][name] == H(body)
                return
            manifest['members'][name] = H(body)
            if base_members.get(name) == H(body):
                assert base.read(name) == body
                manifest['inherited_members'][name] = H(body)
                return
            z.writestr(name, body)

        for path in sorted(build.rglob('*')):
            if path.is_file():
                add('raw/' + path.relative_to(build).as_posix(), path.read_bytes())
        for record_path in sorted(build.rglob('ORIGINAL_TYPED_CLOSURE.json')):
            record = json.loads(record_path.read_text())
            actor = record['source_head']
            for row in record['events']:
                raw = subprocess.check_output(['git', 'show', actor + ':' + row['source']], cwd=R)
                view, body = next((view, body) for view, body in [('raw_git', raw), ('LF_to_CRLF', raw.replace(b'\n', b'\r\n'))]
                                  if H(body) == row['source_sha256'])
                member = 'exact-compiled-source/' + actor + '/' + row['source']
                add(member, body)
                manifest['source_views'].append(dict(member=member, retained_ref=actor, path=row['source'],
                    sha256=H(body), recipe=view,
                    git_blob=subprocess.check_output(['git', 'rev-parse', actor + ':' + row['source']], cwd=R).decode().strip()))
        for trial_path in sorted(build.rglob('TRIAL.json')):
            trial = json.loads(trial_path.read_text())
            actor = trial['source_head']
            for path, digest in trial.get('additional_repository_sources', {}).items():
                path = path.replace('\\', '/')
                raw = subprocess.check_output(['git', 'show', actor + ':' + path], cwd=R)
                view, body = next((view, body) for view, body in [('raw_git',raw),('LF_to_CRLF',raw.replace(b'\n',b'\r\n'))] if H(body)==digest)
                member = 'exact-adapter-source/' + actor + '/' + path
                add(member, body)
                manifest['source_views'].append(dict(member=member, retained_ref=actor,path=path,sha256=digest,recipe=view,
                    role='compiled original adapter, physical owner or actual derivation recipe; generated candidate bytes retained in raw actor',
                    git_blob=subprocess.check_output(['git','rev-parse',actor+':'+path],cwd=R).decode().strip()))
        for rejection_path in sorted(build.rglob('REJECTION06.json')):
            rejection=json.loads(rejection_path.read_text());actor=rejection['source_head']
            expected=dict(rejection.get('candidate_sources',{}))
            if rejection.get('candidate_HeadCalc_sha256'):
                expected['src/legacy/b1_10_port/headcalc.f90']=rejection['candidate_HeadCalc_sha256']
            for path,digest in expected.items():
                raw=subprocess.check_output(['git','show',actor+':'+path],cwd=R)
                view,body=next((v,b) for v,b in [('raw_git',raw),('LF_to_CRLF',raw.replace(b'\n',b'\r\n'))] if H(b)==digest)
                member='exact-rejection-source/'+actor+'/'+path;add(member,body)
                manifest['source_views'].append(dict(member=member,retained_ref=actor,path=path,sha256=digest,recipe=view))
            path='integration/architecture-modularity01/probe_original_rejection06.py'
            raw=subprocess.check_output(['git','show',actor+':'+path],cwd=R)
            add('exact-rejection-recipe/'+actor+'/'+path,raw)
        for public_path in sorted(build.rglob('PUBLIC_TYPED.json')):
            public=json.loads(public_path.read_text());actor=public['source_head']
            meta_path=public_path.parent/'bundle/BUILD.json'
            expected={}
            if meta_path.exists():
                expected=json.loads(meta_path.read_text())['identity']['original_typed_interface']['sources']
            for path in ('app/hybrid_water/daily_host.py','app/hybrid_water/daily_coupling.py',
                         'app/hybrid_water/original_typed_build.py','app/hybrid_water/original_trial_receipt.f90',
                         'app/hybrid_water/original_trial_receipt_build.py','app/hybrid_water/hybrid_step_budget.f90'):
                raw=subprocess.check_output(['git','show',actor+':'+path],cwd=R)
                choices=[('raw_git',raw),('LF_to_CRLF',raw.replace(b'\n',b'\r\n'))]
                view,body=next((v,b) for v,b in choices if path not in expected or H(b)==expected[path])
                member='normal-builder-source/'+actor+'/'+path;add(member,body)
                manifest['source_views'].append(dict(member=member,retained_ref=actor,path=path,sha256=H(body),recipe=view,
                    role='actual normal builder/validator or unchanged physical owner at recorded actor; failure roles stay failures'))
        z.writestr('MANIFEST.json', json.dumps(manifest, indent=2) + '\n')
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None
        assert all(H((base if name in manifest.get('inherited_members', {}) else z).read(name)) == digest
                   for name, digest in manifest['members'].items())
    if base is not None:
        base.close()
    summary = {'archive': output.name, 'bytes': output.stat().st_size, 'sha256': H(output.read_bytes()),
               'all_member_CRC_and_SHA256_readbacks': True,
               'source_view_records': len(manifest['source_views']),
               'raw_model_scientific_roles': {str(p.relative_to(build)): json.loads(p.read_text())['status']
                   for pattern in ('TRIAL.json','PUBLIC_TYPED.json','REJECTION06.json') for p in build.rglob(pattern)},
               'original_provider_dependency': 'PUBLIC_COMPOSITION_O0_RAW.json immutable_provider_recovery; exact retained original source/module/object provider',
               'old_source_or_failed_native_actors_relabelled': False}
    if a.base_archive:
        summary.update(central_base=manifest['central_base'],
            unchanged_members_stored_only_in_base=len(manifest['inherited_members']))
    output.with_suffix('.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(output.name, summary['bytes'], summary['sha256'], flush=True)


if __name__ == '__main__':
    main()
