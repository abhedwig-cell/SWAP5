"""Selected current Windows reader seams against retained original trajectories.

No complete qualified period is replayed. Restored source material must retain
its original absolute paths and bytes; restoration is separately recorded.
"""
from pathlib import Path
import argparse, hashlib, json, subprocess, sys, time, traceback

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R/'tests/nomacro_drainage'), str(R/'tests/nomacro_scheduled_subsurface'), str(R/'app/hybrid_water')]
from active_tillage48_portable_controls import targets
from active_tillage48_current_reader import exact_program
from active_tillage48_compiled_refusals import controls as compiled
from active_tillage48_transactions import controls as transactions
from active_tillage48_public_refusals import controls as refusals

SHA = lambda b: hashlib.sha256(b).hexdigest()


def main():
    p = argparse.ArgumentParser()
    for name in ('work', 'evidence', 'reference-work', 'build', 'output'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--optimization', choices=('O0', 'O2'), required=True)
    a = p.parse_args()
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip()
    assert not subprocess.check_output(['git', 'status', '--porcelain=v1'], cwd=R)
    assert a.build.is_dir() and not list(a.build.iterdir())
    a.output.mkdir()
    q = dict(status='RUNNING_CURRENT48_WINDOWS_SELECTED_CONTROLS', actual_observer_source=head,
             optimization=a.optimization, contexts=[], builds=[], full_qualified_periods_reexecuted=0,
             original_SOURCE_BUILD_or_native_rebound=False,
             already_qualified_model1_redist2_contexts_not_repeated=4)
    def save():
        (a.output/'RESULT.json').write_text(json.dumps(q, indent=2)+'\n')
    save()
    try:
        for seed in ('model1-redist1', 'model2-redist1', 'model2-redist2', 'model3-redist1', 'model3-redist2', 'model3-redist2-future'):
            suffix = '-future' if seed.endswith('-future') else ''
            base = seed.removesuffix('-future')
            label = (f'tillage48-coherent-{base}-{a.optimization}-v1' if seed == 'model2-redist2'
                     else f'tillage48-remaining-{seed}-{a.optimization}-v1')
            batch = json.loads((a.evidence/label/'RESULT.json').read_bytes())
            assert batch['passed'] == 15 and batch['refused_or_censored'] == 0
            assert batch['seed'] == base+'-calendar-depths5'+suffix
            assert not subprocess.check_output(['git', 'diff', '--name-only', batch['actual_source'], head, '--', 'app', 'src', 'tools', 'reference'], cwd=R)
            lookup = {(c['selection']['drainage'], c['selection']['bottom']): c for c in batch['contexts']}
            readers = {}
            for drain, bottom, day in targets(batch['seed'], lookup):
                original = lookup[(drain, bottom)]
                profile = Path(original['profiles'][-1]['actual_profile'])
                prior = json.loads((profile/'RESULT.json').read_bytes())
                assert SHA((profile/'RESULT.json').read_bytes()) == original['profiles'][-1]['actual_RESULT_sha256']
                inputs = Path(prior['input_root']); case = original['case']; water = original['selection']['water_polish_policy']
                assert prior['actual_binary_producer_source'] == batch['actual_source']
                if case not in readers:
                    target = a.build/case; target.mkdir()
                    bundle = target/'bundle'
                    command = [sys.executable, '-B', str(R/'tools/solute/run_water.py'), '--model', 'HYBRID_NOMACRO_WATER', '--experimental-project', str(inputs), '--original-output', '--experimental-tillage-reference', 'tillage-saturated-redistribution-reference48-v1', '--experimental-time-step-policy', 'configured-dtmax-physical-growth-v2', '--experimental-water-polish-policy', water, '--reference-work', str(a.reference_work), '--build-only', '--donor-opt', a.optimization, '--kernel-opt', a.optimization, '--output', str(bundle)]
                    started = time.perf_counter()
                    with (a.output/(case+'-build.stdout')).open('xb') as stdout, (a.output/(case+'-build.stderr')).open('xb') as stderr:
                        child = subprocess.run(command, cwd=R, stdout=stdout, stderr=stderr, timeout=300)
                    q['builds'].append(dict(case=case, command=command, actual_producer=head, returncode=child.returncode, seconds=time.perf_counter()-started)); save()
                    child.check_returncode(); readers[case] = bundle
                bundle = readers[case]
                bridge = exact_program(Path(prior['build_root']), bundle, prior['actual_binary_producer_source'])
                label = f'{len(q["contexts"]):02d}-b{bottom}-d{day}'
                native = compiled(inputs, bundle, a.reference_work, profile, a.output/(label+'-native'), day, water)
                public = transactions(inputs, bundle, a.reference_work, profile, a.output/(label+'-public'), day, water)
                preflight = refusals(inputs, bundle, a.reference_work, Path(public['actual_current_reader_checkpoint']), a.output/(label+'-preflight'), False, day+1, water)
                q['contexts'].append(dict(case=case, drainage=drain, bottom=bottom, origin_day=day, water_polish_policy=water, actual_original_runtime_producer=prior['actual_binary_producer_source'], actual_current_reader_producer=head, exact_original_current_program_bridge=bridge, compiled=native, public=public, preflight=preflight)); save()
                print('CURRENT_WINDOWS48_SELECTED_CONTROLS_PASS', a.optimization, case, day, flush=True)
        assert len(q['contexts']) == 17
        q.update(status='CURRENT48_WINDOWS_SELECTED_COMPILED_PUBLIC_AND_EARLY_PREFLIGHT_CONTEXTS_PASS', compiled_native_refusals=sum(not v['ready'] for c in q['contexts'] for v in c['compiled']['controls']), compiled_genuine_controls=sum(v['ready'] for c in q['contexts'] for v in c['compiled']['controls']), public_interface_endpoints=sum(c['public']['public_endpoints'] for c in q['contexts']), early_whole_public_refusals=sum(len(c['preflight']['controls']) for c in q['contexts']))
    except Exception as error:
        q.update(status='FAILED_CURRENT48_WINDOWS_SELECTED_CONTROLS_NOT_QUALIFIED', error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        save()
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip() == head


if __name__ == '__main__':
    main()
