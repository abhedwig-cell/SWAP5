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
import zipfile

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
    p.add_argument('--candidate-receipt-diagnostic', action='store_true')
    p.add_argument('--candidate-pond-jacobian-diagnostic', action='store_true')
    p.add_argument('--generic-original-receipt', action='store_true')
    a = p.parse_args()
    assert not a.candidate_pond_jacobian_diagnostic or a.candidate_receipt_diagnostic
    assert not (a.generic_original_receipt and a.candidate_receipt_diagnostic)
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
    result['isolated_candidate_receipt_diagnostic'] = a.candidate_receipt_diagnostic
    result['isolated_existing_pond_jacobian_diagnostic'] = a.candidate_pond_jacobian_diagnostic
    result['generic_production_receipt_adapter'] = a.generic_original_receipt
    result['HeadCalc_source_injected_by_this_actor'] = a.candidate_receipt_diagnostic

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
        entry = 'run_original_task2_with_receipt' if a.generic_original_receipt else 'run_b110_production_task2'
        owner = 'original_trial_receipt' if a.generic_original_receipt else 'mod_b110_production_soil_water_task2'
        text = re.sub(r'(?mi)^([ \t]*)call[ \t]+headcalc[ \t]*(?:\(\))?[ \t]*$',
                      r'\1call ' + entry + '()', text)
        text = text.replace('module MOD_SoilWater\n', 'module MOD_SoilWater\n  use ' + owner + ', only: ' + entry + '\n', 1)
        source = out / 'soilwater.f90'
        source.write_text(text, encoding='cp1252', newline='\n')
        result['source_edits'] = ['Import existing typed Task2 service', 'Replace the single original HeadCalc call by that service']
        result['original_soilwater_sha256'] = hashlib.sha256(original).hexdigest()
        result['compiled_soilwater_sha256'] = H(source)
        flags = identity['donor_flags']
        fc = shutil.which('gfortran')
        includes = ['-I' + str(out), '-I' + str(closure), '-I' + str(provider / 'swap-obj'), '-I' + str(provider / 'ttutil-obj')]
        generic_objects = []
        if a.generic_original_receipt:
            sys.path.insert(0, str(R / 'app/hybrid_water'))
            from original_trial_receipt_build import render_candidate_kernel
            budget_source = R / 'app/hybrid_water/hybrid_step_budget.f90'
            assert H(budget_source) == identity['budget_source'], 'Changed original physical owner needs separate qualification'
            opt = source_record['optimization']
            custody_name = 'PUBLIC_COMPOSITION_' + opt + '_RAW'
            custody = json.loads(subprocess.check_output(['git', 'show',
                'HEAD:integration/architecture-modularity01/' + custody_name + '.json'], cwd=R))
            custody_archive = R / 'integration/architecture-modularity01' / (custody_name + '.zip')
            assert H(custody_archive) == custody['sha256']
            with zipfile.ZipFile(custody_archive) as z:
                for name in ('hybrid_step_budget.o', 'hybrid_step_budget.mod'):
                    assert (base / name).read_bytes() == z.read('raw/build/' + name)
            result['reused_original_physical_owner_objects'] = {'retained_archive': custody_archive.name,
                'archive_sha256': custody['sha256'], 'object_sha256': H(base / 'hybrid_step_budget.o'),
                'module_sha256': H(base / 'hybrid_step_budget.mod')}
            kernel = out / 'original_trial_receipt_kernel.f90'
            result['candidate_kernel_derivation'] = render_candidate_kernel(budget_source, kernel)
            command([fc, *flags, *includes, '-I' + str(base), '-J' + str(out), '-c', kernel,
                     '-o', out / 'original_trial_receipt_kernel.o'], 'compile_source_derived_candidate_kernel')
            adapter = R / 'app/hybrid_water/original_trial_receipt.f90'
            command([fc, *flags, *includes, '-I' + str(base), '-J' + str(out), '-c', adapter,
                     '-o', out / 'original_trial_receipt.o'], 'compile_generic_original_receipt_adapter')
            generic_objects = [out / 'original_trial_receipt_kernel.o', out / 'original_trial_receipt.o', base / 'hybrid_step_budget.o']
            result['additional_repository_sources'] = {str(path.relative_to(R)): H(path) for path in
                (adapter, budget_source, R / 'app/hybrid_water/original_trial_receipt_build.py')}
            save()
        command([fc, *flags, *includes, '-J' + str(out), '-c', source, '-o', out / 'soilwater.o'], 'compile_original_call_site')
        objects = list(generic_objects)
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
        candidate_head = None
        if a.candidate_receipt_diagnostic:
            # Causal copy of the EXISTING physical receipt, not a second law.
            budget_source = R / 'app/hybrid_water/hybrid_step_budget.f90'
            budget = budget_source.read_text()
            old_use = 'only: dt, theta, thetm1, pond, pondm1, qbot, swbotb, epd, reva, runon, runots'
            assert budget.count(old_use) == 1
            budget = budget.replace(old_use, 'only: dt, thetm1, pondm1, swbotb, runon')
            anchor = '  real(8) function projected_water_residual() result(residual)'
            assert budget.count(anchor) == 1
            budget = budget.replace(anchor, '  real(8) function projected_water_residual(theta,pond,qbot,epd,reva,runots) result(residual)\n'
                '    real(8), intent(in) :: theta(:),pond,qbot,epd,reva,runots')
            budget = budget.replace('module hybrid_step_budget', 'module arch_candidate_budget')
            receipt = out / 'arch_candidate_budget.f90'
            receipt.write_text(budget, encoding='utf-8')
            diagnostic_flags = [x for x in source_record['flags'] if not x.startswith(('-J', '-I'))]
            diagnostic_flags += ['-J' + str(out), '-I' + str(out), '-I' + str(closure), '-I' + str(base),
                                 '-I' + str(provider / 'swap-obj'), '-I' + str(provider / 'ttutil-obj')]
            command([fc, *diagnostic_flags, '-c', receipt, '-o', out / 'arch_candidate_budget.o'], 'compile_actual_candidate_receipt')
            head = (R / 'src/legacy/b1_10_port/headcalc.f90').read_text()
            anchor = '   use, intrinsic :: ieee_arithmetic, only: ieee_is_finite'
            assert head.count(anchor) == 1
            head = head.replace(anchor, anchor + '\n   use arch_candidate_budget, only: projected_water_residual\n'
                '   use hybrid_day_window, only: budget_enabled,budget_step,budget_total,budget_start')
            anchor = '   integer                          :: numnod'
            assert head.count(anchor) == 1
            head = head.replace(anchor, anchor + '\n   integer :: arch_mass_polish_at')
            anchor = '   legacy_state_binding = .not. present(state_binding)'
            assert head.count(anchor) == 1
            head = head.replace(anchor, '   arch_mass_polish_at=0\n' + anchor)
            anchor = '      if (.NOT.flnonconv) then      ! convergence has been reached'
            assert head.count(anchor) == 1
            hook = '''      if (legacy_state_binding .and. budget_enabled .and. .not.flnonconv) then
         if (swmacro/=0 .or. swbotb/=6) error stop 'ARCH-MOD04 diagnostic scope'
         budget_step=projected_water_residual(state%theta(1:numnod),state%pond,state%qbot, &
              epd,reva,state%runots)
         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.
         if (abs(budget_total+budget_step)>1d-12) flnonconv=.true.
         if (.not.flnonconv .and. arch_mass_polish_at==0) then
            arch_mass_polish_at=state%numbit
            flnonconv=.true.
         end if
      end if
'''
            head = head.replace(anchor, hook + anchor)
            if a.candidate_pond_jacobian_diagnostic:
                anchor = '   use arch_candidate_budget, only: projected_water_residual'
                assert head.count(anchor) == 1
                head = head.replace(anchor, anchor + ',linear_pond_top_jacobian\n'
                    '   use variables, only: rsro,rsroexp,pondmx')
                anchor = '         fsi_ws%dfdh_main(1) = fsi_ws%dfdh_main(1) + state%kmean(1)/grid_disnod(1)\n'
                assert head.count(anchor) == 1
                head = head.replace(anchor, '''         if (legacy_state_binding .and. state%flrunoff .and. rsroexp==1d0 .and. rsro>=1d-3) then
            fsi_ws%dfdh_main(1)=fsi_ws%dfdh_main(1)+linear_pond_top_jacobian( &
                 state%kmean(1)/grid_disnod(1),dt,state%pond,pondmx,rsro)
         else
'''+anchor+'''
         end if
''')
            candidate_source = out / 'headcalc-candidate-receipt.f90'
            candidate_source.write_text(head, encoding='utf-8')
            candidate_head = out / 'headcalc-candidate-receipt.o'
            command([fc, *diagnostic_flags, '-c', candidate_source, '-o', candidate_head], 'compile_isolated_headcalc_receipt_hook')
            objects.append(out / 'arch_candidate_budget.o')
            result['diagnostic_source_sha256'] = {str(receipt): H(receipt), str(candidate_source): H(candidate_source)}
            result['diagnostic_original_source_sha256'] = {str(budget_source.relative_to(R)): H(budget_source),
                'src/legacy/b1_10_port/headcalc.f90': H(R / 'src/legacy/b1_10_port/headcalc.f90')}
            save()
        for row in source_record['events']:
            obj = Path(row['object'])
            assert H(obj) == row['object_sha256']
            assert H(R / row['source']) == row['source_sha256']
            objects.append(candidate_head if candidate_head is not None and row['source'] == 'src/legacy/b1_10_port/headcalc.f90' else obj)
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
