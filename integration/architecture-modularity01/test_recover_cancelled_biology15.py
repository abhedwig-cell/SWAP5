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
        rows = [dict(day=day) for day in range(1, 473)]
        rows[-1].update(native_sha256=recovery.H(soil), biology_sha256=recovery.H(crop))
        record = dict(day=472, binding='exact-test-binding', rows=copy.deepcopy(rows),
                      native_sha256=recovery.H(soil), biology_sha256=recovery.H(crop))
        journal = dict(status='RUNNING', requested_days=481, accepted_day=471,
                       binding=record['binding'])
        execution = dict(day=472, binding=record['binding'], returncode=0,
                         censored=False, seconds=11, limit_seconds=20,
                         deadline_includes_process_creation=True)
        files = {'native.bin': soil, 'native.bin-crop.bin': crop}
        return [journal, record, rows, soil, crop, execution, Directory(files)]

    def test_exact_observed_boundary_only(self):
        recovery.validate_boundary(*self.boundary())
        for component, key, value in ((0, 'accepted_day', 470), (1, 'day', 473),
                                      (1, 'binding', 'other'), (0, 'status', 'NATIVE_REFUSED')):
            data = self.boundary()
            data[component][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(AssertionError):
                recovery.validate_boundary(*data)

    def test_changed_history_or_native_refused(self):
        for mutation in ('history', 'soil', 'crop', 'directory'):
            data = self.boundary()
            if mutation == 'history':
                data[2][17]['day'] = 999
            elif mutation == 'soil':
                data[3] = b'changed-soil'
            elif mutation == 'crop':
                data[4] = b'changed-crop'
            else:
                data[6].files['native.bin'] = b'other-accepted-image'
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                recovery.validate_boundary(*data)

    def test_changed_execution_refused(self):
        for key, value in (('day', 471), ('binding', 'other'), ('returncode', 1),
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
