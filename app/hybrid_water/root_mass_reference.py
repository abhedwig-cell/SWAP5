"""Explicit corrected physical reference; no switch in the SWAP5 kernel."""
from pathlib import Path
import hashlib
import importlib.util

POLICY = 'corrected-root-mass-concentration-kg-m3-v1'
MAGIC = b'S5RCU001'
ROOT = Path(__file__).resolve().parents[2]
PATCH = ROOT/'reference/swap-4.3.1/patches/NOMACRO-ROOT-MASS-CONCENTRATION-01'
GRASS_CRP_SHA = 'd7caaba0c75ff39c3637469840210b22eeec13045974e6c7199c2d63a566a616'


def enabled(project):
    return bool(project.root_mass_reference)


def validate_domain(directory, report, original_output):
    from experimental_project import crop_entries
    selected = report['selectors']
    fixed = dict(SWMACRO=0,SWSOLU=0,SWHYST=0,SWSNOW=0,SWFROST=0,SWHEA=1,
                 SWCALT=2,SWCROP=1,SWKIMPL=0,SWKMEAN=2,SWDRA=1,SWCFBS=0)
    if original_output or any(selected.get(k)!=v for k,v in fixed.items()) or report['boundary']['SWBOTB']!=1:
        raise ValueError('Corrected root mass reference requires its bounded original Grass water domain')
    directory = Path(directory)
    crops = crop_entries((directory/'swap.swp').read_text(encoding='cp1252'))
    if not crops or any(name.lower()!='grass' or kind!='2' for name,kind in crops):
        raise ValueError('Corrected root mass reference requires authentic Grass crop dispatch')
    if hashlib.sha256((directory/'grass.crp').read_bytes()).hexdigest()!=GRASS_CRP_SHA:
        raise ValueError('Corrected root mass reference requires the retained authentic Grass crop input')


def identity():
    digest=lambda p:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    return dict(policy=POLICY,native_magic=MAGIC.decode(),audit_id=PATCH.name,
                generator_sha256=digest(Path(__file__)),patch_sha256=digest(PATCH/'source.py'),
                manifest_sha256=digest(PATCH/'manifest.json'),physical_reference='EXPLICIT_CORRECTED_NOT_B0')


def apply_build(output, project, patched):
    if not enabled(project):return patched
    if project.root_mass_reference!=POLICY or project.macro or not project.input_directory:
        raise ValueError('Foreign corrected root mass reference selection')
    path=output/'MOD_cropdevelopment.f90'
    if 'MOD_cropdevelopment' not in patched or not path.is_file():
        raise ValueError('Corrected root reference requires original managed root state owner')
    spec=importlib.util.spec_from_file_location('corrected_root_mass_source',PATCH/'source.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    path.write_text(module.source(path.read_text(encoding='cp1252')),encoding='cp1252')
    native=output/'macropore.f90';text=native.read_text(encoding='cp1252')
    if text.count("'S5WAT007'")!=2:
        raise ValueError('Foreign original root reference native namespace')
    native.write_text(text.replace("'S5WAT007'","'"+MAGIC.decode()+"'"),encoding='cp1252')
    return patched

# NEVER MERGE actual source identity negative
