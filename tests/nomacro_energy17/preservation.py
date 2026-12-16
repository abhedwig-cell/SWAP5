"""Exact preservation of completed d4 science across metadata/refusal-only fixes."""
import hashlib,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy17 import original_project as model
OLD='d4ec67033fae4d890c4c84071e82d4e01208dd44';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def check(z):
    for path in model.SOURCE_PATHS:assert git('cat-file','blob',OLD+':'+path)==(ROOT/path).read_bytes().replace(b'\r\n',b'\n'),path
    before=git('cat-file','blob',OLD+':app/soil_energy17/original_project.py')
    old=b"shutil.copyfile(host.executable(parent,'day_kernel'),kernel)";new=b"shutil.copy2(host.executable(parent,'day_kernel'),kernel)"
    assert before.count(old)==1 and before.replace(old,new)==(ROOT/'app/soil_energy17/original_project.py').read_bytes().replace(b'\r\n',b'\n')
    from app.soil_energy17 import render
    prefix='qualification/native/'
    for parent,target,method in [('parent/macropore.f90','energy/macropore.f90',render.native)]:
        body,pin=method(z.read(prefix+parent));assert body==z.read(prefix+target).replace(b'\r\n',b'\n') and pin['complete_inverse']
    body,pin=render.adapter();assert body==z.read(prefix+'energy/energy17_temperature.f90').replace(b'\r\n',b'\n') and pin['complete_inverse']
    old_hydraulic=z.read(prefix+'energy/headcalc.f90').replace(b'\r\n',b'\n');expected=old_hydraulic
    changes=[(b'only:assess_energy17_water,last_water17\n',b'only:assess_energy17_water,last_water17,water_acceptance17_t\n'),(b'   mass_polish_at = 0\n',b'   mass_polish_at = 0\n   last_water17=water_acceptance17_t()\n'),(b'!  Convergence could not been reached\n',b"!  Convergence could not been reached\n   if(fldtmin)error stop 'ENERGY17_UNCONVERGED_MINIMUM_STEP_REFUSED'\n")]
    for a,b in changes:assert expected.count(a)==1;expected=expected.replace(a,b,1)
    actual,pin=render.hydraulic(z.read(prefix+'parent/headcalc.f90'));assert actual==expected and pin['complete_inverse']
    case=z.read(prefix+'case/swap.swp').decode('cp1252');assert re.search(r'(?mi)^\s*SWBOTB\s*=\s*6\b',case)
    warnings=[]
    for name in z.namelist():
        if name.startswith((prefix+'full/original/',prefix+'cold/original/')) and z.getinfo(name).file_size<8*1024**2 and not name.endswith('/'):
            data=z.read(name)
            if b'No convergence was reached' in data or b'SWAP did continue!' in data:warnings.append(name)
    assert not warnings,warnings
    return dict(original_source=OLD,physical_Fortran_sources_unchanged=True,one_line_builder_metadata_inverse=True,thermal_and_native_codec_generated_bodies_exact=True,hydraulic_normal_path_exact_except_scratch_reset=True,new_exhausted_minimum_step_is_refusal_only=True,original_unconverged_path_warning_hits=warnings,closed_bottom6_selected=True,generated_hydraulic_sha256=H(actual))
