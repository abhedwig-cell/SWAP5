"""Read exact original scientific members through a manifest-bound compact transport."""
from pathlib import Path
import hashlib,json,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PARENT='306589fea3353cde0fe61d04d018d3bf93cef759'
STEM='RIA_AQUIFER27_ACCEPTED_ORIGINAL_PROGRAMS_AND_INPUTS_RAW_V1'
EXPECTED_SHA='b15d5644a4b1d1852855aaeb914a62be4bb10173bedc796381c2a0a7fd69fcd4'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def capsule(revision,stack):
 if revision is None:return None
 value=Archive(GitArchiveSource(R,revision),STEM,stack);assert value.record['sha256']==EXPECTED_SHA
 assert value.record['source_material_regenerated'] is False and value.record['original_source_BUILD_or_path_fields_rewritten'] is False
 return value


class AcceptedPrefix:
 def __init__(self,transport,stem):
  assert transport.record['sha256']==EXPECTED_SHA
  origin=transport.record['origins'][stem];assert origin['actual_accepted_Git_source']==PARENT
  path='integration/f-ci/nomacro-complete01/'+stem+'.json';assert origin['original_manifest_path']==path
  raw=subprocess.check_output(['git','show',PARENT+':'+path],cwd=R)
  assert SHA(raw)==origin['original_manifest_sha256']
  assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==origin['original_manifest_git_blob']
  self.record=json.loads(raw);assert self.record['sha256']==origin['original_archive_sha256']
  assert origin['whole_original_archive_byte_SHA_verified_at_extraction'] and origin['each_captured_original_member_CRC_and_SHA_verified'] and origin['original_full_archive_stays_centrally_retained']
  assert origin['original_source_BUILD_input_and_scientific_roles_rewritten'] is False
  self.transport=transport;self.prefix=origin['captured_member_prefix'];assert self.prefix=='accepted-prefixes/'+stem+'/'
  self.names={name.removeprefix(self.prefix):item for name,item in transport.names.items() if name.startswith(self.prefix)}
  assert len(self.names)==origin['captured_member_count']
  for name,item in self.names.items():assert item==self.record['members'][name]
 def get(self,name):
  assert name in self.names
  raw=self.transport.get(self.prefix+name);item=self.record['members'][name]
  assert len(raw)==item['bytes'] and SHA(raw)==item['sha256'];return raw


def original(proof,stem,stack,transport=None):
 return Archive(proof,stem,stack) if transport is None else AcceptedPrefix(transport,stem)
