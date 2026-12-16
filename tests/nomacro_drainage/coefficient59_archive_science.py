"""Independent selected59 raw native laws, budgets, month event and full cold."""
from pathlib import Path
from decimal import Decimal,localcontext
import hashlib,json,zipfile
from coefficient55_archive_science import rows,materialize
from coefficient58_archive_science import native,constitutive,age_constitutive,budgets
from coefficient59_age_checkpoint_science import observe as age_observe
from coefficient59_cde_checkpoint_science import observe as cde_observe
from coefficient59_calendar_output_science import observe as output_observe
from initial_profile_age_ledger import profile as age_ledger
from experimental_project import switches
from original_output_files import compare
H=lambda b:hashlib.sha256(b).hexdigest()


def positive(archive,profile,build,input_prefix,target,*,executable_suffix):
 q=json.loads(archive.get(profile+'/RESULT.json'));assert q['days']==4 and q['status']=='BOUNDED_EXTERNAL_CALENDAR59_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED' and len(q['own_cold'])==1
 raw=archive.get(build+'/BUILD.json');meta=json.loads(raw);assert H(raw)==q['actual_BUILD_sha256']
 for role,name in [('donor','day_donor'+executable_suffix),('kernel','day_kernel'+executable_suffix)]:assert H(archive.get(build+'/'+name))==meta['executable_sha256'][role]
 for name,digest in meta['identity']['donor_generated'].items():assert H(archive.get(build+'/'+name))==digest
 target.mkdir();compiled=target/'build';compiled.mkdir();(compiled/'BUILD.json').write_bytes(raw);inputs=target/'inputs';inputs.mkdir();assert meta['inputs']==q['input_inventory']
 for name,digest in meta['inputs'].items():
  value=archive.get(input_prefix+'/'+name);assert H(value)==digest;dest=inputs/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(value)
 full=target/'profile';materialize(archive,profile,full);water,primary=budgets((full/'trajectory/daily.jsonl').read_bytes(),expected_days=4);is_age=switches((inputs/'swap.swp').read_text(encoding='cp1252'))['SWSOLU']==2
 science=(age_observe if is_age else cde_observe)(full,compiled,inputs);assert science['status'].endswith('_PASS');event=output_observe(full,inputs);age=None
 if is_age:
  (full/'trajectory/original/donor.stdout').write_bytes(archive.get(profile+'/trajectory/original/donor.stdout'));age=age_ledger(full)
 daily=prefix=Decimal(0)
 if not is_age:
  flows=[Decimal(0)]*6
  with localcontext() as context:
   context.prec=80
   for row in primary:
    assert row['committed'] is True;ledger=row['solute_ledger_mg_cm2'];first=row['solute_start_mg_cm2'];last=row['solute_end_mg_cm2'];residual=last-first-sum(ledger[2:5])+sum(ledger[5:8]);daily=max(daily,abs(residual));assert abs(residual)<=Decimal('1e-10') and abs(last-ledger[0])<=Decimal('1e-10')
    flows=[x+y for x,y in zip(flows,ledger[2:8])];residual=last-primary[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);prefix=max(prefix,abs(residual));assert abs(residual)<=Decimal('1e-10')
 directory=full/'own-cold-2';actual=rows((directory/'daily.jsonl').read_bytes());expected=primary[2:4];assert len(actual)==len(expected)==2
 canonical=lambda r:{k:v for k,v in r.items() if k!='revision'}
 assert list(map(canonical,actual))==list(map(canonical,expected))
 with zipfile.ZipFile(full/'trajectory/accepted-column-1-day-4.zip') as warm,zipfile.ZipFile(directory/'accepted-column-1-day-4.zip') as resumed:
  for z in [warm,resumed]:
   value=json.loads(z.read('checkpoint.json'));assert value['binding']==meta['binding']
   for name,digest in value['files'].items():assert H(z.read(name))==digest
  for name in ['result.end','macro.bin']:assert warm.read(name)==resumed.read(name),name
 output=compare(full/'trajectory/original',directory/'original',meta['identity']['original_output'],2,4,meta['project']['start_date']);assert output and meta['identity']['original_output']['swcsv']==1
 diagnostics={}
 for name in archive.names:
  if name.startswith(profile+'/') and Path(name).suffix.lower() in ('.wrn','.war','.log','.err','.stdout'):
   value=archive.get(name);assert b'No convergence was reached' not in value,(name,'Unconverged positive original trajectory');diagnostics[name]=H(value)
 assert diagnostics
 return dict(profile_member=profile+'/RESULT.json',profile_result_sha256=H(archive.get(profile+'/RESULT.json')),actual_BUILD_sha256=H(raw),actual_binary_producer=q['actual_source'],water=water,chemical=None if is_age else dict(maximum_daily_mg_cm2=str(daily),maximum_every_prefix_mg_cm2=str(prefix)),AGE=age,independent_native_laws=science,actual_month_event_and_user_output=event,exact_cold_windows=[dict(start=2,end=4,complete_native_bytes_exact=True,all_daily_physical_fields_exact_except_revision=True,actual_original_user_output=output)],actual_convergence_diagnostics=diagnostics)
