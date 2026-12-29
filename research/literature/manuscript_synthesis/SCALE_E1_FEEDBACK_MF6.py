"""Cross-check the scalar groundwater response with fresh MF6 WEL solves."""
import argparse
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path


def simulate(executable, workdir, capacitance, uptake_cm):
    # Unit area and saturated thickness. Half of C comes from storage,
    # half from horizontal conductance over the half-day stress period.
    well_rate = -uptake_cm / 100 / 0.5
    specific_storage = capacitance / 2
    inputs = {
        'mfsim.nam': '''BEGIN TIMING
  TDIS6 sim.tdis
END TIMING
BEGIN MODELS
  GWF6 gwf.nam model
END MODELS
BEGIN EXCHANGES
END EXCHANGES
BEGIN SOLUTIONGROUP 1
  IMS6 sim.ims model
END SOLUTIONGROUP''',
        'sim.tdis': '''BEGIN OPTIONS
  TIME_UNITS DAYS
END OPTIONS
BEGIN DIMENSIONS
  NPER 1
END DIMENSIONS
BEGIN PERIODDATA
  0.5 1 1
END PERIODDATA''',
        'sim.ims': '''BEGIN NONLINEAR
  OUTER_DVCLOSE 1e-11
  OUTER_MAXIMUM 30
END NONLINEAR
BEGIN LINEAR
  INNER_MAXIMUM 30
  INNER_DVCLOSE 1e-12
  INNER_RCLOSE 1e-12 STRICT
  LINEAR_ACCELERATION BICGSTAB
END LINEAR''',
        'gwf.nam': '''BEGIN OPTIONS
  SAVE_FLOWS
END OPTIONS
BEGIN PACKAGES
  DIS6 gwf.dis
  IC6 gwf.ic
  NPF6 gwf.npf
  STO6 gwf.sto
  WEL6 gwf.wel
  CHD6 gwf.chd
  OC6 gwf.oc
END PACKAGES''',
        'gwf.dis': '''BEGIN DIMENSIONS
  NLAY 1
  NROW 1
  NCOL 2
END DIMENSIONS
BEGIN GRIDDATA
  DELR
    CONSTANT 1
  DELC
    CONSTANT 1
  TOP
    CONSTANT 0.5
  BOTM
    CONSTANT -0.5
END GRIDDATA''',
        'gwf.ic': 'BEGIN GRIDDATA\n  STRT\n    CONSTANT 0\nEND GRIDDATA',
        'gwf.npf': f'BEGIN GRIDDATA\n  ICELLTYPE\n    CONSTANT 0\n  K\n    CONSTANT {capacitance:.17g}\nEND GRIDDATA',
        'gwf.sto': f'''BEGIN GRIDDATA
  ICONVERT
    CONSTANT 0
  SS
    CONSTANT {specific_storage:.17g}
  SY
    CONSTANT 0
END GRIDDATA
BEGIN PERIOD 1
  TRANSIENT
END PERIOD''',
        'gwf.wel': f'BEGIN DIMENSIONS\n  MAXBOUND 1\nEND DIMENSIONS\nBEGIN PERIOD 1\n  1 1 1 {well_rate:.17g}\nEND PERIOD',
        'gwf.chd': 'BEGIN DIMENSIONS\n  MAXBOUND 1\nEND DIMENSIONS\nBEGIN PERIOD 1\n  1 1 2 0.02\nEND PERIOD',
        'gwf.oc': '''BEGIN OPTIONS
  HEAD FILEOUT gwf.hds
END OPTIONS
BEGIN PERIOD 1
  SAVE HEAD LAST
  PRINT BUDGET LAST
END PERIOD''',
    }
    for name, content in inputs.items():
        (workdir / name).write_text(content + '\n')
    p = subprocess.run([str(executable)], cwd=workdir, capture_output=True, text=True)
    if p.returncode or 'Normal termination' not in p.stdout:
        raise RuntimeError(p.stdout + p.stderr)
    raw = (workdir / 'gwf.hds').read_bytes()
    step, period, _, time, label, ncol, nrow, layer = struct.unpack_from('<iidd16siii', raw)
    assert (step, period, time, label.strip(), ncol, nrow, layer) == (1, 1, 0.5, b'HEAD', 2, 1, 1)
    head, boundary_head = struct.unpack_from('<dd', raw, struct.calcsize('<iidd16siii'))
    assert abs(boundary_head - 0.02) < 1e-13
    listing = (workdir / 'gwf.lst').read_text()
    budget = re.search(r'IN\s*-\s*OUT\s*=\s*([-+.\dEe]+)\s+IN\s*-\s*OUT\s*=\s*([-+.\dEe]+)', listing)
    assert budget, 'native budget unavailable'
    residual_m3_day = float(budget[2])
    expected_head = (1 - uptake_cm / capacitance) / 100
    assert abs(head - expected_head) < 1e-12
    assert abs(residual_m3_day) < 1e-12
    return {'head_m': head, 'expected_head_m': expected_head, 'wel_rate_m3_day': well_rate,
            'native_budget_residual_m3_day': residual_m3_day}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mf6', type=Path)
    parser.add_argument('feedback', type=Path)
    args = parser.parse_args()
    executable = args.mf6.resolve()
    data = json.loads(args.feedback.read_text())
    rows = []
    with tempfile.TemporaryDirectory(prefix='scale-e1-mf6-') as name:
        workdir = Path(name)
        for capacitance in (0.005, 0.02):
            rows.append({'capac': capacitance, 'control': 'zero_uptake',
                         **simulate(executable, workdir, capacitance, 0.0)})
        for run in next(iter(data['runs']['O0'].values())):
            for root in run['roots']:
                result = simulate(executable, workdir, root['capacitance'], root['uptake_cm'])
                mismatch_cm = 100 * result['head_m'] - root['head_rise_cm']
                assert abs(mismatch_cm) < 1e-6
                rows.append({'window': run['window'], **root, **result,
                             'mf6_minus_swap_trial_head_cm': mismatch_cm})
    print(json.dumps({'mf6_version': subprocess.check_output([str(executable), '-v'], text=True).strip(),
                      'cases': rows}, indent=2))


if __name__ == '__main__':
    main()
