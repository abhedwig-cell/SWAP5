"""Independent actual59 coherent public mutation and pre-READY native refusal."""
from pathlib import Path
import hashlib,json,io,struct,zipfile
H=lambda b:hashlib.sha256(b).hexdigest()

def coherent_public(archive,prefix,original_archive,original_member):
 """Check real coherent carrier mutation and actual fail-closed native logs."""
 raw=archive.get(prefix+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='PUBLIC_COHERENT_PROCESS57_NATIVE_REFUSAL_BEFORE_READY_NO_DAY_OR_PUBLICATION_PASS'
 assert q['actual_observer']=='912370d5b0e6972c56ece69668cb603e7569c7cb' and q['support_C_compiler_executions']==1 and q['physical_Fortran_compiler_executions']==q['model_days']==q['published_native_candidates']==0
 assert q['original_checkpoint_unchanged'] and q['public_day_unchanged'] and q['public_revision_unchanged'] and not q['source_or_BUILD_rebound']
 original=original_archive.get(original_member);assert H(original)==q['original_native_sha256']
 forged=archive.get(prefix+'/coherent-carrier.zip');assert H(forged)==q['coherent_carrier_sha256']
 with zipfile.ZipFile(io.BytesIO(original)) as a,zipfile.ZipFile(io.BytesIO(forged)) as b:
  assert a.testzip() is b.testzip() is None and set(a.namelist())==set(b.namelist())
  first=json.loads(a.read('checkpoint.json'));last=json.loads(b.read('checkpoint.json'));member=q['changed_member'];expected=json.loads(a.read('checkpoint.json'));expected['files'][member]=H(b.read(member));assert last==expected
  for name in a.namelist():
   if name not in ('checkpoint.json',member):assert a.read(name)==b.read(name)
  before,after=a.read(member),b.read(member);assert len(before)==len(after) and before!=after
  differences=[i for i,(x,y) in enumerate(zip(before,after)) if x!=y];assert max(differences)-min(differences)<8
  # Locate the exact changed native double, not merely a changed archive hash.
  positions=[at for at in range(max(0,min(differences)-7),min(differences)+1) if before[at:at+8]==struct.pack('<d',q['original_value']) and after[at:at+8]==struct.pack('<d',q['changed_value'])]
  assert len(positions)==1;at=positions[0];assert before[:at]==after[:at] and before[at+8:]==after[at+8:]
  assert all(H(b.read(name))==digest for name,digest in last['files'].items())
 expected=b'Unbalanced original age native stock' if member=='macro.bin' else b'Foreign coefficient56 CDE constitutive state'
 logs=[]
 for name,item in q['actual_logs'].items():
  value=archive.get(prefix+'/'+name);assert len(value)==item['bytes'] and H(value)==item['sha256'];logs.append(value)
 assert any(expected in value for value in logs) and all(b'HYBRID_READY' not in value and b'HYBRID_DAY_RETURN' not in value for value in logs)
 assert 'HYBRID_READY' in q['actual_public_refusal']
 assert sum(row['role']=='SUPPORT_C_COMPILER' for row in q['commands'])==1 and sum(row['role']=='PHYSICAL_FORTRAN_COMPILER' for row in q['commands'])==0
 return dict(status='INDEPENDENT_ORIGINAL_PUBLIC_COHERENT_CONSTITUENT_MUTATION_AND_NATIVE_REFUSAL_PASS',report_sha256=H(raw),original_checkpoint_member=original_member,original_checkpoint_sha256=H(original),coherent_carrier_sha256=H(forged),changed_member=member,actual_one_double_changed=True,valid_updated_manifest=True,actual_native_refusal_before_ready=True,outer_state_unadvanced=True,support_C_compilations=1,physical_Fortran_compilations=0,model_days=0,internal_substep_rollback_claimed=False)

