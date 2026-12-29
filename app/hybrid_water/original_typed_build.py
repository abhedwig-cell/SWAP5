"""Compile the shared Task2 service against authentic original-provider modules.

Promoted literal ARCH-MOD04 dependency/compile algorithm. This helper never
executes a model or supplies substitute physical module definitions.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

R = Path(__file__).resolve().parents[2]
MODULE = re.compile(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)', re.I | re.M)
USE = re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?([a-z]\w*)', re.I | re.M)
INTRINSICS = {'iso_fortran_env', 'iso_c_binding', 'ieee_arithmetic', 'ieee_exceptions', 'ieee_features', 'omp_lib'}
H = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
INTERFACE = 'typed-original-candidate-v1'
CONTINUOUS_INTERFACE = 'typed-original-continuous-mvg-v1'


def require_project(project, interface, budget_retry):
    if interface not in (INTERFACE,CONTINUOUS_INTERFACE):
        raise ValueError('Unknown explicit original hydraulic interface')
    if (project.macro or project.solute or project.age or not project.original_output
            or not project.input_directory or not budget_retry):
        raise ValueError('Typed original interface requires an explicit original-output water project')
    from active_tillage48_pond_polish import POLICY
    from experimental_project import inspect, one
    if project.water_polish_policy != POLICY:
        raise ValueError('Typed original interface requires the existing strict linear-pond numerical policy')
    config = inspect(project.input_directory)
    selected = config['selectors']
    allowed_bottoms = (7,) if interface == CONTINUOUS_INTERFACE else (2,6)
    if interface == CONTINUOUS_INTERFACE and selected['SWFROST'] != 0:
        raise ValueError('Continuous original interface requires unfrozen hydraulics')
    if (config['boundary']['SWBOTB'] not in allowed_bottoms or any(selected[k] != 0 for k in
            ('SWMACRO','SWKIMPL','SWSOPHY','SWSNOW','SWHYST')) or selected['SWHEA'] not in (0,1)):
        raise ValueError('Typed original interface outside the initial qualified physical owner boundary')
    text = (Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252')
    number = r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[EeDd][+-]?\d+)?'
    resistance = float(one(text,'RSRO',number).replace('D','E').replace('d','e'))
    exponent = float(one(text,'RSROEXP',number).replace('D','E').replace('d','e'))
    if not math.isfinite(resistance) or not 1e-3 <= resistance <= 1.0 or exponent != 1.0:
        raise ValueError('Typed original interface requires the original linear runoff relation')


def source_inventory():
    """Current complete selected production source surface, no fixture providers."""
    # A source-only inventory uses the same module graph as the actual compiler.
    # The complete compiled map is also checked after construction below.
    return {path.relative_to(R).as_posix():H(path) for path in
        [Path(__file__),R/'app/hybrid_water/original_trial_receipt.f90',
         R/'app/hybrid_water/original_trial_receipt_build.py',R/'app/hybrid_water/hybrid_step_budget.f90']}


def prepare_application(reference, output, common, opt, patched, source_only=False, reuse_record=None, *, interface=INTERFACE):
    """Connect the existing normal donor build to its actual shared Task2 objects."""
    reference, output = Path(reference),Path(output)
    from original_trial_receipt_build import render_candidate_kernel
    kernel=output/'original_trial_receipt_kernel.f90'
    derivation=render_candidate_kernel(output/'hybrid_step_budget.f90' if (output/'hybrid_step_budget.f90').exists()
                                       else R/'app/hybrid_water/hybrid_step_budget.f90',kernel)
    adapter=output/'original_trial_receipt.f90'
    adapter.write_bytes((R/'app/hybrid_water/original_trial_receipt.f90').read_bytes())
    if interface == CONTINUOUS_INTERFACE:
        body=adapter.read_text()
        marker='logical, parameter :: continuous_constitutive = .false.'
        assert body.count(marker)==1
        adapter.write_text(body.replace(marker,'logical, parameter :: continuous_constitutive = .true.',1))

    # One existing state owner, separate compilation unit. Compiling the whole
    # swap program here would require process modules compiled later; keeping
    # its module there as well would define the accepted window state twice.
    swap=output/'swap.f90';swap_text=swap.read_text(encoding='cp1252')
    window=re.match(r'(?ms)^module hybrid_day_window\b.*?^end module hybrid_day_window[^\n]*\n',swap_text)
    assert window is not None
    window_source=output/'hybrid_day_window.f90'
    window_source.write_text(window.group(),encoding='cp1252')
    swap.write_text(swap_text[window.end():],encoding='cp1252')
    assert not re.search(r'(?mi)^module hybrid_day_window\b',swap.read_text(encoding='cp1252'))
    patched.insert(0,'hybrid_day_window')
    soil=output/'soilwater.f90'
    original=soil.read_bytes() if 'soilwater' in patched else (reference/'build/swap-selected/soilwater.f90').read_bytes()
    text=original.decode('cp1252').replace('\r\n','\n')
    pattern=r'(?mi)^([ \t]*)call[ \t]+headcalc[ \t]*(?:\(\))?[ \t]*$'
    assert len(re.findall(pattern,text))==1,'Unknown original SoilWater service entry'
    text=re.sub(pattern,r'\1call run_original_task2_with_receipt()',text)
    headers=list(re.finditer(r'(?mi)^module[ \t]+MOD_SoilWater[ \t]*\n',text))
    assert len(headers)==1,'Unknown original SoilWater module header'
    end=headers[0].end()
    text=text[:end]+'  use original_trial_receipt, only: run_original_task2_with_receipt\n'+text[end:]
    soil.write_text(text,encoding='cp1252')
    if 'soilwater' not in patched:patched.append('soilwater')
    assert 'headcalc' in patched,'Expected replaced original hydraulic object'
    # Identity describes the literal production bytes, not a discarded donor
    # injection. The actual object comes from build_task2's source-bound closure.
    (output/'headcalc.f90').write_bytes((R/'src/legacy/b1_10_port/headcalc.f90').read_bytes())
    result=dict(interface=interface,sources=source_inventory(),
        generated_sources={p.name:H(p) for p in (kernel,adapter,window_source)},
        original_soilwater_sha256=hashlib.sha256(original).hexdigest(),
        compiled_soilwater_sha256=H(soil),physical_kernel_derivation=derivation,
        HeadCalc_source_injected=False,qualified_or_admitted_by_builder=False)
    result['existing_original_heat_owner_changed_or_new_heat_admission']=False
    result['constitutive_policy']='existing-continuous-MvG' if interface==CONTINUOUS_INTERFACE else 'original-legacy-physical-owner'
    result['conductivity_iteration']='consistent-provider' if interface==CONTINUOUS_INTERFACE else 'existing-original-policy'
    result['legacy_discontinuous_or_frozen_K_trajectory_equivalence_claim']=False
    if source_only:
        return result,[]
    closure=output/'typed-soil-water'
    compiled=build_task2(reference,closure,opt,reuse_record)
    actual_objects=[Path(row['object']) for row in compiled['events']]
    head=[p for p in actual_objects if p.name.endswith('-headcalc.o')];assert len(head)==1
    subprocess.run([*common,'-c',str(window_source)],cwd=output,check=True)
    for source in (kernel,adapter):
        subprocess.run([*common,'-I'+str(closure),'-c',str(source)],cwd=output,check=True)
    result['typed_source_files']={row['source']:row['source_sha256'] for row in compiled['events']}
    result['compiler_sha256']=compiled['compiler_sha256']
    result['typed_flags']=compiled['flags']
    result['typed_closure_report_sha256']=H(closure/'ORIGINAL_TYPED_CLOSURE.json')
    result['native_artifacts']={p.relative_to(output).as_posix():H(p) for p in
        [*actual_objects,*closure.glob('*.mod'),output/'original_trial_receipt_kernel.o',output/'original_trial_receipt.o',output/'hybrid_day_window.o']}
    return result,[*actual_objects,output/'original_trial_receipt_kernel.o',output/'original_trial_receipt.o',output/'hybrid_day_window.o']


def validate_application(bundle, reference, project, metadata):
    if metadata is None:
        return
    require_project(project,metadata['interface'],True)
    if metadata['sources'] != source_inventory():
        raise ValueError('Typed original application source differs; rebuild without rebinding')
    for path,digest in metadata['typed_source_files'].items():
        if H(R/path)!=digest:raise ValueError('Typed original production source differs: '+path)
    if len(metadata['typed_source_files']) != 25:
        raise ValueError('Incomplete actual original Task2 source closure')
    for path,digest in {**metadata['generated_sources'],**metadata['native_artifacts']}.items():
        target=Path(bundle)/path
        if not target.resolve().is_relative_to(Path(bundle).resolve()) or H(target)!=digest:
            raise ValueError('Typed original build artifact differs: '+path)
    if metadata['HeadCalc_source_injected']:
        raise ValueError('Unexpected original typed HeadCalc source injection')


def build_task2(provider, output, opt='O0', reuse_record=None):
    from types import SimpleNamespace
    a = SimpleNamespace(provider=Path(provider), output=Path(output), opt=opt)
    if opt not in ('O0','O2'): raise ValueError('Explicit O0/O2 typed closure required')
    import user_prepare
    prepared = user_prepare.validate(a.provider)
    provider = a.provider.resolve()
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    fc = Path(shutil.which('gfortran'))
    module_dirs = [provider / 'build/swap-obj', provider / 'build/ttutil-obj']
    external = {m.stem.lower(): m for folder in module_dirs for m in folder.glob('*.mod')}
    providers, imports = {}, {}
    for path in sorted((R / 'src').rglob('*.f90')):
        source = path.read_text(encoding='utf-8')
        for name in MODULE.findall(source):
            key = name.lower()
            assert key not in providers, ('Duplicate module', key)
            providers[key] = path
        imports[path] = set(x.lower() for x in USE.findall(source)) - INTRINSICS
    ordered, active, seen, bindings = [], set(), set(), {}

    def visit(path):
        if path in seen:
            return
        assert path not in active, ('Module cycle', path)
        source = path.read_text(encoding='utf-8')
        assert not re.search(r'^\s*(?:#|include\b|submodule\b)', source, re.I | re.M)
        active.add(path)
        for name in sorted(imports[path]):
            if name in providers:
                if providers[name] != path:
                    visit(providers[name])
            else:
                assert name in external, ('Missing real original module', name, str(path))
                bindings[name] = {'path': str(external[name]), 'sha256': H(external[name])}
        active.remove(path)
        seen.add(path)
        ordered.append(path)

    visit(R / 'src/adapter/mod_b110_production_soil_water_task2.f90')
    visit(R / 'src/legacy/b1_10_port/headcalc.f90')
    flags = ['-' + a.opt, '-std=f2008', '-ffree-line-length-none', '-ffp-contract=off',
             '-fcheck=all', '-fbacktrace', '-ffpe-trap=invalid,zero,overflow', '-fopenmp',
             '-J' + str(out), '-I' + str(out), *['-I' + str(d) for d in module_dirs]]
    record = {'status': 'COMPILING', 'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip(),
        'optimization': a.opt,
        'compiler_sha256': H(fc), 'compiler_version': subprocess.check_output([fc, '--version']).decode(),
        'flags': flags, 'original_provider_prepared_sha256': H(provider / 'PREPARED.json'),
        'original_provider_status': prepared['status'], 'external_module_bindings': bindings,
        'fixture_globals_used': False, 'model_execution_claim': False, 'events': []}

    def save():
        (out / 'ORIGINAL_TYPED_CLOSURE.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')

    save()
    if reuse_record is not None:
        prior_path=Path(reuse_record).resolve()
        prior=json.loads(prior_path.read_text())
        assert prior['status']=='EXISTING_TYPED_SERVICE_COMPILES_WITH_REAL_ORIGINAL_MODULES_NO_MODEL_CLAIM'
        assert prior['compiler_sha256']==record['compiler_sha256'] and prior['compiler_version']==record['compiler_version']
        assert prior['optimization']==opt
        assert prior['external_module_bindings']==record['external_module_bindings']
        assert prior['original_provider_prepared_sha256']==record['original_provider_prepared_sha256']
        plain=lambda flags:[f for f in flags if not f.startswith(('-I','-J'))]
        assert plain(prior['flags'])==plain(record['flags']) and '-flto' not in flags
        assert [x.relative_to(R).as_posix() for x in ordered]==[row['source'] for row in prior['events']]
        assert all(H(R/row['source'])==row['source_sha256'] and H(row['object'])==row['object_sha256'] for row in prior['events'])
        record['reused_context_sha256']=H(prior_path)
        record['reused_source_head']=prior['source_head']
        record['reused_module_images']={p.name:H(p) for p in prior_path.parent.glob('*.mod')}
        for module in prior_path.parent.glob('*.mod'):shutil.copyfile(module,out/module.name)
        for row in prior['events']:
            obj=out/Path(row['object']).name;tick=time.monotonic();shutil.copyfile(row['object'],obj)
            record['events'].append(dict(source=row['source'],source_sha256=row['source_sha256'],object=str(obj),
                object_sha256=H(obj),compiler_invoked=False,copy_seconds=time.monotonic()-tick,
                original_actual_compilation=row))
        record.update(status='EXISTING_TYPED_SERVICE_COMPILES_WITH_REAL_ORIGINAL_MODULES_NO_MODEL_CLAIM',
            new_compiler_calls=0,reused_module_compile_count=len(ordered))
        save();return record
    for index, source in enumerate(ordered):
        obj = out / (str(index).zfill(3) + '-' + source.stem + '.o')
        cmd = [str(fc), *flags, '-c', str(source), '-o', str(obj)]
        start = time.monotonic()
        q = subprocess.run(cmd, cwd=out, capture_output=True, timeout=180,
            env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        row = dict(source=source.relative_to(R).as_posix(), source_sha256=H(source), object=str(obj),
                   argv=cmd, seconds=time.monotonic() - start, returncode=q.returncode,
                   stdout=q.stdout.decode(errors='replace'), stderr=q.stderr.decode(errors='replace'))
        if q.returncode == 0:
            row['object_sha256'] = H(obj)
        record['events'].append(row)
        save()
        if q.returncode:
            record['status'] = 'ACTUAL_ORIGINAL_MODULE_COMPILE_REFUSAL'
            save()
            print(source.name, row['stderr'][-3000:], flush=True)
            raise RuntimeError('Actual original Task2 compilation refused: '+row['source'])
    assert all(H(row['path']) == row['sha256'] for row in bindings.values())
    record['status'] = 'EXISTING_TYPED_SERVICE_COMPILES_WITH_REAL_ORIGINAL_MODULES_NO_MODEL_CLAIM'
    save()
    print(record['status'], len(ordered), flush=True)
    return record

