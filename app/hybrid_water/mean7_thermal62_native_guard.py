"""Read-only finite temperature boundary for the selected original mean7 thermal owner."""
from pathlib import Path
import hashlib
POLICY='original-mean7-restored-and-day-return-thermal-finite62-v1'
USE='use MOD_SoilTemperature, only: SoilTemperature, tsoil, tetop\n'
IEEE='use, intrinsic :: ieee_arithmetic, only: ieee_is_finite\n'
RESTORE='   if (swmacro == 0 .and. fl_initialize) call hybrid_macro_checkpoint(.true., t1900, dtold, checkpoint_canopy)\n'
DAY='      if (flDayEnd .and. t1900 == checkpoint_clock) then\n'
RESTORE_GATE="   if (swhea>0 .and. fl_initialize) then\n      if (.not.all(ieee_is_finite(tsoil(1:numnod)))) &\n         error stop 'Nonfinite original mean7 thermal state before readiness'\n   end if\n"
DAY_GATE="      if (swhea>0 .and. flDayEnd) then\n         if (.not.all(ieee_is_finite(tsoil(1:numnod)))) &\n            error stop 'Nonfinite original mean7 thermal state before day acceptance'\n      end if\n"
H=lambda b:hashlib.sha256(b).hexdigest()

def enabled(project):
 if project.macro or not project.input_directory:return False
 from experimental_project import switches
 s=switches((Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252'))
 return s.get('SWKMEAN')==7 and s.get('SWHEA')==1

def source(text):
 text=text.replace('\r\n','\n')
 if text.count(USE)!=1 or text.count(RESTORE)!=1 or text.count(DAY)!=1 or IEEE in text or RESTORE_GATE in text or DAY_GATE in text:raise ValueError('Foreign original mean7 thermal finite-state source preimage')
 return text.replace(USE,USE+IEEE,1).replace(RESTORE,RESTORE+RESTORE_GATE,1).replace(DAY,DAY_GATE+DAY,1)

def parent(text):
 text=text.replace('\r\n','\n');actual=text
 if text.count(USE+IEEE)!=1 or text.count(RESTORE_GATE)!=1 or text.count(DAY_GATE)!=1:raise ValueError('Missing original mean7 thermal finite-state boundary')
 text=text.replace(USE+IEEE,USE,1).replace(RESTORE_GATE,'',1).replace(DAY_GATE,'',1)
 if source(text)!=actual:raise ValueError('Changed original mean7 thermal source beyond read-only finite-state boundary')
 return text

def apply_build(output,project,patched):
 if not enabled(project):return patched
 if 'swap' not in patched:raise ValueError('Missing original SWAP thermal state owner')
 path=Path(output)/'swap.f90';path.write_text(source(path.read_text(encoding='cp1252')),encoding='cp1252')
 return patched

def validate_sources(bundle,project):
 if enabled(project):parent((Path(bundle)/'swap.f90').read_text(encoding='cp1252'))

# NEVER MERGE external coefficient source ownership negative
