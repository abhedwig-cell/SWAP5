"""Read exact accepted dependency members; never project a source or BUILD view."""
from pathlib import Path
import hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'
STEM='HYDRAULIC25_ACCEPTED_ORIGINAL_PLATFORM_DEPENDENCIES_RAW_V1'
EXPECTED_SHA='dc0878c98fb1f0e9663aa091bd2ac1d0dcc92d356ff3f99957a5714f2a93ef68'
ORIGINAL_SHA={'O0':'22f5ebcebfa36b9871ba9514e407ecb9b608b513033926cfb171282d84307360','O2':'18cd7464f5c05e99bbdc5b120cece1440b32089cad103bfb18ae9c2c78fb68cd'}
SHA=lambda b:hashlib.sha256(b).hexdigest()


class AcceptedPlatform:
 def __init__(self,capsule,opt):
  assert opt in ORIGINAL_SHA and capsule.record['sha256']==EXPECTED_SHA
  assert capsule.record['source_material_regenerated'] is False and capsule.record['original_source_BUILD_or_path_fields_rewritten'] is False
  stem='RIA12_ACTIVE_CONSTITUTIVE23_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1';origin=capsule.record['origins'][stem]
  assert origin['actual_accepted_Git_source']==PARENT
  path='integration/f-ci/nomacro-complete01/'+stem+'.json';assert origin['original_manifest_path']==path
  raw=subprocess.check_output(['git','show',PARENT+':'+path],cwd=R)
  assert SHA(raw)==origin['original_manifest_sha256']
  assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==origin['original_manifest_git_blob']
  self.original_record=json.loads(raw);assert self.original_record['sha256']==origin['original_archive_sha256']==ORIGINAL_SHA[opt]
  assert origin['whole_original_archive_byte_SHA_verified_at_extraction'] and origin['each_captured_original_member_CRC_and_SHA_verified'] and origin['original_full_archive_stays_centrally_retained']
  self.capsule=capsule;self.prefix=origin['captured_member_prefix'];assert self.prefix=='accepted-platform/'+stem+'/'
  self.names={name.removeprefix(self.prefix):item for name,item in capsule.names.items() if name.startswith(self.prefix)}
  assert len(self.names)==origin['captured_member_count']
  for name,item in self.names.items():assert item==self.original_record['members'][name]
 def get(self,name):
  assert name in self.names
  raw=self.capsule.get(self.prefix+name);item=self.original_record['members'][name]
  assert len(raw)==item['bytes'] and SHA(raw)==item['sha256'];return raw
