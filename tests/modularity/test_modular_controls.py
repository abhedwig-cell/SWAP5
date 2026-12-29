#!/usr/bin/env python3
"""Fail-closed graph and actual compiler/artifact mutation controls."""
import importlib.util,json,os,tempfile,unittest,shutil,hashlib
from unittest.mock import patch
from pathlib import Path
SPEC=importlib.util.spec_from_file_location('runner',Path(__file__).with_name('run_modular_tests.py'))
M=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(M)

class DependencyControls(unittest.TestCase):
    def check_rejected(self,files,target,fragment):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'src').mkdir()
            for name,text in files.items():(root/'src'/name).write_text(text)
            with self.assertRaisesRegex(ValueError,fragment):M.DEP.strict_closure(root,['src/'+target])
    def test_duplicate(self):
        self.check_rejected({'a.f90':'module a\nend module','b.f90':'module a\nend module'},'a.f90','duplicate')
    def test_missing(self):
        self.check_rejected({'a.f90':'module a\nuse missing\nend module'},'a.f90','unresolved')
    def test_cycle(self):
        self.check_rejected({'a.f90':'module a\nuse b\nend module','b.f90':'module b\nuse a\nend module'},'a.f90','cycle')
    def test_include(self):
        self.check_rejected({'a.f90':"module a\ninclude 'unknown.inc'\nend module"},'a.f90','explicit include')
    def test_preprocessor(self):
        self.check_rejected({'a.f90':'#if SOMETHING\nmodule a\nend module'},'a.f90','explicit include')
    def test_intrinsic(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'src').mkdir();(root/'src/a.f90').write_text('module a\nuse, intrinsic :: iso_fortran_env\nend module')
            order,_=M.DEP.strict_closure(root,['src/a.f90']);self.assertEqual(len(order),1)

class ProductionClosureControls(unittest.TestCase):
    def test_component_closure_budgets(self):
        # Exact structural budgets only. Compare the runtime membership
        # with canonical 8a453b1450 below, including its DRAMET3 provider.
        expected={'hydraulics':2,'richards':20,'timestep':2,'transaction':1,'evaporation':1,'root':3,'drainage':1,'crop':1,'temperature':5,'runtime':169}
        for name,target in M.COMPONENTS.items():
            order,_=M.DEP.strict_closure(M.ROOT,[target],[M.STUB])
            self.assertEqual(len(order),expected[name],name+' closure changed: reassess contract and build budget')
            if name == 'runtime':
                self.check_runtime_membership(set(M.relative(order)))

    def check_runtime_membership(self, paths):
        # The crop/temperature target reaches the shared backend. It must
        # depend on policy and contract, with execution supplied separately.
        removed = {
            'src/process/macropore/mod_macropore_covering_layer_input.f90',
            'src/process/macropore/mod_macropore_standard_storage.f90',
            'src/process/macropore/mod_ppa_wu05a15_exchange_derivative.f90',
            'src/runtime/mod_macropore_single_column_runtime.f90',
            'src/runtime/mod_macropore_standard_rate_adapter.f90',
            'src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90',
            'src/solver/mod_macropore_exchange_overlay_provider.f90',
        }
        added = {
            'src/runtime/mod_macropore_execution_contract.f90',
            'src/runtime/mod_macropore_runtime_policy.f90',
        }
        self.assertFalse(removed & paths)
        self.assertTrue(added <= paths)
        baseline = (paths - added) | removed
        self.assertEqual(len(baseline), 174)
        # Sorted POSIX paths, one per line, including a final LF.
        digest = hashlib.sha256(('\n'.join(sorted(baseline)) + '\n').encode()).hexdigest()
        self.assertEqual(digest, 'd5571e5a93de8b939e11e6fe6fd842254aead2651e93aecd8f6d722bfa4d43a6')

    def test_runtime_rejects_equal_size_substitutions(self):
        order,_ = M.DEP.strict_closure(M.ROOT,[M.COMPONENTS['runtime']],[M.STUB])
        paths = set(M.relative(order))
        for missing, replacement in (
            ('src/runtime/mod_macropore_execution_contract.f90', 'src/runtime/mod_macropore_single_column_runtime.f90'),
            ('src/process/mod_drainage_dramet3_response.f90', 'src/unreviewed.f90'),
        ):
            with self.subTest(missing=missing):
                self.assertIn(missing, paths)
                changed = (paths - {missing}) | {replacement}
                self.assertEqual(len(changed), len(paths))
                with self.assertRaises(AssertionError):
                    self.check_runtime_membership(changed)

    def test_no_duplicate_original_or_focused_sources(self):
        for case in M.CASES:
            for broad in [False,True]:
                sources=M.plan(case,broad)
                self.assertEqual(len(sources),len(set(sources)))
                self.assertTrue(all('\\' not in source for source in sources),'repository paths must match Git identities')
    def test_zero_repeat_rejected(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            cp=subprocess.run(['python',str(Path(M.__file__)), '--output',d+'/out','--benchmark','--repeat','0'],capture_output=True)
            self.assertNotEqual(cp.returncode,0)
            self.assertNotIn(b'MODULAR_PRODUCTION_DRIVERS=PASS',cp.stdout)

class CompilerControls(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.saved_root=M.ROOT;M.ROOT=self.root
        sources=['src/solver/mod_soil_water_solver_contract.f90','src/solver/mod_b110_default_mvg_provider.f90',M.CASES['mvg']['driver'],M.STUB,'tests/support/augment_bartholomeus_backend_sources.py']
        for path in sources:
            target=self.root/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((self.saved_root/path).read_bytes())
        self.session=M.Session(self.root/'evidence')
    def tearDown(self):
        # Keep native error/compile/science logs after temporary fixtures vanish.
        evidence=Path(os.environ.get('MODULAR_CONTROL_EVIDENCE_DIR',str(self.saved_root.parent/'negative-native-evidence')))/self._testMethodName
        evidence.mkdir(parents=True,exist_ok=True)
        native={'events':self.session.events,'compiler_identity':self.session.identity,
                'source_sha256':{str(p.relative_to(self.root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob('*.f90')},
                'published_artifact_sets':len(self.session.artifacts)}
        (evidence/'NATIVE_CONTROL.json').write_text(json.dumps(native,indent=2)+'\n')
        for p in self.session.out.iterdir():
            if p.is_file():shutil.copyfile(p,evidence/p.name)
        source=evidence/'fixture-sources'
        for p in self.root.rglob('*.f90'):
            target=source/p.relative_to(self.root);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
        M.ROOT=self.saved_root;self.tmp.cleanup()
    def test_actual_artifact_mutation_rejected(self):
        self.session.execute('mvg',0)
        _,artifacts=next(iter(self.session.artifacts.values()))
        obj=next(p for p in artifacts if p.suffix=='.o');obj.write_bytes(obj.read_bytes()+b'corruption')
        with self.assertRaisesRegex(RuntimeError,'artifact identity'):self.session.execute('mvg',0,reuse=True)
    def test_actual_executable_mutation_rejected(self):
        self.session.execute('mvg',0)
        exe,artifacts=next(iter(self.session.artifacts.values()))
        self.assertIn(exe,artifacts)
        self.assertEqual(exe.suffix,'.exe' if os.name=='nt' else '')
        exe.write_bytes(exe.read_bytes()+b'corruption')
        with self.assertRaisesRegex(RuntimeError,'artifact identity'):self.session.execute('mvg',0,reuse=True)
    def test_runtime_library_is_fingerprinted(self):
        runtime='libgfortran-5.dll' if os.name=='nt' else 'libgfortran.so.5'
        identity=self.session.identity['-print-file-name='+runtime]
        self.assertTrue(Path(identity['path']).is_absolute())
        self.assertEqual(identity['sha256'],hashlib.sha256(Path(identity['path']).read_bytes()).hexdigest())
    @unittest.skipUnless(os.name=='nt','MinGW runtime lookup')
    def test_missing_windows_runtime_rejected(self):
        original=M.subprocess.check_output
        def query(args,**kwargs):
            if args[-1]=='-print-file-name=libgfortran-5.dll':return 'libgfortran-5.dll\n'
            return original(args,**kwargs)
        with patch.object(M.subprocess,'check_output',side_effect=query), patch.object(M.os,'get_exec_path',return_value=[]):
            with self.assertRaisesRegex(RuntimeError,'unresolved compiler input'):
                self.session.toolchain_identity()
    def test_changed_source_recompiled(self):
        first=self.session.execute('mvg',0)
        p=self.root/'src/solver/mod_b110_default_mvg_provider.f90';p.write_text(p.read_text()+'\n! deliberate harmless mutation\n')
        second=self.session.execute('mvg',0,reuse=True)
        self.assertGreater(second['compiler_requests'],0);self.assertEqual(first['stdout_sha256'],second['stdout_sha256'])
    def test_actual_compiler_failure(self):
        p=self.root/M.CASES['mvg']['driver'];p.write_text(p.read_text()+'\nINVALID FORTRAN\n')
        with self.assertRaisesRegex(RuntimeError,'compile failed'):self.session.execute('mvg',0)
        self.assertFalse(self.session.artifacts)
    def test_scientific_failure(self):
        p=self.root/M.CASES['mvg']['driver'];s=p.read_text().replace('cof = 0.0_real64','error stop "deliberate scientific failure"\n  cof = 0.0_real64');p.write_text(s)
        with self.assertRaisesRegex(RuntimeError,'science failed'):self.session.execute('mvg',0)
    def test_environment_identity_failure(self):
        self.session.identity['version']='invalid identity'
        with self.assertRaisesRegex(RuntimeError,'toolchain/environment'):self.session.execute('mvg',0)
    def test_source_changed_during_build(self):
        original=self.session.command
        def mutate(args,cwd,label):
            result=original(args,cwd,label)
            if label=='link':
                p=self.root/M.CASES['mvg']['driver'];p.write_text(p.read_text()+'\n! changed during build\n')
            return result
        self.session.command=mutate
        with self.assertRaisesRegex(RuntimeError,'source changed during build'):self.session.execute('mvg',0)

if __name__=='__main__':unittest.main(verbosity=2)
