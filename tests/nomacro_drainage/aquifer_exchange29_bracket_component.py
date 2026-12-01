"""Actual generated inverse and observed-clock numerical component, zero model days."""
from contextlib import ExitStack
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'app/hybrid_water'), str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface')]
import daily_host as host
from experimental_project import load
from ria12_aquifer_bracket_trial import POLICY, MODULE, source
from ria12_aquifer_terminal_water import POLICY as OLD
from aquifer_exchange29_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def inverse(before, after, name):
    eol = b'\r\n' if after.count(b'\r\n') == after.count(b'\n') else b'\n'
    def remove(line):
        nonlocal after
        needle = eol + line.encode() + eol
        assert after.count(needle) == 1, (name, line)
        after = after.replace(needle, eol, 1)
    if name == 'headcalc.f90':
        for line in ['   use ' + MODULE + ',only:aq_mass_limited,aq_mark', '   use variables,only:ivolbeg',
                     '   aq_mass_limited=.false.', '      aq_mass_limited=.false.',
                     '         call aq_mark(flnonconv,1d-10*(t1900-budget_start+dt),ivolbeg)']: remove(line)
    elif name == 'timecontrol.f90':
        for line in ['   use ' + MODULE + ',only:aq_next_trial,aq_clear', '   if(task==1.or.task==3)call aq_clear()']: remove(line)
        needle = b'            call aq_next_trial(dt,fact_dt_fldect)'; assert after.count(needle) == 1
        after = after.replace(needle, b'            dt=dt/fact_dt_fldect', 1)
        assert b'dt<=8d0*spacing(t1900).or.t1900+dt<=t1900' in after
        assert b'dt = max(dt, dsqrt(dtmin*dtmax))' in after
    elif name == 'macropore.f90':
        remove('      use ' + MODULE + ',only:aq_assert_inactive'); remove('      call aq_assert_inactive()')
    assert before == after, name


def main():
    p = argparse.ArgumentParser()
    for name in ['reference-work', 'inputs', 'build-root', 'output']: p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args(); a.build_root.mkdir(); a.output.mkdir()
    git = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    records = []; real = subprocess.run
    for case in ['soil-transfer', 'box-release']:
        emitted = {}
        for label, policy in [('original', OLD), ('bracket', POLICY)]:
            project = load(a.inputs / case, original_output=True, water_polish_policy=policy)
            target = a.build_root / (case + '-' + label); target.mkdir()
            def no_compiler(command, *args, **kwargs):
                assert Path(command[0]).name.lower() in ['git', 'git.exe'], command[0]
                return real(command, *args, **kwargs)
            subprocess.run = no_compiler
            try:
                q = host.build(a.reference_work, target, budget_retry=True, shared_pond_transfer=False, refresh_macro_final=False,
                               runtime_checkpoint=True, donor_opt='O0', kernel_opt='O0', project=project, source_only=True)
            finally: subprocess.run = real
            assert q['compiler_executions'] == q['model_executions'] == 0 and not list(target.glob('*.o'))
            (target / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
            emitted[label] = (target, q, project.case)
        before, after = emitted['original'], emitted['bracket']
        assert before[2] != after[2]
        assert set(after[1]['generated']) == set(before[1]['generated']) | {MODULE + '.f90'}
        changed = []
        for name in before[1]['generated']:
            old, new = (before[0] / name).read_bytes(), (after[0] / name).read_bytes()
            if old != new:
                assert name in ['headcalc.f90', 'timecontrol.f90', 'macropore.f90']; inverse(old, new, name); changed.append(name)
        assert set(changed) == {'headcalc.f90', 'timecontrol.f90', 'macropore.f90'}
        for field in ['donor_flags', 'unchanged_donor_objects', 'donor_modules', 'ttutil_modules', 'ttutil_library']:
            assert before[1][field] == after[1][field], field
        records.append(dict(case=case, changed_generated_files=sorted(changed), additional_module=MODULE,
                            whole_original_generated_inverse_and_flags_SDK_exact=True, compiler_executions=0, model_executions=0))
    with ExitStack() as stack:
        original = Archive(GitArchiveSource(R, head), 'AQUIFER_EXCHANGE29_ORIGINAL_CLOCK_OBSERVATION_UBUNTU_O0_V1', stack)
        trace = original.get('observations/original-cold-gdb-observation/original-candidate-terms.jsonl')
        record = json.loads(trace.splitlines()[0]); fields = record['original_candidate_scalars']
        upper = struct.unpack('<d', bytes.fromhex(fields['dt']['raw_little_endian_hex']))[0]
        factor = struct.unpack('<d', bytes.fromhex(fields['fact_dt_fldect']['raw_little_endian_hex']))[0]
        stock = struct.unpack('<28d', bytes.fromhex(record['actual_original_28_double_terms_hex']))[16]
    def literal(value):
        return "transfer(int(z'" + struct.pack('>d', value).hex() + "',int64),0d0)"
    driver = a.build_root / 'component.f90'; module = a.build_root / (MODULE + '.f90')
    module.write_text(source(), encoding='cp1252')
    text = '''program observed_bracket_component
use iso_fortran_env,only:int64
use hybrid_aquifer_trial_bracket
implicit none
real(8)::upper,dt,factor,stock,limit,values(3)
character(32)::mode
upper=UPPER_VALUE
factor=FACTOR_VALUE
stock=STOCK_VALUE
limit=1d-10*upper
call get_command_argument(1,mode)
call aq_mark(.true.,limit,stock)
if(.not.aq_mass_limited)error stop 'Original observed precision regime not selected'
dt=upper
call aq_next_trial(dt,factor)
values(1)=dt
if(trim(mode)=='active')then
  call aq_assert_inactive()
  error stop 'Active transient state incorrectly accepted'
endif
call aq_mark(.false.,limit,stock)
call aq_next_trial(dt,factor)
values(2)=dt
call aq_assert_inactive()
call aq_next_trial(dt,factor)
values(3)=dt
call aq_assert_inactive()
call aq_mark(.true.,limit,stock)
call aq_next_trial(dt,factor)
call aq_clear()
call aq_assert_inactive()
open(unit=21,file='actual-original-observation-derived-sequence.bin',access='stream',form='unformatted',status='new')
write(21)values
close(21)
write(*,'(a)')'OBSERVED_NUMERIC_BRACKET_ENDPOINT_AND_NATIVE_RESET_COMPONENT_PASS'
end program
'''
    for key, value in [('UPPER_VALUE', upper), ('FACTOR_VALUE', factor), ('STOCK_VALUE', stock)]: text = text.replace(key, literal(value))
    driver.write_text(text, encoding='cp1252'); executable = a.build_root / ('component.exe' if os.name == 'nt' else 'component')
    compiler = shutil.which('gfortran'); assert compiler
    command = [compiler, '-O0', '-fcheck=all', '-ffpe-trap=invalid,zero,overflow', '-ffp-contract=off',
               '-ffree-line-length-none', str(module), str(driver), '-o', str(executable)]
    child = subprocess.run(command, cwd=a.build_root, capture_output=True, timeout=60)
    (a.output / 'compile.stdout').write_bytes(child.stdout); (a.output / 'compile.stderr').write_bytes(child.stderr); child.check_returncode()
    outcomes = {}
    for mode in ['ordinary', 'active']:
        child = subprocess.run([str(executable), mode], cwd=a.build_root, capture_output=True, timeout=10)
        (a.output / (mode + '.stdout')).write_bytes(child.stdout); (a.output / (mode + '.stderr')).write_bytes(child.stderr)
        outcomes[mode] = dict(returncode=child.returncode, stdout_sha256=SHA(child.stdout), stderr_sha256=SHA(child.stderr))
        if mode == 'ordinary': assert child.returncode == 0 and not child.stderr and b'COMPONENT_PASS' in child.stdout
        else: assert child.returncode != 0 and b'Active aquifer retry bracket cannot cross native boundary' in child.stderr
    actual = (a.build_root / 'actual-original-observation-derived-sequence.bin').read_bytes()
    lower = upper / factor; expected = struct.pack('<3d', 0.5 * (upper + lower), lower, lower / factor)
    assert actual == expected and lower < struct.unpack('<3d', actual)[0] < upper
    q = dict(status='TWO_ACTUAL_SOURCE_INVERSES_AND_OBSERVED_CLOCK_BRACKET_ORIGINAL_ENDPOINT_NATIVE_TRANSIENT_RESET_COMPONENT_PASS_ZERO_MODEL_DAYS',
             actual_source=head, actual_controller_sha256=SHA(Path(__file__).read_bytes()), contexts=records,
             original_GDB_trace_sha256=SHA(trace), component_driver_sha256=SHA(driver.read_bytes()),
             component_module_sha256=SHA(module.read_bytes()), actual_compiler_sha256=SHA(Path(compiler).read_bytes()),
             actual_component_executable_sha256=SHA(executable.read_bytes()), component_compile_command=command,
             original_observed_dt=upper, original_observed_reduction_factor=factor, actual_sequence_sha256=SHA(actual),
             exact_original_factor_endpoint_retained=True, active_native_transient_state_refused=True,
             outcomes=outcomes, compiler_executions=1, numerical_component_executions=2, physical_model_days=0,
             original_nonlinear_water_chemical_event_and_clock_criteria_relaxed=False, canonical_admission=False)
    (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    print(q['status'], flush=True)


if __name__ == '__main__': main()
