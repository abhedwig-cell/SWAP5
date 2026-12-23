"""Named old metadata only; callers still verify every actual compiled source."""
import copy
OLD_NATIVE={
 'bfaf3b3e4d56ce5de126d85e0e6c9d85dbe53e3404b4a3b566de0ce544e29338',
 'da45b8e5c5c0a2a0e7fe464b3d12ee6ff40e312093de60732bea40f5f15f4a14',
}
OLD_DISPATCH={
 '4075b46995277249e2211cf1199644f2ba0b4665cc7b7b0b4473cd090689f2db',
 'fdb2a8e561a139e8ede9de1a39b80aa71d4a85a10880c23382f69a0f7825a0b4',
}
OLD_READONLY='8b8d82db7022d93abb9a9e70d2749ee4febbeaa7dbadfd48daf52a33429b0d59'
OLD_CORRECTED='3683f41101a87076f0baee9e84113032005c3b3398dea32efeeb6735626e8998'


def compatible_metadata(original,expected):
 if not isinstance(original,dict) or not isinstance(expected,dict):return False
 old=copy.deepcopy(original);new=copy.deepcopy(expected)
 if old.get('source_sha256') not in OLD_NATIVE|{new.get('source_sha256')}:return False
 if old.get('dispatcher_sha256') not in OLD_DISPATCH|{new.get('dispatcher_sha256')}:return False
 for key in ('source_sha256','dispatcher_sha256'):
  old.pop(key,None);new.pop(key,None)
 if 'age_numeric_cache' not in old:
  if new.get('age_numeric_cache') is not None:return False
  old['age_numeric_cache']=None
 a=old.get('chemical_stock_witness');b=new.get('chemical_stock_witness')
 if a!=b:
  if not isinstance(a,dict) or not isinstance(b,dict):return False
  if a.get('backend_sha256') not in {OLD_READONLY,OLD_CORRECTED,b.get('backend_sha256')}:return False
  if a.get('backend_sha256')==OLD_READONLY:
   if b.get('explicit_original_sorption_inverse_policy') is not None or a.get('explicit_original_sorption_inverse_policy') is not None:return False
  a.pop('backend_sha256',None);b.pop('backend_sha256',None)
  a.setdefault('explicit_original_sorption_inverse_policy',None)
 return old==new
