"""Read exact original source and retained science; no compiler or model calls.

Landmark checks support the accompanying human ownership argument. They are
not a general Fortran control-flow, alias, or all-profile rollback proof.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA = '1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
ENERGY = ('b488b39acf365a54e43f3fe1764042235a83919c',
          'integration/nomacro-energy52/AUDIT/ENERGY52_SCIENCE_CLOSURE_V1.zip',
          '56ef8973bb08fcd01985a0d149a6067bd0cfa76e75ea153f36381fc704a39aba')
UNITS = ('RWU_micro.f90', 'rootextraction.f90', 'oxygenstress.f90', 'headcalc.f90')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def ordered(s, *tokens):
    at = 0
    for token in tokens:
        pos = s.find(token.lower(), at)
        assert pos >= 0, token
        at = pos + len(token)


def code(s):
    return '\n'.join(x.split('!', 1)[0].strip().lower() for x in s.splitlines())


def tail_invariant(source):
    """The extra convergence element is initialized zero, never trial-written.

    Only the literal audited original allocation/update forms are accepted.
    Any additional delX occurrence, alias, or call actual requires new review.
    """
    s = code(source)
    uses = [x for x in s.splitlines() if re.search(r'\bdelx\b', x)]
    expected = [
        'real(8), dimension(:), allocatable, save  :: delx',
        'if (allocated(delx))   deallocate(delx);   allocate (delx(neq));    delx   = 0.0d0',
        'delx(j) = -b/(-q(j)-s(j)*con)', 'delx(j) = 0.0d0',
        'delx(j) = -b/(-q(j)-s(j)*con)',
        'x(1:neq1) = x(1:neq1) + delx(1:neq1)',
        'errx = sum(dabs(delx(1:neq)))', 'delx(1:neq1) = x(1:neq1)',
        'delx(j) = -b/(1.0d0 + q(j)*con)', 'delx(j) = 0.0d0',
        'delx(j) = -b/(1.0d0 + q(j)*con)',
        'x(1:neq1) = x(1:neq1) + delx(1:neq1)',
        'errx = sum(dabs(delx(1:neq)))']
    norm = lambda x: re.sub(r'\s+', '', x)
    assert list(map(norm, uses)) == list(map(norm, expected)), uses
    ordered(s, 'neq  = it + 1', 'neq1 = it', 'size(jlayer) /= neq1',
            'allocate (delx(neq));    delx   = 0.0d0')
    fun = s[s.index('function myfun (xp)'):s.index('end function myfun')]
    assert fun.count('do j = 1, neq1') == 5
    assert fun.count('errx = sum(dabs(delx(1:neq)))') == 2
    return dict(extra_element='delX(Neq), Neq=Neq1+1',
                allocation_initializes_all_elements_zero=True,
                changed_active_count_reallocates_and_zeroes=True,
                trial_writes_only_active_prefix=True,
                extra_element_zero_under_unmodified_original_call_graph=True,
                injected_tail_poison_is_not_an_original_reachable_trial=True,
                numerical_defect_established=False)


def checks(s):
    tail = tail_invariant(s['RWU_micro.f90'])
    root = s['rootextraction.f90'].lower()
    oxygen = s['oxygenstress.f90'].lower()
    head = s['headcalc.f90'].lower()
    ordered(head, 'if (swkimpl == 1) then\n            call rootextraction(2)')
    ordered(root, 'oxygen: do node = 1, noddrz', 'call oxygenstress(node, alpwet(node))')
    ordered(oxygen, 'if (ini) then', 'call calc_ini_pars (numnod)', 'ini = .false.',
            'gas_filled_porosity < 1.d-4', 'c_top(node+1) = c_macro',
            'if (node == 1) then', 'c_top(1) = o2_atmosphere',
            'ctopnode = c_top(node)', 'c_top(node+1) = c_macro')
    return dict(delX_tail=tail,
                oxygen_chain='Ascending node traversal rebuilds the active c_top chain: saturated nodes write zero downstream; aerated node1 writes atmospheric upstream.',
                oxygen_initialization='ini and six per-node hydraulic coefficient arrays are persistent configuration; no assertion of safe reinitialization across changed soil profiles.',
                numerical_workspace='RWU active jLayer/Pav/X/Q/S/Phiav prefixes assigned before nonlinear solve; inactive tails are not accepted physical inventories.',
                accepted_derived_outputs='qrot/qpotrot/root pressure and flux outputs can be trial-written when SWKIMPL=1; not covered by four-primary restore.',
                implicit_micro_or_oxygen_revalidation_qualified=False,
                SWKIMPL0_scope='The audited HeadCalc trial edge does not call RootExtraction when SWKIMPL=0; not a claim about all transitive model state.')


def main(provider, output):
    assert not git('status', '--porcelain'), 'Freeze and commit the actual reader before execution'
    original = (provider/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP').read_bytes()
    assert sha(original) == SOURCE_SHA
    sources, inventory = {}, {}
    with zipfile.ZipFile(io.BytesIO(original)) as z:
        for unit in UNITS:
            b = z.read('SWAP/'+unit)
            selected = (provider/'build/swap-selected'/unit).read_bytes()
            assert b.replace(b'\r', b'') == selected.replace(b'\r', b'')
            sources[unit] = b.replace(b'\r', b'').decode('cp1252')
            inventory[unit] = dict(member='SWAP/'+unit, original_sha256=sha(b),
                                   selected_sha256=sha(selected), bytes=len(b))
    findings = checks(sources)
    negative = []
    for label, bad in (
        ('missing full initialization', sources['RWU_micro.f90'].replace('delX   = 0.0d0', 'delX(1:Neq1) = 0.0d0')),
        ('new trial tail write', sources['RWU_micro.f90'].replace('end function myFun', 'delX(Neq) = 1.0d0\nend function myFun')),
    ):
        try:
            tail_invariant(bad)
        except AssertionError:
            negative.append(dict(control=label, rejected=True))
        else:
            raise AssertionError('False tail-invariance accepted: '+label)
    ref, path, pin = ENERGY
    b = git('show', ref+':'+path)
    assert sha(b) == pin
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        assert z.testzip() is None
        manifest = json.loads(z.read('MANIFEST.json'))
        for name, row in manifest['files'].items():
            body = z.read(name)
            assert len(body) == row['bytes'] and sha(body) == row['sha256'], name
        closure = json.loads(z.read('CLOSURE.json'))
    report = dict(schema='SCIENCE54_SOURCE_OWNERSHIP_AND_REUSED_ENERGY_AUDIT_V1',
                  actual_reader_source=git('rev-parse', 'HEAD').decode().strip(),
                  actual_reader_sha256=sha(Path(__file__).read_bytes()),
                  original_archive_sha256=SOURCE_SHA, original_units=inventory,
                  findings=findings, falsifications=negative,
                  inherited_energy=dict(data=ref, path=path, sha256=pin,
                                        all_manifest_members_read=True, closure=closure),
                  compiler_executions=0, model_executions=0,
                  original_B1_numerical_defect_established=False,
                  whole_SWAP_energy_qualified=False,
                  universal_private_water_crop_rollback_qualified=False,
                  historical_scientific_equivalence='NOT_QUALIFIED',
                  SWTILL1_with_SWBOTB9_excluded=True, excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(report, indent=2, ensure_ascii=True)+'\n').encode())
    print(json.dumps({k:v for k,v in report.items() if k not in ('inherited_energy', 'original_units', 'findings')}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    main(a.provider, a.output)
