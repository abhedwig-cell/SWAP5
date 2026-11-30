"""Compose the actual original tabular derivative with existing implicit owners.

Only the derivative of the original constant K branches is corrected. Water
retention, conductivity, table values, interpolation and native stores stay with
their existing owners. Full runtime qualification is required before admission.
"""
from pathlib import Path
import hashlib
import importlib.util

ROOT = Path(__file__).resolve().parents[2]
POLICY = 'original-implicit-tabular-constant-regions-existing-state-v1'
PATCH = 'NOMACRO-IMPLICIT-TABULAR-DERIVATIVE-01'


def correction_identity():
    root = ROOT/'reference/swap-4.3.1/patches'/PATCH
    sha = lambda path: hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    return dict(audit_id=PATCH, generator_sha256=sha(Path(__file__)),
                patch_source_sha256=sha(root/'source.py'),
                patch_manifest_sha256=sha(root/'manifest.json'))


def selection(selectors, boundary):
    required = dict(SWMACRO=0, SWKIMPL=1, SWSOPHY=1, SWHYST=0,
                    SWSNOW=0, SWFROST=0, SWHEA=1, SWCALT=2,
                    SWBR=0, SWMETDETAIL=0)
    if (any(selectors.get(k) != v for k, v in required.items())
            or selectors.get('SWSOLU') not in (0, 1)
            or selectors.get('SWKMEAN') not in range(1, 7)
            or not (boundary['SWBOTB'] in (1, 5, 8)
                    or boundary['SWBOTB'] == 6 and selectors.get('SWDRA') in (0, 1, 2))):
        raise ValueError('Implicit tabular conductivity requires bounded daily water/CDE no-snow/no-frost inputs and original means1..6')
    return dict(policy=POLICY, SWKIMPL=1, SWKMEAN=selectors['SWKMEAN'],
                hydraulic_family='original-tabulated', implicit_tabular_composition=True,
                numerical_correction=correction_identity(),
                physical_state_owner='existing-selected-owner',
                table_values_or_interpolation_changed=False,
                newton_failure_policy='original-implicit-nonconverged-trial-retry-v1',
                boundary_jacobian_policy='original-implicit-exact-boundary-jacobian-v1',
                physical_equations_changed=False, tolerance_changed=False)


def enabled(project):
    if not project.input_directory or project.macro:
        return False
    from experimental_project import inspect
    selected = inspect(project.input_directory).get('implicit_conductivity')
    return bool(selected and selected.get('implicit_tabular_composition'))


def require_policy(project):
    from corrected_tspack import POLICY as CORRECTED_TSPACK
    if project.soil_table_policy != CORRECTED_TSPACK:
        raise ValueError('Implicit tabular composition requires explicitly corrected original TSPACK policy')


def source(original):
    path = ROOT/'reference/swap-4.3.1/patches'/PATCH/'source.py'
    spec = importlib.util.spec_from_file_location('explicit_implicit_tabular_derivative', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.source(original)


def apply_build(output, donor_build, project, patched):
    if not enabled(project):
        return patched
    require_policy(project)
    path = output/'MOD_MvG_functions.f90'
    if path.exists():
        raise ValueError('Implicit tabular derivative requires its exact original source preimage')
    original = (donor_build/'swap-selected/MOD_MvG_functions.f90').read_bytes()
    path.write_bytes(source(original))
    return ['MOD_MvG_functions', *(name for name in patched if name != 'MOD_MvG_functions')]

# NEVER MERGE actual source identity negative
