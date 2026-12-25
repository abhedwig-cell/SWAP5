#!/usr/bin/env python3
"""Local production-contract feedback. Owning admission gates remain separate."""
from __future__ import annotations
import argparse, math, hashlib, importlib.util, json, os, platform, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SPEC=importlib.util.spec_from_file_location('dependencies',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
DEP=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(DEP)
STUB='tests/fsi/fsi04_real_headcalc_stubs.f90'
COMMON=['-std=f2008','-ffree-line-length-none','-Wall','-Wextra','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
CASES={
 'mvg': {'driver':'tests/fsi/test_fsi39_b110_ksatexm.f90','marker':'F_SI39_BELOW_THRESHOLD_NOOP=PASS',
         'flags':['-std=f2008','-pedantic-errors','-ffree-line-length-none','-Wall','-Wextra','-Werror','-Wno-error=unused-dummy-argument','-Wno-error=compare-reals','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']},
 'boesten': {'driver':'tests/fapp/test_ppa_wu04b_boesten_process.f90','marker':'PPA-WU04-B BOESTEN PROCESS TEST PASS','flags':COMMON},
 'accepted_heat': {'driver':'tests/fmig431/test_crop_accepted_soil_temperature.f90','marker':'SW431_CROP_ACCEPTED_THERMAL_FKT=PASS',
                  'flags':['-std=f2008','-ffree-line-length-none','-w','-fopenmp','-fcheck=all','-fbacktrace']}}
# Existing scientific drivers/oracles, exposed through one measured feedback route.
CASES.update({
 'raintb_legacy': {'driver':'tests/modularity/test_raintb_legacy_table.f90',
                   'marker':'MODULAR_RAINTB_LEGACY_PREFIX_ORACLE_NONMUTATION_NEGATIVES=PASS',
                   'flags':COMMON},
 'root_oxygen': {'driver':'tests/fmig431/test_swap431_root_oxygen_emp.f90',
                 'marker':'SW431_ROOT_OXYGEN_EMP_COMPONENT=PASS',
                 'flags':['-std=f2008','-ffree-line-length-none','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']},
 'root_contract': {'driver':'tests/modularity/test_root_contracts.f90',
                   'marker':'MODULAR_ROOT_NONMUTATION_INVALID_ABA=PASS',
                   'flags':['-std=f2008','-ffree-line-length-none','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']},
 'drainage': {'driver':'tests/modularity/test_drainage_contract.f90',
              'marker':None,'validator':'drainage','flags':COMMON},
 'assimilation': {'driver':'tests/fwof/pp02/test_wofost81_assimilation_driver.f90',
                  'marker':None,'validator':'assimilation','flags':['-std=f2008']}})
CASES['fixed_crop']={'driver':'tests/nut-sol/test_fixed_crop_phenology.f90',
                     'marker':'FIXED_CROP_STATE_NONMUTATION_ABA_REJECTION_PASS','flags':COMMON}
CASES['low_air_policy']={'driver':'tests/modularity/test_low_air_step_policy.f90','marker':'LOW_AIR_STEP_POLICY_CONTRACT=PASS','flags':COMMON}
CASES['b111_request']={'driver':'tests/nut-crop/test_b111_request_boundaries.f90',
                     'marker':'B111_REQUEST_BOUNDARY_TINY_DEMAND_MULTI_ORGAN_NONFINITE=PASS',
                     'flags':COMMON+['-I'+str(ROOT/'tests/nut-crop')]}
CASES['low_air_physical']={'driver':'tests/modularity/test_low_air_development.f90','marker':'PPA_WU05B15_LOW_AIR_LOW_AIR_DRAIN_RUNTIME=PASS','flags':COMMON}
DEFAULT_CASES=['boesten','root_oxygen','root_contract','drainage','assimilation']
CASES['subsurface_solute_source']={'driver':'tests/modularity/test_subsurface_solute_source.f90',
    'marker':'SUBSURFACE_SOLUTE_SOURCE_UNITS_CONSERVATION_NONMUTATION_ABA_REFUSALS=PASS','flags':COMMON}
CASES['aquifer_solute_reservoir']={'driver':'tests/modularity/test_aquifer_solute_reservoir.f90',
    'marker':'AQUIFER_SOLUTE_RESERVOIR_CONTRACT=PASS','flags':COMMON}
CASES['original_age_clock']={'driver':'tests/modularity/test_original_age_clock.f90',
    'marker':'ORIGINAL_AGE_CLOCK_RETENTION_UNITS_AND_REFUSALS=PASS','flags':COMMON}
CASES['surface_age_budget']={'driver':'tests/nut-sol/test_surface_age_budget.f90',
    'marker':'MC_SOL01_SURFACE_AGE_BUDGET=PASS','flags':COMMON}
CASES['age_effluent_observer']={'driver':'tests/modularity/test_age_effluent_observer.f90',
    'marker':'AGE_EFFLUENT_WATER_WEIGHTED_UNITS_ABA_AND_REFUSALS=PASS','flags':COMMON}
CASES['original_output_receipt']={'driver':'tests/modularity/test_original_output_receipt.f90',
    'marker':'ORIGINAL_OUTPUT_RECEIPT_INCREMENT_UNITS_NONMUTATION_ABA=PASS','flags':COMMON}

# MOD22 independent production contracts. These are opt-in local feedback:
# they do not discharge the shared backend's physical or admission gates.
MACRO_EXECUTION_PROVIDERS = {
    'src/runtime/mod_macropore_single_column_runtime.f90',
    'src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90',
    'src/runtime/mod_fmr_serialized_reference_backend.f90',
    'src/runtime/mod_macropore_execution_contract.f90',
    'src/solver/mod_soil_water_solver_contract.f90',
}
CASES['macropore_policy'] = {
    'driver': 'tests/modularity/test_macropore_runtime_policy_independent.f90',
    'marker': 'MACROPORE_RUNTIME_POLICY_INDEPENDENT_COMPILE_LINK_AND_VALIDATION_PASS',
    'flags': COMMON,
    'required_providers': ['src/runtime/mod_macropore_runtime_policy.f90'],
    'forbidden_providers': sorted(MACRO_EXECUTION_PROVIDERS),
    'exact_provider_count': 1,
}
CASES['macropore_core_profile'] = {
    'driver': 'tests/modularity/test_macropore_core_profile_independent.f90',
    'marker': 'MACROPORE_CORE_PROFILE_INDEPENDENT_EXECUTOR_FREE_LINK_PASS',
    'flags': COMMON,
    'required_providers': ['src/runtime/mod_fmr_macropore_core_profile.f90',
                           'src/runtime/mod_macropore_runtime_policy.f90'],
    'forbidden_providers': sorted(MACRO_EXECUTION_PROVIDERS),
}

COMPONENTS={
 'hydraulics':'src/solver/mod_b110_default_mvg_provider.f90',
 'richards':'src/adapter/mod_reference_richards_legacy_binding.f90',
 'timestep':'src/runtime/mod_timestep_controller_contract.f90',
 'transaction':'src/transaction/mod_transaction_reference.f90',
 'evaporation':'src/process/mod_restricted_surface_evaporation.f90',
 'root':'src/process/mod_root_water_uptake_process.f90',
 'drainage':'src/process/mod_drainage_hooghoudt_equivalent_depth.f90',
 'crop':'src/crop/mod_wofost81_assimilation.f90',
 'temperature':'src/process/mod_restricted_soil_temperature.f90',
 'runtime':'src/runtime/mod_fmr_crop_accepted_soil_temperature.f90'}

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(value): return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
def write(path,value): Path(path).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
def relative(paths): return [p.relative_to(ROOT).as_posix() for p in paths]

def original_boesten():
    text=(ROOT/'tests/fapp/run_ppa_wu04b_boesten_evaporation.sh').read_text()
    sources=re.search(r'MODULE_SRC=\(\n(.*?)\n\)',text,re.S).group(1).split()
    result=subprocess.check_output([sys.executable,str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',*sources],cwd=ROOT,text=True)
    return [Path(path).as_posix() for path in result.splitlines()]

def plan(case,broad=False):
    cfg=CASES[case]
    ordered,_=DEP.strict_closure(ROOT,[cfg['driver']], (['tests/modularity/low_air_consistent_grid_stubs.f90','tests/frost/mod_ppa_wu05b15_extended_fixture.f90'] if case=='low_air_physical' else [STUB]+(['tests/modularity/mod_low_air_policy_oracle.f90'] if case=='low_air_policy' else [])))
    modules=relative(ordered[:-1])
    if broad and case=='boesten': modules=original_boesten()
    external=['src/legacy/b1_10_port/headcalc.f90'] if (STUB in modules or 'tests/modularity/low_air_consistent_grid_stubs.f90' in modules) and 'src/legacy/b1_10_port/headcalc.f90' not in modules else []
    providers = modules + external
    # Deliberately fail closed if an independent contract starts importing
    # a real solver/executor. A larger closure is a reviewed design decision,
    # never silently accepted by the standalone test.
    missing = set(cfg.get('required_providers', ())) - set(providers)
    forbidden = set(cfg.get('forbidden_providers', ())) & set(providers)
    if missing or forbidden:
        raise ValueError(f'{case} independent provider boundary: missing={sorted(missing)}, forbidden={sorted(forbidden)}')
    if 'exact_provider_count' in cfg and len(providers) != cfg['exact_provider_count']:
        raise ValueError(f'{case} unexpected provider count: {len(providers)}')
    return providers+[cfg['driver']]

class Session:
    """Artifacts reusable only in this live transaction; no cross-run cache."""
    def __init__(self,out):
        self.out=Path(out).resolve(); self.out.mkdir(parents=True,exist_ok=False)
        self.compiler=shutil.which('gfortran')
        if not self.compiler: raise RuntimeError('gfortran unavailable')
        self.identity=self.toolchain_identity()
        self.artifacts={}; self.events=[]; self.module_artifacts={}; self.share_modules=True
    def toolchain_identity(self):
        compiler=Path(self.compiler).resolve()
        result={'launcher':str(compiler),'launcher_sha256':sha(compiler),
                'version':subprocess.check_output([self.compiler,'--version'],text=True),
                'environment_sha256':digest(dict(os.environ)), 'host':platform.uname()._asdict()}
        # Actual executable and helper/library bytes behind the launcher.
        runtime='libgfortran-5.dll' if os.name=='nt' else 'libgfortran.so.5'
        runtime_option='-print-file-name='+runtime
        for option in ['-print-prog-name=f951','-print-file-name=libgfortran.a',runtime_option,'-print-libgcc-file-name']:
            path=Path(subprocess.check_output([self.compiler,option],text=True).strip())
            # MinGW keeps the runtime DLL on PATH rather than in GCC's library
            # search directories. Bind its actual bytes; never omit the runtime
            # fingerprint when the compiler returns an unresolved basename.
            if os.name=='nt' and option==runtime_option and str(path)==runtime:
                # shutil.which applies PATHEXT executable filtering and can
                # reject an existing DLL. DLL lookup needs an actual file.
                resolved=next((Path(folder.strip('"'))/runtime for folder in os.get_exec_path()
                               if folder and (Path(folder.strip('"'))/runtime).is_file()),None)
                if resolved is None: raise RuntimeError(f'unresolved compiler input: {option}')
                path=Path(resolved)
            if not path.is_file(): raise RuntimeError(f'unresolved compiler input: {option}')
            result[option]={'path':str(path.resolve()),'sha256':sha(path)}
        return result
    def command(self,args,cwd,label,input_bytes=None):
        start=time.perf_counter(); cp=subprocess.run(args,cwd=cwd,capture_output=True,input=input_bytes)
        event={'command':list(map(str,args)),'wall_seconds':time.perf_counter()-start,'returncode':cp.returncode}
        index=len(self.events); prefix=self.out/f'{index:05d}-{label}'
        if input_bytes is not None:
            prefix.with_suffix('.stdin').write_bytes(input_bytes)
            event['stdin_sha256']=hashlib.sha256(input_bytes).hexdigest()
        prefix.with_suffix('.stdout').write_bytes(cp.stdout); prefix.with_suffix('.stderr').write_bytes(cp.stderr)
        event['stdout_sha256']=hashlib.sha256(cp.stdout).hexdigest(); self.events.append(event)
        if cp.returncode: write(self.out/'FAILED.json',self.events); raise RuntimeError(f'{label} failed; see {prefix}.stderr')
        return cp.stdout,event
    def execute(self,case,opt,broad=False,reuse=False):
        begin=time.perf_counter(); validation=time.perf_counter()
        sources=plan(case,broad)
        inputs={p:sha(ROOT/p) for p in sources}
        payload=None; validate=None
        if CASES[case].get('validator'):
            oracle_path=ROOT/'tests/modularity/contract_oracles.py'
            spec=importlib.util.spec_from_file_location('contract_oracles',oracle_path)
            oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(oracle)
            payload,validate,oracle_inputs=oracle.prepare(ROOT,CASES[case]['validator'])
            inputs.update({p:sha(ROOT/p) for p in oracle_inputs})
            inputs['tests/modularity/contract_oracles.py']=sha(oracle_path)
        flags=CASES[case]['flags']+[f'-O{opt}']
        key=digest({'inputs':inputs,'sources':sources,'flags':flags,'compiler':self.identity,'case':case,'stdin':hashlib.sha256(payload).hexdigest() if payload is not None else None})
        if self.toolchain_identity()!=self.identity: raise RuntimeError('toolchain/environment changed inside transaction')
        validated=time.perf_counter()-validation
        record={'case':case,'optimization':opt,'route':'original_process_leg' if broad else 'focused',
                'inputs':inputs,'sources':sources,'flags':flags,'compiler_identity':self.identity,
                'validation_seconds':validated,'compiler_requests':0,'reused_compilations':0}
        compile_time=link_time=0.
        if reuse and key in self.artifacts:
            exe,artifacts=self.artifacts[key]
            t=time.perf_counter()
            if any(not p.is_file() or sha(p)!=h for p,h in artifacts.items()): raise RuntimeError('artifact identity changed')
            record['validation_seconds']+=time.perf_counter()-t
            record['reused_compilations']=len(sources)
        else:
            build=self.out/f'build-{len(self.artifacts)}-{len(self.events)}-{case}-O{opt}';build.mkdir()
            objects=[]
            for i,source in enumerate(sources):
                obj=build/f'{i:03d}.o'
                # Conservative prefix includes every ordered provider before this source.
                # No persistent cache; copy verified module bytes into the isolated target build.
                module_key=digest({'prefix':[(p,inputs[p]) for p in sources[:i+1]],'flags':flags,'compiler':self.identity})
                if self.share_modules and module_key in self.module_artifacts:
                    cached_obj,cached_files=self.module_artifacts[module_key]
                    check_begin=time.perf_counter()
                    if any(not p.is_file() or sha(p)!=h for p,h in cached_files.items()):
                        raise RuntimeError('shared module artifact identity changed')
                    for p in cached_files:
                        if p.suffix=='.mod':
                            target=build/p.name
                            if target.exists() and sha(target)!=sha(p): raise RuntimeError('shared module collision')
                            if not target.exists(): shutil.copyfile(p,target)
                    record['validation_seconds']+=time.perf_counter()-check_begin
                    objects.append(cached_obj);record['reused_compilations']+=1
                else:
                    _,event=self.command([self.compiler,*flags,'-J',str(build),'-I',str(build),'-c',str(ROOT/source),'-o',str(obj)],build,'compile')
                    objects.append(obj); compile_time+=event['wall_seconds'];record['compiler_requests']+=1
                    if self.share_modules:
                        files={p:sha(p) for p in build.glob('*.mod')};files[obj]=sha(obj)
                        self.module_artifacts[module_key]=(obj,files)
            exe=build/('test.exe' if os.name=='nt' else 'test')
            # Match incumbent process links: large original Boesten closure
            # is compiled but its process executable links only the process.
            linked=objects
            if case=='boesten' and broad:
                linked=[objects[sources.index('src/process/mod_restricted_surface_evaporation.f90')],objects[-1]]
            _,event=self.command([self.compiler,*flags,*map(str,linked),'-o',str(exe)],build,'link')
            link_time=event['wall_seconds'];record['compiler_requests']+=1
            artifacts={p:sha(p) for p in build.iterdir() if p.suffix in ('.o','.mod') or p==exe}
            artifacts.update({p:sha(p) for p in objects})
            self.artifacts[key]=(exe,artifacts)
        if any(sha(ROOT/p)!=h for p,h in inputs.items()): raise RuntimeError('source changed during build')
        output,event=self.command([str(exe)],exe.parent,'science',input_bytes=payload) if payload is not None else self.command([str(exe)],exe.parent,'science')
        check_begin=time.perf_counter()
        if validate is not None: validate(output)
        elif CASES[case]['marker'].encode() not in output: raise RuntimeError('missing scientific marker')
        scientific_validation=time.perf_counter()-check_begin
        if any(sha(ROOT/p)!=h for p,h in inputs.items()): raise RuntimeError('input changed during science validation')
        record.update(compile_seconds=compile_time,link_seconds=link_time,execution_seconds=event['wall_seconds'],
                      scientific_validation_seconds=scientific_validation,stdin_sha256=hashlib.sha256(payload).hexdigest() if payload is not None else None,
                      total_seconds=time.perf_counter()-begin,stdout_sha256=hashlib.sha256(output).hexdigest(),
                      executable_sha256=sha(exe),artifact_sha256={str(p.relative_to(self.out)):h for p,h in self.artifacts[key][1].items()})
        return record

# Selection is deliberately bounded to reviewed local seams, not an import-graph
# admission inference. Anything else needs the existing scientific owner's record.
LOCAL_SEAMS = {
 'src/process/mod_original_output_receipt.f90': ['original_output_receipt'],
 'src/process/mod_b111_age_tracer_substep.f90': ['original_age_clock'],
 'src/process/mod_b111_surface_age_budget.f90': ['original_age_clock','surface_age_budget'],
 'src/process/mod_age_effluent_observer.f90': ['age_effluent_observer'],
 'src/process/mod_aquifer_solute_reservoir.f90': ['aquifer_solute_reservoir'],
 'src/process/mod_subsurface_solute_source.f90': ['subsurface_solute_source'],
 'src/process/mod_restricted_surface_evaporation.f90': ['boesten'],
 'src/process/mod_root_water_uptake_process.f90': ['root_oxygen', 'root_contract'],
 'src/process/mod_drainage_hooghoudt_equivalent_depth.f90': ['drainage'],
 'src/crop/mod_wofost81_assimilation.f90': ['assimilation'],
}

# These paths remain shared, unresolved owner dependencies. Select the local
# feedback in addition to the existing shared feedback; do not make a local
# PASS an admission decision or silently remove owner selection.
SHARED_CONTRACT_FEEDBACK = {
    'src/runtime/mod_macropore_runtime_policy.f90': ['macropore_policy', 'macropore_core_profile'],
    'src/runtime/mod_fmr_macropore_core_profile.f90': ['macropore_core_profile'],
}

def descriptive(path):
    return path == 'AGENTS.md' or (path.startswith('docs/') and path.endswith('.md'))

def select_changes(paths):
    cases = set(); unresolved = []; shared = []
    for path in sorted(set(paths)):
        if descriptive(path):
            continue
        if path in LOCAL_SEAMS:
            cases.update(LOCAL_SEAMS[path])
        else:
            cases.update(SHARED_CONTRACT_FEEDBACK.get(path, ()))
            unresolved.append(path)
            if path.startswith(('src/runtime/', 'src/solver/', 'src/transaction/', 'src/adapter/')):
                shared.append(path)
    if shared:
        cases.update(DEFAULT_CASES + ['low_air_policy'])
    return {'changed_paths': sorted(set(paths)), 'cases': sorted(cases),
            'status': 'BLOCKED_OWNER_SELECTION' if unresolved else 'FEEDBACK_SELECTED',
            'unresolved_dependencies': unresolved,
            'required_followup': (['affected state/solver physical composition',
                'affected owner integration/admission and restart/coupling gates',
                'full moving F-CI when admission authority requires it'] if shared else
                ['affected physical composition and owning admission gates'] if paths and cases else []),
            'highest_low_air': 'NOT_SELECTED_POLICY',
            'inherited_pass': False,
            'scope': 'local feedback only; no owner/admission gate is waived'}

def git_text(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()

def changed_since(base):
    # No triple-dot merge-base omission: deletions and both sides of a rename
    # matter. Include staged/unstaged and untracked inputs, never just imports.
    paths = set(git_text('diff', '--name-only', '--no-renames', base, 'HEAD').splitlines())
    paths.update(git_text('diff', '--name-only', '--no-renames', 'HEAD').splitlines())
    paths.update(git_text('ls-files', '--others', '--exclude-standard').splitlines())
    return sorted(p for p in paths if '__pycache__/' not in p)

def require_selection(record_path, group):
    """Check a decision in an EXISTING work-unit JSON, never grant science PASS.

    This checks presence, freshness and explicit selection. The named owner and
    its evidence validators still determine adequacy and scientific admission.
    """
    if not record_path:
        raise ValueError('selection record required: set SWAP5_TEST_SELECTION_RECORD')
    record = Path(record_path)
    if not record.is_absolute(): record = ROOT / record
    relative_record = record.resolve().relative_to(ROOT).as_posix()
    if git_text('ls-files', '--error-unmatch', relative_record) != relative_record:
        raise ValueError('selection must use a versioned existing work-unit record')
    data = json.loads(record.read_text())['test_selection']
    candidate = data['candidate']
    if not re.fullmatch(r'[0-9a-f]{40}', candidate): raise ValueError('candidate must be an exact commit SHA')
    if git_text('diff', '--name-only', 'HEAD', '--', relative_record):
        raise ValueError('persist selection record before execution')
    git_text('rev-parse', '--verify', candidate + '^{commit}')
    changed = changed_since(candidate)
    drift = [p for p in changed if not descriptive(p) and p != relative_record]
    if drift: raise ValueError('selection candidate dependency drift: ' + ', '.join(drift))
    decision = data['groups'][group]
    for key in ('changed_dependency', 'scientific_claim', 'owner', 'authority', 'existing_evidence'):
        if not isinstance(decision.get(key), str) or not decision[key].strip():
            raise ValueError('missing selection field: ' + key)
    authority = ROOT / decision['authority'].split('#')[0]
    if not authority.is_file(): raise ValueError('missing owning authority')
    authority_path = authority.resolve().relative_to(ROOT).as_posix()
    if git_text('diff', candidate, '--', authority_path):
        raise ValueError('owning authority changed since selection candidate')
    seconds = decision.get('expected_seconds')
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('expected_seconds must be a finite positive estimate')
    prior = decision.get('prior_execution')
    if prior not in ('NONE', 'PASS', 'FAILED', 'UNEXPECTED_LONG'):
        raise ValueError('prior_execution must describe existing execution')
    if prior != 'NONE' and not decision.get('diagnosis'):
        raise ValueError('diagnose prior execution before identical qualification')
    if group == 'highest_low_air':
        for key in ('research_question', 'unique_failure', 'fast_coverage_gap', 'why_small_test_insufficient'):
            if not decision.get(key): raise ValueError('missing stress justification: ' + key)
    return {'status': 'SELECTED_NOT_QUALIFIED', 'group': group,
            'record': relative_record, 'candidate': candidate, 'decision': decision}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output')
    ap.add_argument('--benchmark',action='store_true');ap.add_argument('--repeat',type=int,default=3)
    ap.add_argument('--audit-build',action='store_true');ap.add_argument('--audit-closures',action='store_true');ap.add_argument('--list',action='store_true');ap.add_argument('--independent-builds',action='store_true');ap.add_argument('--case',choices=list(CASES),action='append')
    ap.add_argument('--changed-since', help='Conservative local-feedback selection from an exact Git ref')
    ap.add_argument('--selection-only', action='store_true')
    ap.add_argument('--check-selection', metavar='GROUP', help='Preflight an existing work-unit decision; execute no science')
    args=ap.parse_args()
    if args.check_selection:
        try:
            print(json.dumps(require_selection(os.environ.get('SWAP5_TEST_SELECTION_RECORD'), args.check_selection), indent=2))
        except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
            ap.error(str(exc))
        return
    selected = None
    if args.changed_since:
        if args.case or args.benchmark or args.audit_build or args.audit_closures:
            ap.error('--changed-since cannot be combined with manual/broad selection')
        selected = select_changes(changed_since(args.changed_since))
        print(json.dumps(selected, indent=2), flush=True)
        if args.selection_only: return
        if selected['status'].startswith('BLOCKED'): ap.error('reconcile unresolved dependencies in the owning work-unit before execution')
        if not selected['cases']: return
        args.case = selected['cases']
    elif args.selection_only:
        ap.error('--selection-only requires --changed-since')
    if args.benchmark or args.audit_build or args.audit_closures or (args.case and set(args.case) & {'accepted_heat', 'low_air_physical'}):
        try: require_selection(os.environ.get('SWAP5_TEST_SELECTION_RECORD'), 'modular_broad')
        except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc: ap.error(str(exc))
    if args.repeat < 1: ap.error("repeat must be positive")
    if args.list:
        print(json.dumps({'default_cases':DEFAULT_CASES,'cases':CASES,'claim':'feedback only; not admission selection'},indent=2));return
    if not args.output: ap.error('--output is required unless --list')
    out=Path(args.output).resolve(); s=Session(out)
    s.share_modules=not (args.independent_builds or args.benchmark)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    audit={}
    for name,path in (COMPONENTS.items() if args.audit_build or args.audit_closures else []):
        closure,direct=DEP.strict_closure(ROOT,[path],[STUB])
        audit[name]={'target':path,'sources':relative(closure),'source_count':len(closure), 'direct':direct,
                     'source_sha256':{p:sha(ROOT/p) for p in relative(closure)},'build_seconds':'UNKNOWN',
                     'science_scope':'compile/link probe only; not physical qualification'}
        if args.audit_build:
            build=out/f'audit-{name}';build.mkdir();start=time.perf_counter();events=[];objects=[]
            for i,p in enumerate(closure):
                obj=build/f'{i}.o';_,event=s.command([s.compiler,*COMMON,'-O0','-J',str(build),'-I',str(build),'-c',str(p),'-o',str(obj)],build,'audit-compile');objects.append(obj);events.append(event)
            probe=build/'probe.f90';mod=DEP.MODULE_RE.findall((ROOT/path).read_text())[0]
            probe.write_text(f'program probe\nuse {mod}\nimplicit none\nend program\n')
            externals=[ROOT/'src/legacy/b1_10_port/headcalc.f90'] if STUB in relative(closure) else []
            probe_exe=build/('probe.exe' if os.name=='nt' else 'probe')
            _,event=s.command([s.compiler,*COMMON,'-O0','-J',str(build),'-I',str(build),str(probe),*map(str,externals+objects),'-o',str(probe_exe)],build,'audit-link')
            _,execute=s.command([str(probe_exe)],build,'audit-run')
            audit[name].update(build_seconds=time.perf_counter()-start,compile_seconds=sum(e['wall_seconds'] for e in events),link_seconds=event['wall_seconds'],compiler_requests=len(closure)+1,link_probe='PASS',external_sources=list(map(str,externals)))
        write(out/'AUDIT.json',audit)
    records=[];cases=list(dict.fromkeys(args.case)) if args.case else (['mvg','boesten','accepted_heat'] if args.benchmark else DEFAULT_CASES)
    for round_index in range(args.repeat if args.benchmark else 1):
        for broad in ([True,False] if round_index%2==0 else [False,True]) if args.benchmark else [False]:
            for case in cases:
                for opt in (0,2):
                    r=s.execute(case,opt,broad=broad);r.update(round=round_index,build='cold');records.append(r)
                    write(out/'RESULTS.json',{'head':head,'audit':audit,'records':records,'events':s.events})
                    print(json.dumps({k:r[k] for k in ['case','optimization','route','total_seconds','compiler_requests']}),flush=True)
                    if args.benchmark and not broad:
                        warm=s.execute(case,opt,reuse=True);warm.update(round=round_index,build='warm_same_transaction');records.append(warm)
                        if warm['stdout_sha256']!=r['stdout_sha256']:raise RuntimeError('warm output drift')
        for case in cases:
            group=[r for r in records if r['case']==case and r['round']==round_index]
            if len({r['stdout_sha256'] for r in group})!=1:raise RuntimeError(f'O0/O2/route output drift: {case}')
        write(out/'RESULTS.json',{'head':head,'audit':audit,'records':records,'events':s.events,'status':'PASS'})
    print('MODULAR_PRODUCTION_DRIVERS=PASS',flush=True)
if __name__=='__main__':main()
