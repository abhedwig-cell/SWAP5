"""Strict composition of original Snow state and explicit existing crop reference.

No new equation, parameter table, dynamic state or native schema is introduced.
Source emission alone does not qualify the new physical interaction.
"""
from pathlib import Path
import hashlib

POLICY = 'original-explicit-mean7-snow-crop-groundwater-composition68-v1'


def boundary_domain(s, original_output=True):
    if s.get('SWKMEAN') != 7 or s.get('SWSNOW') != 1 or s.get('SWCROP') != 1:
        return None
    domain = dict(SWMACRO={0}, SWTILL={0}, SWKIMPL={0}, SWSOPHY={0},
                  SWSOLU={0, 1}, SWHYST={0}, SWSNOW={1}, SWFROST={0},
                  SWHEA={1}, SWCALT={2}, SWCROP={1}, SWMETDETAIL={0},
                  SWBBCFILE={0}, SWDISCRVERT={0}, SWBR={0}, SWIRFIX={0},
                  SWDRA={1}, SWBOTB={1})
    if original_output is False or any(s.get(k, 0 if k in ('SWTILL', 'SWBR') else None) not in v
                                       for k, v in domain.items()):
        raise ValueError('Outside bounded mean7 Snow/crop68 composition')
    if s['SWSOLU'] == 1 and (s.get('SWSP'), s.get('SWDC')) != (0, 0):
        raise ValueError('Mean7 Snow/crop68 selects conservative original CDE only')
    return dict(bottom=1, drainage=1, kind='cde' if s['SWSOLU'] else 'water', swhea=1, swcalt=2)


def selection(directory, selectors=None, original_output=True):
    from experimental_project import switches
    directory = Path(directory)
    s = switches((directory / 'swap.swp').read_text(encoding='cp1252')) if selectors is None else selectors
    selected = boundary_domain(s, original_output)
    if selected is None:
        return None
    from mean7_crop63 import selection as crop_reference
    crop = crop_reference(directory, s, original_output)
    if crop is None:
        raise ValueError('Snow/crop68 requires the explicit existing crop63 reference control')
    return dict(policy=POLICY, **selected, crop_reference=crop,
                parameter_owner='original-static-MOD_Kavg_Szym',
                dynamic_state_owner='existing-original-Snow-crop-root-thermal-groundwater-and-constituent-owners',
                new_physical_inventory=False, native_components_redesigned=False,
                source_only_not_runtime_qualified=True)


def project_selection(project):
    if not project.input_directory or project.macro:
        return None
    return selection(project.input_directory, original_output=project.original_output)


def metadata(project):
    q = project_selection(project)
    if q is None:
        return None
    from mean7_snow67 import macro_parent
    return dict(**q, build_identity_owner='mean7_snow_crop68',
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                existing_macro_parent=macro_parent(project),
                immutable_input_owner='existing complete mean7 matrix, explicit crop reference and project input binding',
                snow_cache_owner='original heacon/heacap/tetop/tebot checkpoint; previous accepted thermal coefficients retained')

# NEVER MERGE Snow/crop68 source ownership negative
