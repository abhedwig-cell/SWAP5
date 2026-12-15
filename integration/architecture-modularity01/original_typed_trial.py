"""Experimental original SoilWater call-site bridge to the existing typed service.

This never authenticates the changed donor as the old public build. Its native
binding records the experimental implementation and complete replacement objects.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback

R = Path(__file__).resolve().parents[2]
H = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--base-build', type=Path, required=True)
    p.add_argument('--closure', type=Path, required=True)
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--days', type=int, default=5)
    p.add_argument('--static-image-debug', action='store_true')
    a = p.parse_args()
    base, closure, cache, out = [x.resolve() for x in (a.base_build, a.closure, a.cache, a.output)]
    assert 0 < a.days <= 35
    out.mkdir(parents=True, exist_ok=False)
    source_record = json.loads((closure / 'ORIGINAL_TYPED_CLOSURE.json').read_text())
    assert source_record['status'] == 'EXISTING_TYPED_SERVICE_COMPILES_WITH_REAL_ORIGINAL_MODULES_NO_MODEL_CLAIM'
    build = json.loads((base / 'BUILD.json').read_text())
    identity = build['identity']
    provider = cache / 'provider/build'
    result = {'status': 'PREPARING_EXPERIMENT', 'production_admission_claim': False,
              'old_build_identity_rebound': False, 'old_HEAD_projected': False,
              'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip(),
              'original_base_BUILD_sha256': H(base / 'BUILD.json'),
              'typed_closure_sha256': H(closure / 'ORIGINAL_TYPED_CLOSURE.json'), 'events': []}

    def save():
        (out / 'TRIAL.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')

    def command(cmd, label):
        start = time.monotonic()
        q = subprocess.run(list(map(str, cmd)), cwd=out, capture_output=True, timeout=60)
        result['events'].append(dict(label=label, argv=list(map(str, cmd)), seconds=time.monotonic() - start,
            returncode=q.returncode, stdout=q.stdout.decode(errors='replace'), stderr=q.stderr.decode(errors='replace')))
        save()
        assert q.returncode == 0, (label, result['events'][-1]['stderr'][-2000:])

    save()
    try:
        original = (provider / 'swap-selected/soilwater.f90').read_bytes()
        text = original.decode('cp1252').replace('\r\n', '\n')
        assert len(re.findall(r'(?mi)^module MOD_SoilWater[ \t]*$', text)) == 1
        calls = list(re.finditer(r'(?mi)^([ \t]*)call[ \t]+headcalc[ \t]*(?:\(\))?[ \t]*$', text))
        assert len(calls) == 1
        text = re.sub(r'(?mi)^([ \t]*)call[ \t]+headcalc[ \t]*(?:\(\))?[ \t]*$',
                      r'\1call run_b110_production_task2()', text)
        text = text.replace('module MOD_SoilWater\n', 'module MOD_SoilWater\n  use mod_b110_production_soil_water_task2, only: run_b110_production_task2\n', 1)
        source = out / 'soilwater.f90'
        source.write_text(text, encoding='cp1252', newline='\n')
        result['source_edits'] = ['Import existing typed Task2 service', 'Replace the single original HeadCalc call by that service']
        result['original_soilwater_sha256'] = hashlib.sha256(original).hexdigest()
        result['compiled_soilwater_sha256'] = H(source)
        flags = identity['donor_flags']
        fc = shutil.which('gfortran')
        includes = ['-I' + str(out), '-I' + str(closure), '-I' + str(provider / 'swap-obj'), '-I' + str(provider / 'ttutil-obj')]
        command([fc, *flags, *includes, '-J' + str(out), '-c', source, '-o', out / 'soilwater.o'], 'compile_original_call_site')
        objects = []
        for name, digest in identity['donor_objects'].items():
            obj = provider / 'swap-obj' / name
            assert H(obj) == digest
            if obj.stem.lower() not in ('soilwater', 'headcalc'):
                objects.append(obj)
        for name, digest in identity['donor_generated'].items():
            assert H(base / name) == digest
            obj = base / (Path(name).stem + '.o')
            if obj.stem.lower() != 'headcalc':
                objects.append(obj)
        for row in source_record['events']:
            obj = Path(row['object'])
            assert H(obj) == row['object_sha256']
            assert H(R / row['source']) == row['source_sha256']
            objects.append(obj)
        objects.append(out / 'soilwater.o')
        result['actual_linked_object_sha256'] = {str(obj): H(obj) for obj in objects}
        library = provider / 'ttutil-obj/libttutil.a'
        assert H(library) == identity['ttutil_library']
        exe = out / ('day_donor.exe' if os.name == 'nt' else 'day_donor')
        rsp = out / 'link.rsp'
        debug_link = ['-g', '-Wl,--disable-dynamicbase'] if a.static_image_debug else []
        rsp.write_text('\n'.join('"' + str(v).replace('\\', '/') + '"' for v in [*flags, '-fopenmp', *debug_link, *objects, library, '-o', exe]))
        command([fc, '@' + str(rsp)], 'link_real_original_typed_donor')
        result['executable_sha256'] = H(exe)
        sys.path.insert(0, str(R / 'app/hybrid_water'))
        import daily_host as host
        import experimental_project
        project = experimental_project.load(cache / 'independent-water', original_output=True,
            time_step_policy='configured-dtmax-physical-growth-v2',
            tillage_reference='tillage-saturated-redistribution-reference48-v1',
            water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
        binding = copy.deepcopy(build['binding'])
        binding['build']['experimental_original_typed_trial'] = {
            'source_head': result['source_head'], 'soilwater_sha256': H(source),
            'objects': result['actual_linked_object_sha256'], 'executable_sha256': H(exe),
            'unqualified_candidate': True, 'old_provider_science_inherited_as_new_solver_PASS': False}
        publisher = 'restart_publish.dll' if os.name == 'nt' else 'restart_publish.so'
        shutil.copyfile(base / publisher, out / publisher)
        run = out / 'native'
        run.mkdir()
        workers = []
        actual_start = host.start_process
        expired = threading.Event()

        def start(*args, **kwargs):
            worker, log = actual_start(*args, **kwargs)
            workers.append(worker)
            return worker, log

        def stop():
            expired.set()
            for worker in workers:
                if worker.poll() is None:
                    worker.kill()

        timer = threading.Timer(20, stop)
        host.start_process = start
        tick = time.monotonic()
        timer.start()
        try:
            result['native'] = host.run(exe, host.executable(base, 'day_kernel'), cache / 'independent-water', run, a.days,
                runtime=True, publish_day=a.days, checkpoint_binding=binding, project=project, model=project.model)
            result['status'] = 'EXPERIMENT_NATIVE_COMPLETED' if result['native']['first_refusal'] is None else 'ACTUAL_NATIVE_REFUSAL_RETAINED'
        finally:
            result['native_seconds'] = time.monotonic() - tick
            result['native_20_second_cap_reached'] = expired.is_set()
            timer.cancel()
            host.start_process = actual_start
            for worker in workers:
                if worker.poll() is None:
                    worker.kill()
                worker.wait(timeout=5)
    except Exception as error:
        result.update(status='ACTUAL_EXPERIMENT_FAILURE_RETAINED', error=repr(error), traceback=traceback.format_exc())
    finally:
        save()
    print(result['status'], result.get('error', ''), flush=True)


if __name__ == '__main__':
    main()
