"""Exact bounded archive members bound to original admitted Git manifests.

This reads scientific data addresses, never a projected source namespace, HEAD,
BUILD or filesystem project. Original complete archives remain retained at their
accepted identities. Each returned byte string is checked against both its new
subset manifest and its original immutable accepted member SHA256 and length.
"""
import hashlib,json,subprocess
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
PARENT='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'
STEM='HYDRAULIC24_ACCEPTED_ACTIVE_SOURCE_MEMBER_SUBSET_RAW_V1'
EXPECTED_SHA='670a7dd7edb3b308052023ae839a06a0643dca3bbfd6dca8b21a25d62cd4ac2b'
ORIGINAL_SHA={
    'RIA12_ACTIVE_CONSTITUTIVE23_NOHEAT_WINDOWS_RAW_V1':'feca5adaa754159be25f7647686788e8f7a0bb8647705fe248c0589f7fefd66e',
    'RIA12_ACTIVE_CONSTITUTIVE23_THERMAL_WINDOWS_O0_RAW_V1':'24b94d87386802ab4e42d0db3ec3255ff6c1df5b83605d1e0bcc13bae3dbb6f7',
    'RIA12_ACTIVE_CONSTITUTIVE23_THERMAL_WINDOWS_O2_RAW_V1':'38dfb675dd20f1e2f1ec25f5c194933eaf0462f3b7da76d5badf1e629582bd26'}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


class AcceptedMembers:
    def __init__(self,capsule,stem):
        assert capsule.record['sha256']==EXPECTED_SHA
        assert capsule.record['source_material_regenerated'] is False
        assert capsule.record['original_source_BUILD_or_path_fields_rewritten'] is False
        assert set(capsule.record['origins'])==set(ORIGINAL_SHA)
        self.capsule=capsule;self.origin=capsule.record['origins'][stem]
        assert self.origin['actual_accepted_Git_source']==PARENT
        path='integration/f-ci/nomacro-complete01/'+stem+'.json'
        assert self.origin['original_manifest_path']==path
        raw=git('show',PARENT+':'+path)
        assert SHA(raw)==self.origin['original_manifest_sha256']
        blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        assert blob==self.origin['original_manifest_git_blob']
        self.original_record=json.loads(raw)
        assert self.original_record['sha256']==self.origin['original_archive_sha256']==ORIGINAL_SHA[stem]
        assert self.origin['whole_original_archive_byte_SHA_verified_at_extraction'] is True
        assert self.origin['each_captured_original_member_CRC_and_SHA_verified'] is True
        assert self.origin['original_full_archive_stays_centrally_retained'] is True
        self.prefix=self.origin['captured_member_prefix'];assert self.prefix=='accepted-members/'+stem+'/'
        self.names={name.removeprefix(self.prefix) for name in capsule.names if name.startswith(self.prefix)}
        assert len(self.names)==self.origin['captured_member_count']
        for name in self.names:assert capsule.names[self.prefix+name]==self.original_record['members'][name]

    def get(self,name):
        assert name in self.names
        raw=self.capsule.get(self.prefix+name);item=self.original_record['members'][name]
        assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
        return raw
