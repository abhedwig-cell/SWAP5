"""Strict mean7 composition with the complete existing drainage-off Snow owner.

No new equation or native state schema; source selection is not qualification.
"""
from pathlib import Path
import hashlib

POLICY = 'original-explicit-mean7-snow-crop-lower-boundary-composition69-v1'
CDE_PARENT = '18f938d726eea79c752a5f84e547af30a1e4d4febdc557f9f8011f203ba65acd'
PARENTS = {
    ('water', False): dict(codec='S5UWI000', sha256='66f7cdbb6113922baf9979a7262a74a78acbac34d4704f88902c1836c086499b'),
    ('water', True): dict(codec='S5UWI000', sha256='aa9d21d22efb49e1ccb227ba465847dbc21f6fdc3a9681841e70f70ee9f4fd42'),
    ('cde', False): dict(codec='S5UCI000', sha256='0397f07c916eb5c608120bd439703fec3ee1b59724d7fd8cfa38930dce8dcb76'),
    ('cde', True): dict(codec='S5UCI000', sha256='7ea086e2cb9bb3f60979d0feb2e5d2b0f677bad27232d12594c249138aabbbab'),
}


def boundary_domain(s, original_output=True):
    if (s.get('SWKMEAN'), s.get('SWSNOW'), s.get('SWCROP'), s.get('SWDRA')) != (7, 1, 1, 0) or s.get('SWBOTB') not in (5, 6, 8):
        return None
    domain = dict(SWMACRO={0}, SWTILL={0}, SWKIMPL={0}, SWSOPHY={0}, SWSOLU={0, 1},
                  SWHYST={0}, SWFROST={0}, SWHEA={1}, SWCALT={2}, SWMETDETAIL={0},
                  SWBBCFILE={0}, SWDISCRVERT={0}, SWBR={0}, SWIRFIX={0})
    if original_output is False or any(s.get(k, 0 if k in ('SWTILL', 'SWBR') else None) not in v for k, v in domain.items()):
        raise ValueError('Outside bounded mean7 Snow/lower-boundary69 composition')
    if s['SWSOLU'] == 1 and (s.get('SWSP'), s.get('SWDC')) != (0, 0):
        raise ValueError('Mean7 Snow/lower-boundary69 selects conservative original CDE only')
    return dict(bottom=s['SWBOTB'], drainage=0, kind='cde' if s['SWSOLU'] else 'water', swhea=1, swcalt=2)


def selection(directory, selectors=None, original_output=True):
    from experimental_project import switches
    directory = Path(directory)
    s = switches((directory / 'swap.swp').read_text(encoding='cp1252')) if selectors is None else selectors
    q = boundary_domain(s, original_output)
    if q is None:
        return None
    from mean7_crop63 import selection as crop_reference
    crop = crop_reference(directory, s, original_output)
    if crop is None:
        raise ValueError('Snow/lower-boundary69 requires the explicit crop63 reference control')
    return dict(policy=POLICY, **q, crop_reference=crop,
                parameter_owner='original-static-MOD_Kavg_Szym',
                dynamic_state_owner='existing-original-drainage-off-Snow-crop-root-thermal-boundary-and-CDE-owners',
                new_physical_inventory=False, native_components_redesigned=False, source_only_not_runtime_qualified=True)


def project_selection(project):
    if not project.input_directory or project.macro:
        return None
    return selection(project.input_directory, original_output=project.original_output)


def macro_parent(project):
    q = project_selection(project)
    return None if q is None else dict(PARENTS[q['kind'], q['bottom'] == 6])


def metadata(project):
    q = project_selection(project)
    if q is None:
        return None
    return dict(**q, build_identity_owner='mean7_snow_boundary69',
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                existing_macro_parent=macro_parent(project),
                immutable_input_owner='existing complete mean7 matrix, explicit crop reference and actual input binding',
                snow_cache_owner='original complete Snow HEACON HEACAP TETOP TEBOT and diagnostic root carry')


def cde_source(text):
    """Apply the same read-only witness to this exact original CDE source."""
    from mean7_constituents61_chemical_state import changes
    text = text.replace('\r\n', '\n')
    if hashlib.sha256(text.encode('cp1252')).hexdigest() != CDE_PARENT:
        raise ValueError('Foreign complete original Snow/boundary69 CDE parent')
    for before, after in changes():
        if text.count(before) != 1 or after in text:
            raise ValueError('Foreign Snow/boundary69 read-only CDE preimage')
        text = text.replace(before, after, 1)
    return text


def cde_parent(text):
    from mean7_constituents61_chemical_state import changes
    actual = text.replace('\r\n', '\n')
    text = actual
    for before, after in reversed(changes()):
        if text.count(after) != 1:
            raise ValueError('Foreign complete Snow/boundary69 CDE witness')
        text = text.replace(after, before, 1)
    if hashlib.sha256(text.encode('cp1252')).hexdigest() != CDE_PARENT or cde_source(text) != actual:
        raise ValueError('Changed original Snow/boundary69 CDE source beyond read-only witness')
    return text

# NEVER MERGE Snow/lower-boundary69 source ownership negative
