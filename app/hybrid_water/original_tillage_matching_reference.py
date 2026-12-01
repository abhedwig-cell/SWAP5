"""Proposed explicit original matching-read reference; not physical admission."""
import hashlib
import original_tillage_workspace_checkpoint as workspace
ORIGINAL_SHA='731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'
REFERENCE_SHA='4341b1c364ae7ba03e7362d118b136bcc1669c2f19c8ba2609e435983d251ab0'
OLD=(b'   Rho_match(1:nlay)   = TAB_Rho_match(iTT1(itype):iTT2(itype))\r\n'
 b'   N_match(1:nlay)     = TAB_N_match(iTT1(itype):iTT2(itype))\r\n'
 b'   Slope_match(1:nlay) = (ParamVG(6,1:nlay) - N_match(1:nlay)) / (Rho_cons(1:nlay) - Rho_match(1:nlay))\r\n')
NEW=b'   if (i_n_model == 3) then\r\n'+OLD+b'   end if\r\n'


def reference(original):
 if hashlib.sha256(original).hexdigest()!=ORIGINAL_SHA:raise ValueError('Foreign original tillage source')
 assert original.count(OLD)==1
 result=original.replace(OLD,NEW,1)
 assert result.replace(NEW,OLD,1)==original and hashlib.sha256(result).hexdigest()==REFERENCE_SHA
 return result


def source(original):
 reference(original);base=workspace.source(original);assert base.count(OLD)==1
 result=base.replace(OLD,NEW,1)
 assert result.count(ORIGINAL_SHA.encode())==4
 result=result.replace(ORIGINAL_SHA.encode(),REFERENCE_SHA.encode())
 for old,new in [(b'SW5TIP01',b'SW5TMI01'),(b'SW5TIL01',b'SW5TMP01')]:
  assert result.count(old)==2 and new not in result
  result=result.replace(old,new)
 inverse=result.replace(REFERENCE_SHA.encode(),ORIGINAL_SHA.encode()).replace(b'SW5TMI01',b'SW5TIP01').replace(b'SW5TMP01',b'SW5TIL01').replace(NEW,OLD,1)
 assert inverse==base
 return result

# NEVER MERGE explicit matching reference source ownership negative
