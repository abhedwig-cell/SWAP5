"""Discriminating negative controls for bounded dependency selection."""
import unittest
from dependency_selection import select, OWNERS


class Controls(unittest.TestCase):
    def test_docs_no_period(self):
        q = select(['docs/example.md'], ['water', 'crop', 'heat'])
        self.assertEqual(q['module_recheck'], [])
        self.assertFalse(q['model_periods_selected'])
        self.assertFalse(q['evidence_reuse_authorized'])

    def test_metadata_is_not_automatically_documentation(self):
        for path in ['docs/input.json', 'integration/receipt.json', '.github/workflows/test.yml']:
            self.assertTrue(select([path], ['water'])['status'].startswith('BLOCK'))

    def test_paths_and_modules_fail_closed(self):
        for path in ['../src/a', 'C:/src/a', 'src\\a', '/tmp/a', 'src/unknown.f90']:
            self.assertTrue(select([path], ['water'])['status'].startswith('BLOCK'))
        self.assertTrue(select([], ['mystery'])['status'].startswith('BLOCK'))
        self.assertTrue(select([], [])['status'].startswith('BLOCK'))

    def test_shared_triples_preserved(self):
        q = select(['app/hybrid_water/active_tillage43.py'], ['water', 'tillage', 'drainage'])
        self.assertEqual(q['module_recheck'], ['tillage'])
        self.assertEqual(select(['app/hybrid_water/active_tillage43.py'], OWNERS)['module_recheck'], ['tillage'])
        self.assertEqual(q['joint_state_tests'], [['drainage', 'tillage', 'water']])

    def test_unrelated_pairs_omitted(self):
        q = select(['src/process/mod_drainage_process.f90'], list(OWNERS))
        self.assertNotIn(['crop', 'heat'], q['interface_pairs'])
        self.assertIn(['drainage', 'water'], q['interface_pairs'])

    def test_restart_expands_lifecycle(self):
        q = select(['src/kernel/mod_kernel_committed_persistence.f90'], ['restart', 'water', 'crop', 'heat'])
        self.assertTrue(q['lifecycle_recheck'])
        self.assertIn(['crop', 'heat', 'water'], q['joint_state_tests'])


if __name__ == '__main__':
    unittest.main()

