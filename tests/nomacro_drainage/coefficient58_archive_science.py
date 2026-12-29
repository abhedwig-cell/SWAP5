"""Independent bounded calendar58 archived AGE/CDE, water and complete cold laws."""
from pathlib import Path
from decimal import Decimal,localcontext
import hashlib,io,json,struct,zipfile
from coefficient55_archive_science import rows,materialize
from coefficient58_cde_checkpoint_science import observe as cde_observe
from coefficient58_age_checkpoint_science import observe as age_observe
from initial_profile_age_ledger import profile as age_ledger
from experimental_project import switches
from original_output_files import compare
from external_coefficients55 import validate_candidate
H=lambda b:hashlib.sha256(b).hexdigest()

def native(archive,prefix,project,checkpoint):
 q=json.loads(archive.get(prefix+'/RESULT.json'));assert q['status']=='REAL_COMPILED_PROCESS57_INPUT_WITNESSES_AND_STRUCTURAL_PUBLIC_EARLY_REFUSALS_PASS' and q['physical_model_days']==q['compiler_executions']==0
 original=checkpoint.read_bytes();assert H(original)==q['actual_original_checkpoint_sha256']
 with zipfile.ZipFile(io.BytesIO(original)) as z:files={n:z.read(n) for n in z.namelist()}
 manifest=json.loads(files['checkpoint.json']);receipt=manifest['receipt'];counts=dict(refused=0,genuine=0,valid_alternative_dynamic_state=0,public_structural=0)
 retained=0;assert len(q['controls'])==20
 for item in q['controls']:
  role=item['role'];base=prefix
  if 'reused_original_control' in item:
   prior_raw=archive.get(prefix+'-prior/RESULT.json');prior=json.loads(prior_raw);assert H(prior_raw)==item['previous_failed_cohort_report_sha256'] and prior['status']=='RUNNING_REAL_PROCESS57_NATIVE_INPUT_AND_PUBLIC_STRUCTURAL_CONTROLS' and len(prior['controls'])==17
   assert all(prior[k]==q[k] for k in ('actual_BUILD_sha256','actual_original_checkpoint_sha256','day','physical_model_days','compiler_executions'))
   saved=next(v for v in prior['controls'] if v['role']==role);assert all(item[k]==v for k,v in saved.items()) and item['native_initialization_reexecuted'] is False
   assert item['reused_original_control'].replace('\\','/')==archive.actual_original_native_control_root.replace('\\','/').rstrip('/')+'/'+role
   base=prefix+'-prior';retained+=1
  raw=archive.get(base+'/'+role+'/origin/macro.bin');out=archive.get(base+'/'+role+'/donor.stdout');err=archive.get(base+'/'+role+'/donor.stderr')
  if base!=prefix:assert H(out)==item['actual_original_stdout_sha256'] and H(err)==item['actual_original_stderr_sha256']
  assert H(raw)==item['native_sha256'] and (b'HYBRID_READY' in out)==item['ready'] and b'HYBRID_DAY_RETURN' not in out
  if role.startswith('genuine'):
   # This is the real original SWAP driver, whose declared normal exit is100
   # (daily_host.close), rather than the standalone component driver's zero.
   assert item['ready'] and item['returncode']==100 and b'Swap normal completion!' in out and raw==files['macro.bin'];counts['genuine']+=1
  elif role=='root-same-size-valid-other-wet-carry':assert item['ready'] and item['returncode']==100 and b'Swap normal completion!' in out;counts['valid_alternative_dynamic_state']+=1
  else:assert not item['ready'] and item['returncode'] not in (0,100);counts['refused']+=1
  try:validate_candidate(raw,receipt,project)
  except ValueError as error:refusal=str(error)
  else:refusal=None
  assert refusal==item['python_structural_refusal']
  if role in ['array-both-consistent-finite-copies','scalar-both-consistent-finite-copies']:
   assert refusal is None and b'Foreign original external coefficient array witness' in out+err
  if refusal is not None:
   forged=archive.get(base+'/'+role+'/forged.zip');assert H(forged)==item['forged_zip_sha256'] and item['public_model_process_attempts']==[] and item['public_constructor_refusal']==refusal
   with zipfile.ZipFile(io.BytesIO(forged)) as z:
    actual=json.loads(z.read('checkpoint.json'));expected=json.loads(files['checkpoint.json']);expected['files']['macro.bin']=H(raw);assert actual==expected and z.read('macro.bin')==raw
    for name,value in files.items():
     if name not in ['checkpoint.json','macro.bin']:assert z.read(name)==value
   counts['public_structural']+=1
 assert counts==dict(refused=17,genuine=2,valid_alternative_dynamic_state=1,public_structural=16)
 return dict(counts,retained_original_native_initializers=retained,new_native_initializers=20-retained)

def constitutive(archive,prefix,build_sha,checkpoint):
 raw=archive.get(prefix+'/RESULT.json');q=json.loads(raw);assert q['status']=='REAL_COMPILED_CDE_NATIVE_STOCK_INCONSISTENCY_REFUSED_BEFORE_READY_PASS' and q['actual_BUILD_sha256']==build_sha and q['model_days']==q['compiler_executions']==0 and q['original_checkpoint_and_BUILD_unchanged']
 original=checkpoint.read_bytes();assert H(original)==q['actual_original_checkpoint_sha256']
 with zipfile.ZipFile(io.BytesIO(original)) as z:end=z.read('result.end');macro=z.read('macro.bin')
 assert len(q['controls'])==3;ends=[]
 for index,item in enumerate(q['controls']):
  directory=prefix+'/'+item['role']
  if directory+'/donor.stdout' not in archive.names:directory=prefix+'/control-'+str(index)
  out=archive.get(directory+'/donor.stdout');err=archive.get(directory+'/donor.stderr');actual=archive.get(directory+'/origin/result.end');saved_macro=archive.get(directory+'/origin/macro.bin');ends.append(actual)
  assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256'] and H(actual)==item['actual_result_end_sha256'] and saved_macro==macro and H(macro)==item['actual_macro_sha256']
  assert (b'HYBRID_READY' in out)==item['ready'] and b'HYBRID_DAY_RETURN' not in out
  if index!=1:assert item['ready'] and item['returncode']==100 and actual==end and b'Swap normal completion!' in out
  else:assert not item['ready'] and item['returncode'] not in (0,100) and b'Foreign coefficient56 CDE constitutive state' in out+err
 assert ends[0]==ends[2]==end and len(ends[1])==len(end) and ends[1]!=end
 differences=[i for i,(a,b) in enumerate(zip(end,ends[1])) if a!=b];assert differences and max(differences)-min(differences)<8
 assert q['single_CML_changed']==q['single_CML_original']*1.01 and q['single_CML_original']>0
 return dict(compiled_constitutive_refusals=1,genuine_constitutive_controls=2,unaltered_CMSY_and_original_checkpoint=True)


def positive(archive,profile,build,input_prefix,target,*,executable_suffix,expected_days=8):
 q=json.loads(archive.get(profile+'/RESULT.json'));assert expected_days in (4,8) and q['days']==expected_days
 if expected_days==8:assert q['status']=='BOUNDED_EXTERNAL_CALENDAR58_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED' and len(q['own_cold'])==2
 else:assert q['status']=='FOUR_DAY58_ENABLED_MONTHLY_CDE_OUTPUT_EXACT_NATIVE_USER_OUTPUT_AND_UNCHANGED_PHYSICAL_RECEIPTS_PASS_NOT_ADMITTED' and len(q['own_cold'])==1 and q['exact_original_first_four_physical_receipts']
 raw=archive.get(build+'/BUILD.json');meta=json.loads(raw);assert H(raw)==q['actual_BUILD_sha256']
 for role,name in [('donor','day_donor'+executable_suffix),('kernel','day_kernel'+executable_suffix)]:assert H(archive.get(build+'/'+name))==meta['executable_sha256'][role]
 for name,digest in meta['identity']['donor_generated'].items():assert H(archive.get(build+'/'+name))==digest
 target.mkdir();compiled=target/'build';compiled.mkdir();(compiled/'BUILD.json').write_bytes(raw);inputs=target/'inputs';inputs.mkdir()
 assert meta['inputs']==q['input_inventory']
 for name,digest in meta['inputs'].items():
  value=archive.get(input_prefix+'/'+name);assert H(value)==digest;dest=inputs/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(value)
 full=target/'profile';materialize(archive,profile,full);water,primary=budgets((full/'trajectory/daily.jsonl').read_bytes(),expected_days=expected_days);is_age=switches((inputs/'swap.swp').read_text(encoding='cp1252'))['SWSOLU']==2;science=(age_observe if is_age else cde_observe)(full,compiled,inputs);assert science['status'].endswith('_PASS')
 age=None
 if is_age:
  (full/'trajectory/original/donor.stdout').write_bytes(archive.get(profile+'/trajectory/original/donor.stdout'));age=age_ledger(full)
 daily=prefix=Decimal(0)
 if not is_age:
  daily=prefix=Decimal(0);flows=[Decimal(0)]*6
  with localcontext() as context:
   context.prec=80
   for row in primary:
    assert row['committed'] is True;ledger=row['solute_ledger_mg_cm2'];first=row['solute_start_mg_cm2'];last=row['solute_end_mg_cm2'];residual=last-first-sum(ledger[2:5])+sum(ledger[5:8]);daily=max(daily,abs(residual));assert abs(residual)<=Decimal('1e-10') and abs(last-ledger[0])<=Decimal('1e-10')
    flows=[x+y for x,y in zip(flows,ledger[2:8])];residual=last-primary[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);prefix=max(prefix,abs(residual));assert abs(residual)<=Decimal('1e-10')
 cold=[]
 for start,end in ([(2,4),(5,8)] if expected_days==8 else [(2,4)]):
  directory=full/('own-cold-'+str(start));actual=rows((directory/'daily.jsonl').read_bytes());expected=primary[start:end];assert len(actual)==len(expected)==end-start
  canonical=lambda r:{k:v for k,v in r.items() if k!='revision'}
  assert list(map(canonical,actual))==list(map(canonical,expected))
  with zipfile.ZipFile(full/'trajectory'/f'accepted-column-1-day-{end}.zip') as warm,zipfile.ZipFile(directory/f'accepted-column-1-day-{end}.zip') as resumed:
   for z in [warm,resumed]:
    value=json.loads(z.read('checkpoint.json'));assert value['binding']==meta['binding']
    for name,digest in value['files'].items():assert H(z.read(name))==digest
   for name in ['result.end','macro.bin']:assert warm.read(name)==resumed.read(name),name
  output=compare(full/'trajectory/original',directory/'original',meta['identity']['original_output'],start,end,meta['project']['start_date']);assert output or meta['identity']['original_output']['swcsv']==0 and not list((full/'trajectory/original').glob('result*.csv')) and not list((full/'trajectory/original').glob('*_output.bin'));cold.append(dict(start=start,end=end,complete_native_bytes_exact=True,all_daily_physical_fields_exact_except_revision=True,actual_original_user_output=output,user_output_disabled_by_literal_SWCSV0=not output))
 diagnostic_hashes={}
 for name in archive.names:
  if name.startswith(profile+'/') and Path(name).suffix.lower() in ('.wrn','.war','.log','.err','.stdout'):
   diagnostic=archive.get(name);assert b'No convergence was reached' not in diagnostic,(name,'Unconverged positive original trajectory');diagnostic_hashes[name]=H(diagnostic)
 assert diagnostic_hashes
 return dict(profile_member=profile+'/RESULT.json',profile_result_sha256=H(archive.get(profile+'/RESULT.json')),actual_BUILD_sha256=H(raw),actual_binary_producer=q['actual_source'],water=water,chemical=None if is_age else dict(maximum_daily_mg_cm2=str(daily),maximum_every_prefix_mg_cm2=str(prefix)),AGE=age,independent_native_laws=science,exact_cold_windows=cold,actual_convergence_diagnostics=diagnostic_hashes)


def age_constitutive(archive,prefix,build_sha,checkpoint,nodes):
 raw=archive.get(prefix+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='REAL_COMPILED_AGE_NATIVE_STOCK_AND_CONCENTRATION_REFUSALS_BEFORE_READY_PASS' and q['actual_BUILD_sha256']==build_sha and q['model_days']==q['compiler_executions']==0 and q['original_checkpoint_and_BUILD_unchanged']
 original=checkpoint.read_bytes();assert H(original)==q['actual_original_checkpoint_sha256']
 with zipfile.ZipFile(io.BytesIO(original)) as z:end=z.read('result.end');macro=z.read('macro.bin')
 assert len(q['controls'])==4;positions=[];at=0;marker=struct.pack('<2i',1,nodes)
 while (at:=macro.find(marker,at))>=0:
  if at+160<=len(macro):
   header=struct.unpack_from('<20i',macro,at)
   if macro[at:at+80]==macro[at+80:at+160] and 0<=header[2]<=5 and header[3]==6068+10*nodes+(3*nodes+3)*header[2]:positions.append((at,header))
  at+=1
 assert len(positions)==1;at,header=positions[0];start=at+160+16*header[3]
 for index,item in enumerate(q['controls']):
  directory=prefix+'/control-'+str(index);out=archive.get(directory+'/donor.stdout');err=archive.get(directory+'/donor.stderr');actual_end=archive.get(directory+'/origin/result.end');actual_macro=archive.get(directory+'/origin/macro.bin')
  assert actual_end==end and H(actual_end)==item['actual_result_end_sha256'] and H(actual_macro)==item['actual_macro_sha256'] and H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256']
  assert (b'HYBRID_READY' in out)==item['ready'] and b'HYBRID_DAY_RETURN' not in out
  if index in (0,3):assert item['ready'] and item['returncode']==100 and actual_macro==macro and b'Swap normal completion!' in out
  else:
   assert not item['ready'] and item['returncode'] not in (0,100) and b'Unbalanced original age native stock' in out+err
   expected=bytearray(macro);offset=start+(8*nodes if index==2 else 0);value=struct.unpack_from('<d',macro,offset)[0];struct.pack_into('<d',expected,offset,value+1.);assert actual_macro==bytes(expected)
 return dict(compiled_constitutive_refusals=2,genuine_constitutive_controls=2,unaltered_original_checkpoint_and_result_end=True)


def coherent_public(archive,prefix):
 """Check real coherent carrier mutation and actual fail-closed native logs."""
 raw=archive.get(prefix+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='PUBLIC_COHERENT_PROCESS57_NATIVE_REFUSAL_BEFORE_READY_NO_DAY_OR_PUBLICATION_PASS'
 assert q['actual_observer']=='cddd04f4057b7fc8a2826460f0226e6b4aa272dc' and q['support_C_compiler_executions']==1 and q['physical_Fortran_compiler_executions']==q['model_days']==q['published_native_candidates']==0
 assert q['original_checkpoint_unchanged'] and q['public_day_unchanged'] and q['public_revision_unchanged'] and not q['source_or_BUILD_rebound']
 originals=[name for name,item in archive.names.items() if name.endswith('/trajectory/accepted-column-1-day-34.zip') and item['sha256']==q['original_native_sha256']];assert originals
 original=archive.get(originals[0]);assert H(original)==q['original_native_sha256']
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
 return dict(status='INDEPENDENT_ORIGINAL_PUBLIC_COHERENT_CONSTITUENT_MUTATION_AND_NATIVE_REFUSAL_PASS',report_sha256=H(raw),original_checkpoint_member=originals[0],original_checkpoint_sha256=H(original),coherent_carrier_sha256=H(forged),changed_member=member,actual_one_double_changed=True,valid_updated_manifest=True,actual_native_refusal_before_ready=True,outer_state_unadvanced=True,support_C_compilations=1,physical_Fortran_compilations=0,model_days=0,internal_substep_rollback_claimed=False)


def budgets(raw,expected_days=8):
 values=rows(raw);assert len(values)==expected_days;total=maximum=daily=Decimal(0)
 with localcontext() as context:
  context.prec=80
  for row in values:
   assert row['committed']
   residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);total+=residual;maximum=max(maximum,abs(total));daily=max(daily,abs(residual))
   assert abs(residual)<=Decimal('1e-10') and abs(total)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
 return dict(primary_days=expected_days,maximum_daily_cm=str(daily),maximum_every_prefix_cm=str(maximum)),values
