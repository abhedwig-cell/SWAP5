"""Independent scalar groundwater response to measured SWAP window uptake."""
import subprocess

CAPACITANCES = (0.005, 0.02)
HEAD_BRACKET_CM = 1e-7
FREE_HEAD_RISE_CM = 1.0


def read_arms(executable, window, rise):
    process = subprocess.run(
        [str(executable), str(window), format(rise, '.17g')],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if process.returncode:
        raise RuntimeError(process.stdout)
    cases = {}
    finished = False
    for line in process.stdout.splitlines():
        if line.startswith('SCALE_EFFECTIVE_CASE '):
            _, raw_window, raw_arm, raw_steps, *_mass, raw_residual, raw_net_out = line.split()
            assert int(raw_window) == window
            assert abs(float(raw_residual)) <= 1e-12
            cases[int(raw_arm)] = [-float(raw_net_out), int(raw_steps)]
        elif line == 'SCALE_FEEDBACK_ENDPOINT=PASS':
            finished = True
    assert finished and set(cases) == {1, 2, 3}
    return cases


def run_window(executable, window):
    samples = {}

    def arms(rise):
        if rise not in samples:
            samples[rise] = read_arms(executable, window, rise)
        return samples[rise]

    def uptake(rise, representation):
        values = arms(rise)
        if representation == 'explicit':
            return (values[1][0] + values[2][0]) / 2
        return values[3][0]

    assert all(value[0] == 0 for value in arms(0.0).values())
    assert all(value[0] > 0 for value in arms(FREE_HEAD_RISE_CM).values())
    result = []
    for capacitance in CAPACITANCES:
        for representation in ('explicit', 'effective'):
            def residual(rise):
                return capacitance * (rise - FREE_HEAD_RISE_CM) + uptake(rise, representation)

            lo, hi = 0.0, FREE_HEAD_RISE_CM
            assert residual(lo) < 0 < residual(hi)
            while hi - lo > HEAD_BRACKET_CM:
                rise = (lo + hi) / 2
                if residual(rise) < 0:
                    lo = rise
                else:
                    hi = rise
            rise = (lo + hi) / 2
            balance = residual(rise)
            assert residual(lo) <= 0 <= residual(hi)
            assert abs(balance) <= 5e-9, (window, capacitance, representation, balance)
            result.append({
                'capacitance': capacitance,
                'representation': representation,
                'head_rise_cm': rise,
                'uptake_cm': uptake(rise, representation),
                'signed_residual_cm': balance,
                'bracket_cm': [lo, hi],
                'bracket_residuals_cm': [residual(lo), residual(hi)],
            })
    return {
        'window': window,
        'roots': result,
        'samples': [
            {'head_rise_cm': h, 'cases_uptake_cm_and_steps': cases}
            for h, cases in sorted(samples.items())
        ],
    }


def execute(executable):
    return [run_window(executable, window) for window in (2, 4)]
