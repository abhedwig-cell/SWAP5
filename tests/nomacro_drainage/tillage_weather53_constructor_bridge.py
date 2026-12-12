"""Prove only the early Python constructor check changed since actual binaries."""
from pathlib import Path
import hashlib,subprocess
R=Path(__file__).resolve().parents[2]
PRODUCER='a023a8936ff4d88429f4fc18d80426de291937fe'
PATH='app/hybrid_water/daily_coupling.py'
ADMITTED=(b'                from tillage_weather53 import enabled as hourly_tillage_enabled,validate_candidate as validate_hourly_root\n'
 b'                if hourly_tillage_enabled(project):\n'
 b"                    validate_hourly_root((self.output/'verified-initial-origin/macro.bin').read_bytes(),\n"
 b'                                         self._origin_receipt,project)\n')
H=lambda raw:hashlib.sha256(raw).hexdigest()

def audit(producer=PRODUCER):
 assert producer==PRODUCER
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip()
 assert not g('status','--porcelain=v1','--untracked-files=all','--','app','src','tools','reference')
 paths=g('diff','--name-only',producer,head,'--','app','src','tools','reference').decode().splitlines();assert paths==[PATH]
 old=g('show',producer+':'+PATH);new=g('show',head+':'+PATH)
 assert new.count(ADMITTED)==1 and new.replace(ADMITTED,b'',1)==old
 return dict(status='ONLY_EXACT_EARLY_HOURLY_ROOT_CONSTRUCTOR_VALIDATION_ADDED_COMPILED_GENERATORS_UNCHANGED',actual_binary_producer=producer,actual_current_reader_source=head,original_source_sha256=H(old),current_source_sha256=H(new),added_check_sha256=H(ADMITTED),changed_program_paths=paths,compiled_generator_or_Fortran_source_changed=False,original_BUILD_or_native_rebound=False,original_full_periods_reexecuted=0)
