"""Source-bound positive and actual negative controls for the new scope."""
import unittest
import verify_scope as s
import select_native


class Scope(unittest.TestCase):
    def setUp(self):
        self.head = s.git('rev-parse', 'HEAD').decode().strip()
        self.now = s.tree(self.head)

    def read(self, path):
        return s.git('show', self.head + ':' + path)

    def test_switch_drivers_require_reviewed_bytes(self):
        for name in ('macro_switch_supported.f90', 'macro_switch_probe.f90'):
            path = s.PREFIX + name
            changed = self.read(path).replace(b',executor=executor', b'')
            self.assertNotEqual(changed, self.read(path))
            with self.subTest(path=path, view='tree'), self.assertRaises(AssertionError):
                s.validate({**self.now, path: s.entry(changed)}, self.read)
            with self.subTest(path=path, view='reader'), self.assertRaises(AssertionError):
                s.validate(self.now, lambda p: changed if p == path else self.read(p))

    def test_free_drainage_selection_required(self):
        path = select_native.WORKFLOW
        changed = self.read(path).replace(b'--args history', b'')
        self.assertNotEqual(changed, self.read(path))
        with self.assertRaises(AssertionError):
            s.validate({**self.now, path: s.entry(changed)}, self.read)
        with self.assertRaises(AssertionError):
            s.validate(self.now, lambda p: changed if p == path else self.read(p))

    def test_coupled_retry_requires_reviewed_bytes(self):
        for path in s.BALANCE32:
            changed = self.read(path) + b'!'
            with self.subTest(path=path, view='tree'), self.assertRaises(AssertionError):
                s.validate({**self.now, path: s.entry(changed)}, self.read)
            with self.subTest(path=path, view='reader'), self.assertRaises(AssertionError):
                s.validate(self.now, lambda p: changed if p == path else self.read(p))

    def test_synthetic_transfer_requires_reviewed_bytes(self):
        for path in s.TRANSFER33:
            changed = self.read(path) + b'!'
            with self.subTest(path=path, view='tree'), self.assertRaises(AssertionError):
                s.validate({**self.now, path: s.entry(changed)}, self.read)
            with self.subTest(path=path, view='reader'), self.assertRaises(AssertionError):
                s.validate(self.now, lambda p: changed if p == path else self.read(p))

    def test_andelst_matrix_requires_reviewed_bytes(self):
        for path in (*s.RAIN31, s.RAIN31_INPUT):
            changed = self.read(path) + b'!'
            with self.subTest(path=path, view='tree'), self.assertRaises(AssertionError):
                s.validate({**self.now, path: s.entry(changed)}, self.read)
            with self.subTest(path=path, view='reader'), self.assertRaises(AssertionError):
                s.validate(self.now, lambda p: changed if p == path else self.read(p))

    def test_hupsel_and_energy_requires_reviewed_bytes(self):
        for path in s.HUPSEL33:
            changed = self.read(path) + b'!'
            with self.subTest(path=path, view='tree'), self.assertRaises(AssertionError):
                s.validate({**self.now, path: s.entry(changed)}, self.read)
            with self.subTest(path=path, view='reader'), self.assertRaises(AssertionError):
                s.validate(self.now, lambda p: changed if p == path else self.read(p))

    def test_exact_persisted_postimage(self):
        s.validate(self.now, self.read)

    def test_full_active_macro_workflow_cannot_be_replaced(self):
        self.now['.github/workflows/architecture-active-macro-seasons12.yml'] = s.entry(b'skipped full active macro seasons')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_normalized_seasonal_constructor_seam_cannot_be_replaced(self):
        path='src/adapter/mod_fmr_project_sources.f90'
        self.now[path]=s.entry(b'changed seasonal normalization or project source')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_normalized_seasonal_native_cannot_be_replaced(self):
        path='app/hybrid_water/macro_season13.f90'
        self.now[path]=s.entry(b'changed complete daily runtime or ledger')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_normalized_seasonal_manifest_cannot_be_replaced(self):
        path='app/hybrid_water/macro_season13.py'
        self.now[path]=s.entry(b'changed source authentication or alias')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_normalized_seasonal_workflow_cannot_be_replaced(self):
        path='.github/workflows/architecture-normalized-macro-seasons13.yml'
        self.now[path]=s.entry(b'changed or skipped seasonal qualification')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_normalized_binding_workflow_cannot_be_replaced(self):
        path='.github/workflows/architecture-normalized-binding13.yml'
        self.now[path]=s.entry(b'changed or skipped runtime source binding')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_runtime_inventory_validator_cannot_be_replaced(self):
        path='app/hybrid_water/native_inventory.py'
        self.now[path]=s.entry(b'changed native inventory validation')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_reference_tree_mapping_is_not_shared(self):
        left, right = s.tree(self.head), s.tree(self.head)
        path = 'src/legacy/b1_10_port/headcalc.f90'
        original = right[path]
        left[path] = s.entry(b'actual negative-control mutation')
        self.assertEqual(right[path], original)
        self.assertEqual(s.tree(self.head)[path], original)

    def test_live_git_queries_are_not_cached(self):
        from unittest.mock import patch
        for args in [('status','--porcelain'), ('rev-parse','HEAD'),
                     ('for-each-ref','--format=%(refname)','refs/replace')]:
            with patch.object(s.subprocess, 'check_output', side_effect=[b'first', b'second']) as read:
                self.assertEqual(s.git(*args), b'first')
                self.assertEqual(s.git(*args), b'second')
                self.assertEqual(read.call_count, 2)

    def test_unqualified_physical_change(self):
        self.now['src/legacy/b1_10_port/headcalc.f90'] = s.entry(b'changed physics')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_unrelated_source_change(self):
        self.now['src/runtime/mod_canonical_contracts.f90'] = s.entry(b'changed state contract')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_immutable_RC1_archive_change(self):
        self.now['integration/release-consolidation01/FINAL_SOURCE.zip'] = s.entry(b'changed archive')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_unknown_new_process(self):
        self.now['src/process/mod_unqualified_process.f90'] = s.entry(b'new physics')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_private_owner_implementation_cannot_be_replaced(self):
        self.now['app/hybrid_water/private_process_state10.py'] = s.entry(b'changed or incomplete owner codec')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_private_native_workflow_cannot_be_replaced(self):
        self.now['.github/workflows/architecture-private-process10.yml'] = s.entry(b'skipped original owner gates')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_full_season_workflow_cannot_be_replaced(self):
        path='.github/workflows/architecture-crop-heat-seasons11.yml'
        self.now[path]=s.entry(b'skipped annual cold or original reference')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_changed_optional_original_adapter(self):
        self.now['app/hybrid_water/original_trial_receipt.f90'] = s.entry(b'changed acceptance')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_changed_candidate_kernel_derivation(self):
        self.now['app/hybrid_water/original_trial_receipt_build.py'] = s.entry(b'changed physical owner')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_changed_normal_builder_implementation(self):
        self.now['app/hybrid_water/daily_host.py']=s.entry(b'changed process owner')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_changed_public_interface_selection(self):
        self.now['tools/solute/run_water.py']=s.entry(b'changed public interface selection')
        with self.assertRaises(AssertionError):
            s.validate(self.now,self.read)

    def test_archive_byte_view_policy_changed(self):
        self.now[s.PREFIX + '.gitattributes'] = s.entry(b'*.zip text\n')
        with self.assertRaises(AssertionError):
            s.validate(self.now, self.read)

    def test_changed_prior_workflow_command(self):
        path = '.github/workflows/fci-canonical.yml'
        body = self.read(path) + b'\n# changed prior command body\n'
        self.now[path] = s.entry(body)
        with self.assertRaises(AssertionError):
            s.validate(self.now, lambda p: body if p == path else self.read(p))

    def test_native_selection_retains_scientific_work(self):
        workflow = b'  native:\n    unchanged recipe\n'
        self.assertFalse(select_native.requires_native(
            ['integration/architecture-modularity01/STATUS.json'], workflow, workflow))
        for path in ('src/legacy/b1_10_port/headcalc.f90',
                     'integration/architecture-modularity01/run_native_checks.py',
                     'integration/architecture-modularity01/hydraulic_probe.f90'):
            self.assertTrue(select_native.requires_native([path], workflow, workflow))
        self.assertTrue(select_native.requires_native([select_native.WORKFLOW], workflow,
                        b'  native:\n    changed native recipe\n'))

    def test_dummy_target_characteristic_is_part_of_interface(self):
        actual = self.read('src/legacy/b1_10_port/headcalc.f90')
        bound = self.read('src/adapter/mod_reference_richards_legacy_binding.f90')
        self.assertEqual(s.headcalc_characteristics(actual), s.headcalc_characteristics(bound))
        old = bound.replace(b'type(a23bu_worker_context_t), target, intent(inout), optional :: worker',
                            b'type(a23bu_worker_context_t), intent(inout), optional :: worker', 1)
        self.assertNotEqual(s.headcalc_characteristics(actual), s.headcalc_characteristics(old))


if __name__ == '__main__':
    unittest.main()
