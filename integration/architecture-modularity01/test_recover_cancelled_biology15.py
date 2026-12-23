"""Pure receipt/boundary refusal tests; these do not simulate scientific proof."""
import copy
import unittest

import recover_cancelled_biology15 as recovery


class Image:
    def __init__(self, value):
        self.value = value

    def read_bytes(self):
        return self.value


class Directory:
    def __init__(self, files):
        self.files = files

    def __truediv__(self, name):
        return Image(self.files[name])


class RecoveryRefusals(unittest.TestCase):
    def receipt(self):
        return dict(run=dict(id=recovery.RUN, head_sha=recovery.ACTOR, status='completed'),
                    jobs=dict(jobs=[dict(id=recovery.JOB, run_id=recovery.RUN,
                                        name='biology-macro-seasons (O0, wofost)',
                                        status='completed', conclusion='cancelled')]),
                    artifacts=dict(artifacts=[dict(id=recovery.ARTIFACT,
                        name='arch-mod14-wofost-O0', workflow_run=dict(id=recovery.RUN,
                        head_sha=recovery.ACTOR), digest='sha256:' + recovery.DIGEST)]))

    def boundary(self):
        soil, crop = b'receipt-test-soil', b'receipt-test-crop'
        prior_soil, prior_crop = b'journal-soil', b'journal-crop'
        rows = [dict(day=day, in_cm=1.0, out_cm=0.5) for day in range(1, 472)]
        rows[-1].update(native_sha256=recovery.H(prior_soil), biology_sha256=recovery.H(prior_crop))
        next_row = dict(day=472, in_cm=2.0, out_cm=1.0, native_sha256=recovery.H(soil),
                        biology_sha256=recovery.H(crop), biology_initial_sha256=recovery.H(prior_crop))
        record = dict(day=472, binding='exact-test-binding', rows=copy.deepcopy(rows) + [next_row],
                      native_sha256=recovery.H(soil), biology_sha256=recovery.H(crop),
                      origin_stock_cm=100.0, total_in_cm=473.0, total_out_cm=236.5)
        route = dict(day=471, returncode=0, censored=False, seconds=11, limit_seconds=20,
                     deadline_includes_process_creation=True)
        journal = dict(status='RUNNING', requested_days=481, accepted_day=471,
                       binding=record['binding'], final_native_sha256=recovery.H(prior_soil),
                       day_routes=[route])
        execution = dict(route, binding=record['binding'])
        files = {'native.bin': prior_soil, 'native.bin-crop.bin': prior_crop}
        interrupted = {'native.bin-initial.bin': prior_soil, 'native.bin-crop-initial.bin': prior_crop}
        return [journal, record, rows, soil, crop, execution, Directory(files), Directory(interrupted)]

    def test_exact_observed_boundary_only(self):
        seed = recovery.validate_boundary(*self.boundary())
        self.assertEqual((seed['day'], len(seed['rows'])), (471, 471))
        self.assertEqual((seed['total_in_cm'], seed['total_out_cm']), (471.0, 235.5))
        for component, key, value in ((0, 'accepted_day', 470), (1, 'day', 473),
                                      (1, 'binding', 'other'), (0, 'status', 'NATIVE_REFUSED')):
            data = self.boundary()
            data[component][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(AssertionError):
                recovery.validate_boundary(*data)

    def test_changed_history_or_native_refused(self):
        for mutation in ('history', 'soil', 'crop', 'directory', 'interrupted', 'totals'):
            data = self.boundary()
            if mutation == 'history':
                data[2][17]['day'] = 999
            elif mutation == 'soil':
                data[3] = b'changed-soil'
            elif mutation == 'crop':
                data[4] = b'changed-crop'
            elif mutation == 'directory':
                data[6].files['native.bin'] = b'other-accepted-image'
            elif mutation == 'interrupted':
                data[7].files['native.bin-crop-initial.bin'] = b'other-initial-image'
            else:
                data[1]['total_in_cm'] += 1
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                recovery.validate_boundary(*data)

    def test_changed_execution_refused(self):
        for key, value in (('day', 472), ('binding', 'other'), ('returncode', 1),
                           ('censored', True), ('seconds', 20.001),
                           ('limit_seconds', 21), ('deadline_includes_process_creation', False)):
            data = self.boundary()
            data[5][key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                recovery.validate_boundary(*data)

    def test_nonauthentic_cancellation_refused(self):
        recovery.authenticate_receipt(self.receipt())
        for mutation in ('success', 'other-job', 'other-source', 'other-digest'):
            receipt = self.receipt()
            if mutation == 'success':
                receipt['jobs']['jobs'][0]['conclusion'] = 'success'
            elif mutation == 'other-job':
                receipt['jobs']['jobs'][0]['id'] = 1
            elif mutation == 'other-source':
                receipt['run']['head_sha'] = 'unretained'
            else:
                receipt['artifacts']['artifacts'][0]['digest'] = 'sha256:wrong'
            with self.subTest(mutation=mutation), self.assertRaises((AssertionError, StopIteration)):
                recovery.authenticate_receipt(receipt)


if __name__ == '__main__':
    unittest.main()
