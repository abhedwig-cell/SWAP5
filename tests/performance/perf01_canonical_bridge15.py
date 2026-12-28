"""Preserve PERF01's historical Reference evidence at its exact owning tree."""
import argparse
import csv
import math
import re
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
CANONICAL = '2478f7a770519604740b775ba6b7552ca31294d7'
HISTORICAL = '5b03f3587d983606f854596b84edc767ea853b5b'
HISTORICAL_TREE = '0904e76db4f778b6a8031d9aeffba47f00da6e9c'
STATUS = 'integration/dataqual12/STATUS.json'
CAPSULE = 'integration/dataqual12/EVIDENCE.tar.xz'
PERF_INPUTS = {
    'src/legacy/b1_10_port/headcalc.f90',
    'src/runtime/mod_fmr_serialized_reference_backend.f90',
    'integration/performance/authority.py',
    'integration/audits/verify_dataqual12_current.py',
    STATUS, CAPSULE,
}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def content(rev, path):
    return git('show', rev + ':' + path)


def literal_tree(rev):
    raw = git('ls-tree', '-r', '-z', rev)
    return dict((path.decode(), entry.decode()) for entry, path in
                (row.split(b'\t', 1) for row in raw.split(b'\0') if row))


def inputs():
    status = json.loads(content(HISTORICAL, STATUS))
    data = content(HISTORICAL, CAPSULE)
    digest = hashlib.sha256(data).hexdigest()
    assert digest == status['evidence_sha256']
    compiled = set()
    original_inputs = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:xz') as archive:
        for role in ('O0-5', 'O2-5', 'O2-30', 'O2-restart30', 'O2-120', 'O2-full120', 'O0-120'):
            manifest = archive.extractfile(f'model/{role}/manifest.json')
            record = json.load(manifest)
            assert record['status'] == 'COMPLETE' and record['returncode'] == 0
            for path, digest_before in record['build_input_sha256'].items():
                observed = original_inputs.get(path)
                if observed is None:
                    observed = hashlib.sha256(content(HISTORICAL, path)).hexdigest()
                    original_inputs[path] = observed
                assert observed == digest_before, path
                compiled.add(path)
    assert len(compiled) == 199
    return compiled | set(status['source_files']) | PERF_INPUTS, digest


# Separate independent builder successor. Original historical owner remains
# mandatory; no source or output parity inferred from the source guard alone.
MOD27_ACTOR = 'a7d8cb0c11f42004ba5c7b95abd1128b60f10c8a'
MOD27_BUILD_ACTOR = '9a64ac78e97bdbf9a46cd1b743d58268e3bf113b'
MOD27_EVIDENCE = 'tests/performance/PERF01_MOD27_EVIDENCE.tar.xz'
MOD27_DRIFT = {'tools/solute/build_project.py'}
CRLF_BUILD_EVIDENCE = {
    'integration/audits/evidence/SWAP431_B111_AUTHORITY.tar.gz.b64':
        'd28c2def250392ff62c37c20eae5c3bffca03870915baf88b4816a0084bc17dc',
    'integration/audits/evidence/SWAP431_TTUTIL_AUTHORITY.zip.b64':
        '4221b5bf89bc979673e88229858f6820e0c8d196083a68d56068c46e61b2d98b',
}
ENDPOINTS = ('state.csv','temperature.csv','endpoint.csv','restart.bin')
OUTPUTS = ENDPOINTS + ('budget.csv','checkpoint.bin')
READER_FIELD = re.compile(rb'(?m)^! fallow_reader_sha256=([0-9a-f]{64})$')
H = lambda body: hashlib.sha256(body).hexdigest()

# GNU15/O2's actual prepared evaporation series differs from GNU13's
# exact historical input at two literal lines. Record the observed bytes;
# never silently normalize these forcing values or imply identical input.
CURRENT15_O2_INPUT_DRIFT = {
    'soil_evaporation_cm_day': ('9b894a1a4bcf893ac20bf6d84346a62994599e4b42e73142522f70790a65c913',
                               '9f7c9790e1d7df3556253c6f9b13a2b650fd64e65752ffcb977bab8cb877d707'),
    'evaporation_cm_day': ('2e3fdeb4801fdeb98f368f0c3348a954c548883cc56360d471a707e7912db8b7',
                          'd706cf2cef8fea349c080ba826d14da9742dddfbe2c6b4ea11604182a9dabd6d'),
}

def current15_input_disposition(historical_input,current_input,opt):
    assert len(READER_FIELD.findall(historical_input))==len(READER_FIELD.findall(current_input))==1
    old=READER_FIELD.sub(b'',historical_input).splitlines(keepends=True)
    new=READER_FIELD.sub(b'',current_input).splitlines(keepends=True)
    assert len(old)==len(new)
    changes={}
    for a,b in zip(old,new):
        if a==b:continue
        name=a.split(b'=',1)[0].decode()
        assert name==b.split(b'=',1)[0].decode() and name not in changes
        changes[name]=(H(a),H(b))
    assert changes == ({} if opt=='O0' else CURRENT15_O2_INPUT_DRIFT),changes
    return changes

def verified_run(receipt, directory, source, opt, day, compiler):
    manifest = json.loads(receipt.read(directory + '/manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['returncode'] == 0
    assert manifest['build_candidate'] == source and manifest['flags'][0] == '-' + opt
    assert manifest['compiler'] == compiler
    files = {name: receipt.read(directory + '/' + name) for name in manifest['files']}
    assert all(H(body) == manifest['files'][name] for name, body in files.items())
    assert manifest['input_sha256'] == manifest['files']['input.nml']
    assert manifest['swp_sha256'] == manifest['files']['input.swp']
    rows = list(csv.DictReader(io.StringIO(files['budget.csv'].decode())))
    assert rows and float(rows[-1]['t1_day']) == day
    if day == 120 and manifest['parent_restart_sha256'] is None:
        assert len(rows) == 121
    assert all(math.isfinite(float(value)) for row in rows for value in row.values())
    assert max(abs(float(row['water_residual_cm'])) for row in rows) < 1e-10
    assert max(abs(float(row['solute_residual_mg_cm2'])) for row in rows) < 1e-10
    return manifest, files

def verify_mod27_candidate(live, candidate, drift):
    assert set(drift) == MOD27_DRIFT, ('Current candidate changes retained PERF01 inputs', sorted(drift))
    tested = literal_tree(MOD27_ACTOR)
    prefixes = ('src/', 'app/', 'tools/solute/', 'reference/swap-4.3.1/projects/')
    assert {p:v for p,v in candidate.items() if p.startswith(prefixes)} == {
        p:v for p,v in tested.items() if p.startswith(prefixes)}
    git('merge-base','--is-ancestor',MOD27_ACTOR,live)
    seen = {}
    def check_build_inputs(manifest):
        for path, digest in manifest['build_input_sha256'].items():
            if path not in seen:
                raw = content(MOD27_ACTOR,path)
                assert candidate[path] == tested[path], ('Build input source drift',path)
                if path in CRLF_BUILD_EVIDENCE:
                    # Only these exact immutable legacy archives have the
                    # explicit CRLF checkout contract; do not normalize others.
                    assert H(raw) == CRLF_BUILD_EVIDENCE[path]
                    attrs=git('check-attr','--cached','text','eol','--',path).decode().splitlines()
                    assert attrs == [path+': text: set',path+': eol: crlf'],attrs
                    filtered=git('cat-file','--filters',MOD27_ACTOR+':'+path)
                    assert filtered==raw.replace(b'\n',b'\r\n')
                    assert (ROOT/path).read_bytes()==filtered
                    raw=filtered
                seen[path] = H(raw)
            assert seen[path] == digest, path
    def normalized(raw):
        assert len(READER_FIELD.findall(raw)) == 1
        return READER_FIELD.sub(b'',raw)
    full_historical, full_current, input_drift = {}, {}, {}
    archive = tarfile.open(fileobj=io.BytesIO(content(HISTORICAL,CAPSULE)),mode='r:xz')
    with archive, tarfile.open(fileobj=io.BytesIO(content(live,MOD27_EVIDENCE)),mode='r:xz') as package:
        index = json.load(package.extractfile('INDEX.json'))
        assert set(index) == {f'{role}-{opt}' for role in ('historical-compiler','current15') for opt in ('O0','O2')}
        entries={'INDEX.json'}
        for name, metadata in index.items():
            for path,digest in metadata['files'].items():
                entry=name+'/'+path
                assert H(package.extractfile(entry).read())==digest,entry
                entries.add(entry)
        assert len(package.getnames())==len(entries) and set(package.getnames())==entries
        class Receipt:
            def __init__(self,name): self.name=name
            def read(self,path):
                assert path in index[self.name]['files']
                return package.extractfile(self.name+'/'+path).read()
        for opt in ('O0','O2'):
            def receipt(role):
                return Receipt(f'{role}-{opt}')
            historical_role='O0-120' if opt=='O0' else 'O2-full120'
            prefix='model/'+historical_role+'/'
            old_manifest=json.load(archive.extractfile(prefix+'manifest.json'))
            historical=receipt('historical-compiler')
            result=json.loads(historical.read('RESULT.json'))
            assert result['status']=='ACTUAL_INDEPENDENT_HISTORICAL_COMPILER_120_AND_COLD_PASS'
            assert result['source']==MOD27_ACTOR and result['optimization']==opt
            assert result['compiler']==old_manifest['compiler'] and '13.3.0' in result['compiler']
            roles={'five':5,'full120':120,'direct30':30,'restart30':30,'restart120':120}
            runs={role:verified_run(historical,role,MOD27_ACTOR,opt,day,result['compiler']) for role,day in roles.items()}
            full, data=runs['full120']
            check_build_inputs(full)
            b=json.loads(historical.read('build/bundle.json'))
            assert b['status']=='BUILT' and b['optimization']==opt
            reader=b['executable_sha256'][b['fallow_reader']].encode()
            for role,(manifest,files) in runs.items():
                assert manifest['build_input_sha256']==full['build_input_sha256']
                for field in ('input_sha256','swp_sha256','executable_sha256'):
                    assert manifest[field]==full[field],(opt,role,field)
                assert READER_FIELD.findall(files['input.nml'])==[reader]
                parent={'restart30':'five','restart120':'restart30'}.get(role)
                assert manifest['parent_restart_sha256']==(runs[parent][0]['files']['restart.bin'] if parent else None)
            for name in ENDPOINTS:
                assert data[name]==archive.extractfile(prefix+name).read(),(opt,name)
                assert runs['direct30'][1][name]==runs['restart30'][1][name],(opt,name)
                assert data[name]==runs['restart120'][1][name],(opt,name)
            assert data['input.swp']==archive.extractfile(prefix+'input.swp').read()
            assert normalized(data['input.nml'])==normalized(archive.extractfile(prefix+'input.nml').read())
            full_historical[opt]={name:H(data[name]) for name in OUTPUTS}
            current=receipt('current15')
            current_result=json.loads(current.read('RESULT.json'))
            assert current_result['status']=='ACTUAL_MATCHED_OPT_120_DAY_EXACT_PRESERVATION_PASS_NOT_PERF01_PARITY'
            compiler=current_result['cases']['baseline']['compiler']
            assert '15.2.0' in compiler
            m,raw=verified_run(current,'baseline-run',MOD27_BUILD_ACTOR,opt,120,compiler)
            check_build_inputs(m)
            assert m['parent_restart_sha256'] is None
            assert raw['input.swp']==data['input.swp']
            assert READER_FIELD.findall(raw['input.nml'])==[current_result['cases']['baseline']['reader_sha256'].encode()]
            input_drift[opt]=current15_input_disposition(data['input.nml'],raw['input.nml'],opt)
            full_current[opt]={name:H(raw[name]) for name in OUTPUTS}
        assert full_historical['O0']==full_historical['O2']
        # Known actual GNU15 discrepancy is preserved, not reclassified or
        # converted to historical cross-optimization equality.
        assert full_current['O0']!=full_current['O2']
    assert len(seen)==242, ('Unexpected verified build input count',len(seen))
    return dict(raw_receipts=index,historical_compiler_cross_opt_exact=True,
                current15_cross_opt_exact=False,historical_outputs=full_historical,
                current15_outputs=full_current,current15_input_drift=input_drift,
                source_inputs_verified=len(seen))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--historical-worktree', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir()
    history = args.historical_worktree.resolve()
    observed = subprocess.check_output(['git', 'rev-parse', 'HEAD', 'HEAD^{tree}'],
                                       cwd=history, text=True).splitlines()
    assert observed == [HISTORICAL, HISTORICAL_TREE]
    git('merge-base', '--is-ancestor', HISTORICAL, CANONICAL)
    live = git('rev-parse', 'HEAD').decode().strip()
    git('merge-base', '--is-ancestor', CANONICAL, live)
    assert not git('status', '--porcelain')
    # Bind the original live predecessor invocation at its exact source, then
    # independently authenticate the current finite successor.
    authority = history / 'integration/performance/authority.py'
    for label, options in (('authority', ()), ('self-test', ('--self-test',))):
        with (args.output / (label + '.stdout')).open('wb') as stdout, (
                args.output / (label + '.stderr')).open('wb') as stderr:
            process = subprocess.run([sys.executable, '-B', authority, *options],
                                     cwd=history, stdout=stdout, stderr=stderr)
        if process.returncode:
            print((args.output / (label + '.stderr')).read_text(errors='replace')[-6000:],
                  file=sys.stderr)
            process.check_returncode()
    historical = json.loads((args.output / 'authority.stdout').read_bytes())
    assert historical['new_original_projects_executed'] == 1
    assert historical['longest_new_project_days'] == 120
    assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=history)

    paths, archive = inputs()
    baseline, candidate = literal_tree(CANONICAL), literal_tree(live)
    assert paths <= baseline.keys() and paths <= candidate.keys()
    drift = sorted(path for path in paths if baseline[path] != candidate[path])
    successor = verify_mod27_candidate(live, candidate, drift) if drift else None
    subprocess.run([sys.executable, '-B',
                    ROOT / 'integration/architecture-modularity01/verify_scope.py',
                    '--output', args.output / 'CURRENT_SOURCE.json'], cwd=ROOT, check=True)
    proof = json.loads((args.output / 'CURRENT_SOURCE.json').read_bytes())
    assert proof['actual_head'] == live
    result = dict(status=('HISTORICAL_PERF01_AND_INDEPENDENT_BUILDER27_PASS' if successor else
                          'HISTORICAL_PERF01_AND_LITERAL_CURRENT_DEPS_PASS'),
                  historical_commit=HISTORICAL, historical_tree=HISTORICAL_TREE,
                  historical_capsule_sha256=archive, canonical=CANONICAL,
                  current_commit=live, current_tree=proof['actual_tree'],
                  literal_dependency_entries={path: candidate[path] for path in sorted(paths)},
                  current_native_model_executed=False, independent_builder27_evidence=successor)
    (args.output / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(result['status'])


if __name__ == '__main__':
    main()
