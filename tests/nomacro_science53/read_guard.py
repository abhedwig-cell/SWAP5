"""Independent exact-state read of the bounded local root repair composition."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import subprocess
import zipfile
from read_retained import observe

ROOT = Path(__file__).resolve().parents[2]
DATA = 'c0f30894039e5cb0f6d4a36bddd25001faac4aa7'
PATH = 'integration/nomacro-science53/RAW/SCIENCE53_ROOT_REVALIDATION_RAW_V1.zip'
PIN = 'bc7445090a23063a3e7b5aa43b4c154087d0e189b88514b6e274b3a32144b517'
H = lambda b:hashlib.sha256(b).hexdigest()


def restored(images):
    origin = images['accepted-origin.bin']
    assert images['guard-restored.bin'] == origin
    assert images['unsupported-policy-after.bin'] == origin
    assert images['dirty-guard-before.bin'] == images['dirty-guard-after.bin']
    assert images['clean-direct-origin.bin'] == origin
    assert images['guard-retry.bin'] == images['clean-direct-result.bin']
    assert images['guard-retry.bin'] != origin


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    raw = subprocess.check_output(['git', 'show', DATA+':'+PATH], cwd=ROOT)
    assert H(raw) == PIN
    results = []
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        manifest = json.loads(z.read('MANIFEST.json'))['files']
        def read(name):
            pin = manifest[name]
            body = z.read(pin['member'])
            assert len(body) == pin['bytes'] and H(body) == pin['sha256']
            return body
        for name in manifest:
            read(name)
        for opt in ['O0','O2']:
            prefix = f'science53-root-revalidation-{opt}-v1/'
            images = {name.removeprefix(prefix+'case/'):read(name) for name in manifest
                      if name.startswith(prefix+'case/') and name.endswith('.bin')}
            diagnostic = observe({name:images[name] for name in ['accepted-origin.bin',
                'dirty-trial.bin','original-refusal.bin','caller-restored.bin','root-revalidated.bin']})
            restored(images)
            refused = 0
            for name in ['guard-restored.bin','clean-direct-result.bin']:
                damaged = bytearray(images[name]); damaged[8] ^= 1
                try:
                    restored({**images,name:bytes(damaged)})
                except AssertionError:
                    refused += 1
                else:
                    raise AssertionError('False repaired state or direct retry admitted')
            build = json.loads(read(prefix+'BUILD.json'))
            producer = json.loads(read(prefix+'RESULT.json'))
            assert build['actual_binary_source'] == producer['actual_binary_source']
            assert len(build['executions']) == 4
            assert all(e['exit_code']==0 for e in build['executions'])
            assert build['guard_selected'] and build['observer_complete_inverse']
            module = read('methods/app/soil_energy53/root_revalidation.f90')
            assert H(module) == build['root_guard_sha256']
            compiled_module = subprocess.check_output(['git','show',
                build['actual_binary_source']+':app/soil_energy53/root_revalidation.f90'],cwd=ROOT)
            assert compiled_module == module.replace(b'\r\n',b'\n')
            assert read(prefix+'case/actual-refusal.txt').split()[0:2] == [b'T',b'2']
            results.append(dict(headcalc_optimization=opt,
                actual_binary_source=build['actual_binary_source'],
                actual_observed_head_source=build['inherited_observed_head']['actual_source'],
                actual_refusal=diagnostic, root_guard_observed_image_exact=True,
                clean_direct_retry_exact=True, inert_negative_controls=2,
                falsified_claims_rejected=refused,
                accepted_local_HeadCalc_results=2, accepted_model_intervals=0,
                compiler_executions=3, component_processes=1))
    report = dict(status='INDEPENDENT_LOCAL_ORIGINAL_FEDDES_ROOT_REPAIR_AND_CLEAN_DIRECT_RETRY_PASS_O0_O2',
        actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
        data_commit=DATA, path=PATH, sha256=PIN, contexts=results,
        local_bounded_root_revalidation_qualified=True,
        native_four_context_qualification=False, production_default_integrated=False,
        whole_private_rollback_qualified=False, historical_scientific_equivalence='NOT_QUALIFIED',
        compiler_executions=0, model_executions=0, excluded_pair_actual_selections=0)
    a.output.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['status'], 'fresh-reader-only, replay=0')


if __name__ == '__main__':
    main()
