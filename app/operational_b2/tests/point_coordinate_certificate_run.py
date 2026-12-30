"""Paired native FULL certificates; repeat CURRENT targets, retain all receipts."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    parser.add_argument('--reference-ref', default='82a82e733c5380a0b80bdd7d1556d95c1246fb5f')
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=True)
    here = Path(__file__).resolve().parent
    repo = here.parents[2]
    harness = here/'ground_one_newton_run.py'
    text = harness.read_text()
    anchor = " root=load('root_patch',frozen/'patch.py');wet=load('wet_patch',frozen/'phase_callback_patch.py');ground=load('ground_patch',frozen/'ground_callback_patch.py')\n"
    assert text.count(anchor) == 1
    text = text.replace(anchor,
                        " if POINT_REFERENCE:(frozen/'ground_callback_patch.py').write_bytes(OLD_GENERATOR)\n"+anchor)
    old = subprocess.check_output(
        ['git', 'show', args.reference_ref+':app/operational_b2/ground_callback_patch.py'], cwd=repo)
    report = dict(scope='NATIVE_COMPONENT_NOT_CHRONOLOGICAL_OR_POPULATION_GO',
                  reference_ref=args.reference_ref,
                  harness_sha256=sha(harness),
                  reference_generator_sha256=hashlib.sha256(old).hexdigest(),
                  candidate_generator_sha256=sha(here.parent/'ground_callback_patch.py'), runs=[])
    for opt in ['O0', 'O2']:
        for variant in ['reference', 'candidate']:
            namespace = dict(__file__=str(harness), __name__='point_certificate_component',
                             POINT_REFERENCE=variant == 'reference', OLD_GENERATOR=old)
            exec(compile(text, str(harness), 'exec'), namespace)
            directory = out/(opt+'-'+variant)
            namespace['run'](directory, opt, numerical=True)
            receipt = directory/'receipt.json'
            data = json.loads(receipt.read_text())
            report['runs'].append(dict(opt=opt, variant=variant, returncode=data['returncode'],
                                       physical_sha256=sha(directory/'physical.dat'),
                                       receipt_sha256=sha(receipt)))
        assert report['runs'][-1]['physical_sha256'] == report['runs'][-2]['physical_sha256']
        left = json.loads((out/(opt+'-reference')/'receipt.json').read_text())['source_sha256']
        right = json.loads((out/(opt+'-candidate')/'receipt.json').read_text())['source_sha256']
        assert left.keys() == right.keys()
        changed = sorted(name for name in left if left[name] != right[name])
        assert set(changed) <= {'ground_callback_patch.py', 'mod_b2_shared_surface_energy.f90'}
        report['runs'][-1]['changed_sources'] = changed
        (out/'CHECKS.json').write_text(json.dumps(report, indent=2)+'\n')
    report['status'] = 'PASS_O0_O2_PHYSICAL_WORD_PARITY'
    (out/'CHECKS.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
