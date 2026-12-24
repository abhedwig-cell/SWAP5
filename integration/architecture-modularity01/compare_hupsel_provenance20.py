"""Read back the two actual Hupsel five-day build/run archives.

This is a finite same-optimization discriminator, not PERF01 admission.
Archive digests are immutable observed GitHub artifact digests.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path
import zipfile

PINS = {
    'canonical': ('11953dae392a42a2b3e4c68fe5fd729401587c248f4a8d90096b83b54f140146',
                  '9a64ac78e97bdbf9a46cd1b743d58268e3bf113b'),
    'biology': ('87ce57a1406cdd26a8da778455ca0782e1cbe88b920bde9cafd196dce145d990',
                'aff4ed3ef2f8ee83a909fd412f45601bd6288fa8'),
}
RUNS = {'canonical': 51557291321, 'biology': 51552757513}
OUTPUTS = ('state.csv', 'temperature.csv', 'endpoint.csv', 'restart.bin',
           'budget.csv', 'checkpoint.bin')
READER = re.compile(rb'(?m)^! fallow_reader_sha256=([0-9a-f]{64})$')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verified_input(raw, digest):
    matches = list(READER.finditer(raw))
    assert len(matches) == 1 and matches[0].group(1).decode() == digest, 'Reader identity mismatch'
    return READER.sub(b'! fallow_reader_sha256=VERIFIED', raw, count=1)

def read_case(z, opt, source):
    prefix = opt + '-5/'
    build = 'build-' + opt + '/'
    read = lambda n: z.read(prefix+n)
    m = json.loads(read('manifest.json'))
    b = json.loads(z.read(build+'bundle.json'))
    c = json.loads(z.read(build+'column/build-complete.json'))
    assert m['build_candidate'] == c['candidate'] == source
    assert b['optimization'] == opt and b['status'] == c['status'] == 'BUILT'
    assert m['status'] == 'COMPLETE' and m['returncode'] == 0 and m['stop_after'] == 6
    assert m['compiler'] == c['compiler'] and m['flags'][0] == '-'+opt
    assert m['build_input_sha256'] == c['input_sha256']
    assert m['parent_restart_sha256'] is None
    assert set(OUTPUTS) <= m['files'].keys()
    for path, digest in m['files'].items():
        assert sha(read(path)) == digest, path
    assert sha(read('input.nml')) == m['input_sha256']
    assert sha(read('input.swp')) == m['swp_sha256']
    for path, digest in b['executable_sha256'].items():
        rel = Path(path).parts[-2:]
        assert sha(z.read(build+'/'.join(rel))) == digest, path
    assert m['executable_sha256'] == c['executable_sha256'] == b['executable_sha256'][b['exe']]
    reader = b['executable_sha256'][b['fallow_reader']]
    data = verified_input(read('input.nml'), reader)
    rows = list(csv.DictReader(io.StringIO(read('budget.csv').decode())))
    assert len(rows) == 6 and float(rows[0]['t0_day']) == 0 and float(rows[-1]['t1_day']) == 5
    assert all(math.isfinite(float(v)) for row in rows for v in row.values())
    w = max(abs(float(r['water_residual_cm'])) for r in rows)
    s = max(abs(float(r['solute_residual_mg_cm2'])) for r in rows)
    assert w < 1e-10 and s < 1e-10
    return {'normalized_input': data, 'swp': read('input.swp'), 'manifest': m,
            'outputs': {n: read(n) for n in OUTPUTS},
            'reader': reader, 'water':w, 'solute':s,
            'substeps':[int(r['accepted_substeps']) for r in rows]}

def verify_pairs(a,b):
    assert a['normalized_input'] == b['normalized_input'], 'Model input bytes differ'
    assert a['swp'] == b['swp'], 'Original SWP differs'
    assert a['manifest']['compiler'] == b['manifest']['compiler']
    flags=lambda m:[f for f in m['flags'] if not f.startswith(('-I','-J'))]
    assert flags(a['manifest']) == flags(b['manifest'])
    exact = {n:a['outputs'][n] == b['outputs'][n] for n in OUTPUTS}
    assert all(exact.values()), exact
    return exact

def refused(fn):
    try:
        fn()
    except AssertionError:
        return True
    raise AssertionError('Negative control was accepted')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--canonical',type=Path,required=True)
    parser.add_argument('--biology',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    cases={}
    for role,(digest,source) in PINS.items():
        path=getattr(args,role)
        assert sha(path.read_bytes())==digest, 'Wrong GitHub artifact bytes'
        with zipfile.ZipFile(path) as z:
            assert len(z.namelist()) == len(set(z.namelist())), 'Duplicate ZIP member'
            cases[role]={opt:read_case(z,opt,source) for opt in ('O0','O2')}
    result={'status':'BOUNDED_HUPSEL_SAME_OPTIMIZATION_READBACK_PASS',
            'qualification':'five days only; not historical or cross-optimization admission',
            'archive_sha256':{k:v[0] for k,v in PINS.items()},'runs':RUNS,
            'cases':{},'negative_controls':{}}
    for opt in ('O0','O2'):
        a,b=cases['canonical'][opt],cases['biology'][opt]
        exact=verify_pairs(a,b)
        ap,bp=a['manifest']['build_input_sha256'],b['manifest']['build_input_sha256']
        result['cases'][opt]={'same_optimization_exact':exact,'canonical_reader':a['reader'],
            'biology_reader':b['reader'],'canonical_water_residual_cm':a['water'],
            'canonical_solute_residual_mg_cm2':a['solute'],'biology_water_residual_cm':b['water'],
            'biology_solute_residual_mg_cm2':b['solute'],'substeps':a['substeps'],
            'differing_build_inputs':sorted(p for p in set(ap)|set(bp) if ap.get(p)!=bp.get(p))}
        result['negative_controls'][opt] = {
            'foreign_reader_refused':refused(lambda:verified_input(b'! fallow_reader_sha256='+a['reader'].encode(), b['reader'])),
            'changed_model_input_refused':refused(lambda:verify_pairs(a,{**b,'normalized_input':b['normalized_input']+b'\n'})),
            'changed_state_refused':refused(lambda:verify_pairs(a,{**b,'outputs':{**b['outputs'],'state.csv':b['outputs']['state.csv']+b'\n'}})),
        }
    a,b=cases['canonical']['O0'],cases['canonical']['O2']
    result['canonical_cross_optimization_exact']={n:a['outputs'][n]==b['outputs'][n] for n in OUTPUTS}
    assert not all(result['canonical_cross_optimization_exact'].values())
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])

if __name__=='__main__':
    main()
