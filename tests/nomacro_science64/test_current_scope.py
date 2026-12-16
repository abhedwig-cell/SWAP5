"""Real source-entry, shared-hook and foreign-code mutation refusals."""
import hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science64.current_scope import check,tree,blob,validate
check();current=tree('HEAD')
def refuses(entries,read):
 try:validate(entries,read)
 except AssertionError:return
 raise AssertionError('Changed old source, shared dispatch or foreign code accepted')
bad=dict(current);bad['src/process/mod_closed_soil_freezing57.f90']='100644 blob '+'0'*40;refuses(bad,lambda n:blob('HEAD',n))
bad=dict(current);bad['src/process/unknown_extra_module.f90']='100644 blob '+'0'*40;refuses(bad,lambda n:blob('HEAD',n))
for path in('src/process/mod_phase_energy13.f90','src/process/mod_atmosphere_phase_soil39.f90'):
 body=blob('HEAD',path)+b'\nUNDECLARED_OLD_NUMERICAL_BODY_CHANGE\n';oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]=current[path].rsplit(' ',1)[0]+' '+oid
 refuses(bad,lambda n:body if n==path else blob('HEAD',n))
path='.github/workflows/fci-canonical.yml';refuses(current,lambda n:blob('HEAD',n)+(b'\nUNDECLARED_SHARED_BODY_CHANGE\n'if n==path else b''))
path='src/process/mod_profile_gas_soil_energy62.f90';original=blob('HEAD',path);needle=b'call stocks62(c,s%temperature,s%theta,energy,water,gas,status)';assert original.count(needle)==1
body=original.replace(needle,b'call stocks62(c,s%theta,s%theta,energy,water,gas,status)',1);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]=current[path].rsplit(' ',1)[0]+' '+oid
refuses(bad,lambda n:body if n==path else blob('HEAD',n))
path='app/soil_energy64/input_receipt.py';original=blob('HEAD',path);needle=b'tuple(h/100.0 for h in head)';assert original.count(needle)==1
body=original.replace(needle,b'tuple(0.0 for h in head)',1);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]=current[path].rsplit(' ',1)[0]+' '+oid
refuses(bad,lambda n:body if n==path else blob('HEAD',n))
path='.github/workflows/fci96-fross12-postimage-preservation.yml';refuses(current,lambda n:blob('HEAD',n)+(b'\nUNDECLARED_FROSS_OWNER_BODY_CHANGE\n'if n==path else b''))
print('CURRENT64_ALL_OLD_SOURCE_SHARED_HOOK_AND_EIGHT_REAL_DRIFT_REFUSALS_PASS')
