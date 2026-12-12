"""Read original source and existing refusal bytes; never compile or run a model.

This is a source/ownership audit, not a substitute for missing observations.
Closed Science07 and Energy52 owners are not invoked at this work unit's HEAD.
"""
from pathlib import Path
import argparse
import hashlib
import io
import json
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = 'ff7b049927e3fd0c542d8b4db1aa960f65a0c7af'
RAW = 'fffd066361d6cd2621e82354d119f16c286803f3'
RAW_PATH = ('integration/nomacro-science07/'
            'SCIENCE07_ORIGINAL_LOCAL_RESIDUAL_ENERGY_AND_INTERNAL_REFUSAL_RAW_V1.zip')
RAW_SHA = '0bc7e5819bdbdc1cba68cd11abecc2b85ac9f9c4c30e084ee35a53849aba460d'
SOURCE_SHA = '1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
UNITS = ['headcalc.f90', 'soilwater.f90', 'swap.f90', 'timecontrol.f90',
         'boundtop.f90', 'variables.f90', 'MOD_MvG_functions.f90',
         'MOD_drainage.f90', 'drainage.f90', 'divdra.f90', 'rootextraction.f90']


def sha(body):
    return hashlib.sha256(body).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def text(body):
    return body.replace(b'\r', b'').decode('cp1252')


def disabled_dec(body):
    """The selected provider disables only these original optional DEC blocks."""
    result, dropping = [], False
    allowed = {'!dec$ if defined (with_sss)', '!dec$ if defined (with_animo)',
               '!dec$ if (linux==0)'}
    for line in text(body).splitlines(keepends=True):
        token = line.strip().lower()
        if token.startswith('!dec$ if'):
            assert token in allowed and not dropping, token
            dropping = True
        elif token == '!dec$ end if':
            assert dropping
            dropping = False
        elif not dropping:
            result.append(line)
    assert not dropping
    return ''.join(result)


def ordered(source, *tokens):
    position = 0
    for token in tokens:
        at = source.find(token.lower(), position)
        assert at >= 0, token
        position = at + len(token)


def original_source(provider):
    raw = (provider/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP').read_bytes()
    assert sha(raw) == SOURCE_SHA
    sources, inventory = {}, {}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for unit in UNITS:
            original = z.read('SWAP/'+unit)
            selected = (provider/'build/swap-selected'/unit).read_bytes()
            inverse = disabled_dec(original) if unit in ('soilwater.f90', 'swap.f90') else text(original)
            assert inverse == text(selected), unit
            sources[unit] = text(selected).lower()
            inventory[unit] = dict(original_member='SWAP/'+unit,
                                   original_sha256=sha(original),
                                   selected_sha256=sha(selected),
                                   original_bytes_equal=original == selected,
                                   only_declared_disabled_DEC_blocks_and_CR_normalization=True)
    return sources, inventory


def source_obligations(s):
    """Narrow source landmarks; the versioned ownership matrix supplies reasoning.

    These are deliberately not advertised as a general Fortran dataflow proof.
    The exact complete unit hashes accompany every result.
    """
    head = s['headcalc.f90']
    ordered(head, '!  reset conductivities', 'k(i) = hconduc',
            'kmean(numnod+1) = k(numnod)', 'call vector_f(1, hgrad)',
            'do numbit = 1, maxit1', 'dimoca(i) = moiscap', 'call jacobian_f()')
    ordered(head, '!  convergence could not been reached',
            'if (.not.fldtmin) then', 'h(j)     = hm1(j)',
            'theta(j) = thetm1(j)', 'gwl             = gwlm1',
            'pond            = pondm1', 'fldecdt = .true.', 'return')
    ordered(head, 'if (swkimpl == 1) then\n            call rootextraction(2)',
            'k(i) = hconduc', 'call vector_f(2, hgrad)')
    swap = s['swap.f90']
    ordered(swap, 'if (swcrop == 1) call rootextraction(2)',
            'call boundbottom', 'do while(fldtreduce)', 'call drain(2)',
            'if (.not.fldecdt) call soilwater(2)',
            'if (fldecdt .or.', 'call soilwaterstatevar(2)',
            'call timecontrol(5)', 'end do', 'call soilwater(3)',
            'call integral(3)', 'call soiltemperature(2)')
    retry = swap[swap.index('do while(fldtreduce)'):swap.index('call soilwater(3)')]
    assert 'rootextraction' not in retry
    ordered(s['timecontrol.f90'], 'case (5)', 'if (fldecdt) then',
            'dt = dt / fact_dt_fldect', 'fldecdt = .false.', 'return')
    ordered(s['MOD_drainage.f90'], 'subroutine drain(itask)', 'case(1)',
            'if (itask == 2) call drainage', 'case(2)')
    ordered(s['divdra.f90'], 'qdra(1:nrlevs,1:numnod) = 0.0d0',
            'if (flnoflux) return', 'khor(1:numnod) = ksatcp')
    top = s['boundtop.f90']
    ordered(top, 'flrunoff = .false.', 'qmplatss = 0.0d0',
            'h0max    = pondmx', 'k1atm = hcomean', 'q0 =',
            'ftoph    = .true.', 'kmean(1) = k1atm')
    return dict(exact_source_landmark_checks='PASS',
                general_Fortran_control_flow_or_alias_proof=False,
                original_caller_restores_before_timestep_reduction=True,
                original_caller_root_recalculation_inside_retry_loop=False,
                SWKIMPL1_trial_calls_mutable_root_extraction=True)


def retained_observations():
    raw = git('show', RAW+':'+RAW_PATH)
    assert sha(raw) == RAW_SHA
    contexts = []
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        manifest = json.loads(z.read('MANIFEST.json'))['files']
        assert set(z.namelist()) == set(manifest) | {'MANIFEST.json'}
        for name, pin in manifest.items():
            body = z.read(name)
            assert len(body) == pin['bytes'] and sha(body) == pin['sha256'], name
        for opt, version in [('O0', 'v4'), ('O2', 'v2')]:
            folder = f'{opt}/{opt}-forced-{version}/original/'
            swp = z.read(folder+'swap.swp')
            switches = {k.upper(): int(v) for k, v in re.findall(
                r'^\s*(SW\w+)\s*=\s*([-+]?\d+)\b', text(swp), re.M | re.I)}
            required = dict(SWMACRO=0, SWBOTB=6, SWDRA=1, SWSOPHY=0,
                            SWKIMPL=0, SWFROST=0, SWHYST=0, SWCROP=1)
            assert all(switches[k] == v for k, v in required.items())
            assert switches.get('SWTILL', 0) == 0
            record = z.read(folder+'science07-inner-rollback.txt')
            values = record.decode().split()
            assert values[0] == 'INNER_ROLLBACK'
            assert int(values[4]) == int(values[5]) == 1466352
            assert values[6] == '0' and values[7:11] == ['T']*4
            assert values[12:16] == ['T']*4
            after = [n for n in manifest if n.startswith(folder+'science07-after-')]
            assert len(after) == 1
            before = after[0].replace('science07-after-', 'science07-before-')
            assert z.read(before) == z.read(after[0])
            dirty = z.read(folder+'science07-rejected-trial.txt').decode().split()
            assert float(dirty[4]) > 0 and float(dirty[5]) > 0
            contexts.append(dict(optimization=opt, input_member=folder+'swap.swp',
                input_sha256=sha(swp), explicit_switches=required,
                tillage_switch_absent_default_inactive='SWTILL' not in switches,
                inner_record_member=folder+'science07-inner-rollback.txt',
                inner_record_sha256=sha(record), native_bytes=1466352,
                native_before_after_exact=True, primary_h_theta_gwl_pond_exact=True,
                actual_trial_max_head_change=dirty[4],
                actual_trial_max_water_content_change=dirty[5],
                observed_k_max_change=values[11],
                kmean_dimoca_top_private_root_private_full_observation=False))
    return dict(data_commit=RAW, path=RAW_PATH, sha256=sha(raw), bytes=len(raw),
                all_manifest_members_read_and_hashed=len(manifest), contexts=contexts,
                original_failed_or_superseded_records_preserved=True)


def boundary():
    changed = git('diff', '--name-only', BASE, 'HEAD').decode().splitlines()
    assert all(n.startswith(('tests/nomacro_science53/',
                             'integration/nomacro-science53/')) or
               n in ['app/soil_energy53/root_revalidation.f90',
                     '.github/workflows/nomacro-science53.yml'] for n in changed), changed
    assert git('rev-parse', 'HEAD:src') == git('rev-parse', BASE+':src')
    return dict(actual_head=git('rev-parse', 'HEAD').decode().strip(), baseline=BASE,
                current_tracked_change_paths=changed, all_old_paths_literal=True,
                production_src_tree=git('rev-parse', 'HEAD:src').decode().strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sources, inventory = original_source(args.provider)
    result = dict(schema='SCIENCE53_SOURCE_AND_RETAINED_REFUSAL_AUDIT_V1',
        actual_source=git('rev-parse', 'HEAD').decode().strip(),
        status='BOUNDED_SOURCE_AUDIT_AND_UNCHANGED_RAW_READBACK_PASS',
        boundary=boundary(), original_archive_sha256=SOURCE_SHA,
        source_inventory=inventory, obligations=source_obligations(sources),
        retained_observations=retained_observations(),
        new_primary_state_or_cache_observations=False,
        compiler_executions=0, model_executions=0,
        whole_private_state_rollback_qualified=False,
        SWKIMPL1_root_cache_retry_qualified=False,
        actual_B1_numerical_defect_established=False,
        excluded_pair_actual_selections=0,
        historical_scientific_equivalence='NOT_QUALIFIED')
    args.output.write_bytes((json.dumps(result, indent=2, ensure_ascii=True)+'\n').encode())
    print(result['status'], 'contexts=2, compiler=0, model=0')


if __name__ == '__main__':
    main()
