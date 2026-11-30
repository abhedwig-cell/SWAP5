"""Independent immutable Ubuntu artifact reader; no compiler or model execution."""
import argparse
from contextlib import ExitStack
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import zipfile
from analytical_hydraulic_archives import Archive
from explicit_bottom9_archive_science import ReadView
from frost_boundary_git_archive import GitArchiveSource
from historical_tspack_archive_science import R, M, SHA, observe

PRODUCER = 'a876490545d53709dc3c995d353436515f99f051'
ARTIFACTS = {
    'O0': '4726aad53e54af59057fe250739330ecf4c876f1ca749a654e8a0241af7ed6ef',
    'O2': '0050725f2d489fad08334f9531132ed171b3931ec43e27973bbbc37022c204b4',
}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=R)


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def captured_sources(store, stack):
    expected = {line.split('\t', 1)[1]: line.split('\t', 1)[0].split()[2]
                for line in git('ls-tree', '-r', PRODUCER).decode().splitlines()}
    source = json.loads(store.get('source/RESULT.json'))
    raw = store.get('source/actual-producer-source.zip')
    assert source['producer_head'] == PRODUCER
    assert len(raw) == source['bytes'] and SHA(raw) == source['sha256']
    cap = stack.enter_context(zipfile.ZipFile(io.BytesIO(raw)))
    absent = {name for name, item in source['members'].items() if item.get('checkout') == 'ABSENT'}
    assert all(name.startswith('reference/swap-4.3.1/') for name in absent)
    assert set(cap.namelist()) == set(source['members']) - absent

    def check(name, value, item):
        assert len(value) == item['bytes'] and SHA(value) == item['sha256']
        assert item['git_blob'] == expected[name] == blob(value)

    for name, item in source['members'].items():
        if name in absent:
            assert item == dict(git_blob=expected[name], checkout='ABSENT')
        else:
            check(name, cap.read(name), item)
    ctl = json.loads(store.get('controller-source.json'))
    raw = store.get('controller-source.tar')
    assert ctl['producer_head'] == PRODUCER
    assert len(raw) == ctl['bytes'] and SHA(raw) == ctl['sha256']
    tar = stack.enter_context(tarfile.open(fileobj=io.BytesIO(raw)))
    assert {m.name for m in tar.getmembers()} == set(ctl['members'])
    for name, item in ctl['members'].items():
        check(name, tar.extractfile(name).read(), item)
    workflow = git('show', PRODUCER + ':.github/workflows/nomacro-historical-tspack18-ubuntu.yml')
    assert store.get('actual-workflow.yml') == workflow
    assert store.get('actual-workflow-git-blob.txt').decode().strip() == blob(workflow)
    prepared = json.loads(store.get('provider-PREPARED.json'))
    original = cap.read('reference/swap-4.3.1/source-archives/SWAP.ZIP')
    assert SHA(original) == prepared['source_archives']['SWAP.ZIP'] == '1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    for name, digest in prepared['provider_files'].items():
        if name.startswith('build/'):
            assert SHA(store.get('original-provider-build/' + name[6:])) == digest
    return cap, dict(producer=PRODUCER, exact_Git_source_members=len(cap.namelist()),
                     explicitly_absent_reference_members={name: expected[name] for name in sorted(absent)},
                     exact_controller_members=len(ctl['members']), source_sha256=source['sha256'],
                     controller_sha256=ctl['sha256'], toolchain=prepared['toolchain'])


def audit(revision):
    with ExitStack() as stack:
        retained = GitArchiveSource(R, revision)
        old = GitArchiveSource(R, M, prefix='integration/nomacro-coverage01')
        desc = json.loads((old/'BLOCK_G_FIRST_PCHIP_ALL_ARCHIVE.json').read_text())
        raw = (old/desc['archive']).read_bytes()
        assert len(raw) == desc['bytes'] and SHA(raw) == desc['sha256'] == 'f135d1344975785dabf3c64875a5b501c9ef26001a3293fe8727f8ba5e67744a'
        accepted = stack.enter_context(tarfile.open(fileobj=io.BytesIO(raw)))
        records = []; pairs = {}
        for opt, digest in ARTIFACTS.items():
            store = Archive(retained, 'HISTORICAL_TSPACK_STATE18_FIRST_UBUNTU_' + opt + '_ORIGINAL_V1', stack)
            assert store.record['sha256'] == digest
            # Read every member, including objects, original failures and native state.
            for name in store.names:
                store.get(name)
            cap, identity = captured_sources(store, stack)
            inputs = ReadView(store, 'inputs')
            manifest = json.loads((inputs/'SOURCE.json').read_text())
            for case, files in manifest['actual_inputs'].items():
                for name, item in files.items():
                    value = (inputs/case/name).read_bytes()
                    assert value == accepted.extractfile(item['member']).read()
                    assert SHA(value) == item['sha256']
            contexts = []
            for case in ['soil-tables', 'water-soil-tables']:
                compiled = ReadView(store, 'compiled/' + case + '/bundle')
                meta = json.loads((compiled/'BUILD.json').read_text())
                for name, digest2 in meta['identity']['kernel_sources']:
                    assert SHA(cap.read(name)) == digest2
                for name, digest2 in meta['identity']['donor_generated'].items():
                    assert SHA((compiled/name).read_bytes()) == digest2
                for group in ['donor_objects', 'donor_modules']:
                    for name, digest2 in meta['identity'][group].items():
                        assert SHA(store.get('original-provider-build/swap-obj/' + name)) == digest2
                for name, digest2 in meta['executable_sha256'].items():
                    assert SHA((compiled/('day_' + name)).read_bytes()) == digest2
                rows, result = observe(ReadView(store, 'current/' + case), compiled, inputs/case)
                assert result['actual_scientific_producer'] == PRODUCER and result['optimization'] == opt
                if case in pairs:
                    assert pairs[case] == rows
                else:
                    pairs[case] = rows
                contexts.append(result)
            records.append(dict(optimization=opt, raw_sha256=store.record['sha256'],
                                source=identity, contexts=contexts, all_members_verified=len(store.names)))
        return dict(status='ORIGINAL_UBUNTU_ARTIFACTS_INDEPENDENT_SCIENCE_SOURCE_AND_NATIVE_PASS',
                    actual_archive_reader=revision, actual_scientific_producer=PRODUCER,
                    artifacts=records, primary_days=4384, exact_cold_windows=16,
                    actual_O0_O2_full_scientific_rows_exact=True, compiler_executions=0,
                    model_executions=0, canonical_admission=False,
                    whole_historical_completion='PARTIAL', whole_scientific_equivalence='NOT_QUALIFIED',
                    global_counts='UNKNOWN', RC3_changed=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--revision', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.revision)
    with args.output.open('x', encoding='utf8') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(result['status'], flush=True)
