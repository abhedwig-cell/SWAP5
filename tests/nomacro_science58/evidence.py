"""Current immutable open thermal science and admitted parallel custody, no replay."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DATA='4078d537bfd6e510b8120eeb79b8e77024b17b2b';PATH='integration/nomacro-science58/RAW/SCIENCE58_NATIVE_INDEPENDENT_QUALIFICATION_V1.zip';SHA='8a5394c3761c4af21b6daabff6248ba41664cb16b35613a1f1ac11ebff585f07'
SCI='cf16dc55ada061367bb24e0d2468f61e8f2f1b4d';READER='743f0be0966e96110e4ffbedd38ad574bfa851ec'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def archive(data,path,sha):
 b=git('show',data+':'+path);assert H(b)==sha;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,row in mf['files'].items():
  raw=z.read(row.get('member',name));assert len(raw)==row['bytes']and H(raw)==row['sha256']
 return z,mf

def native_science():
 z,mf=archive(DATA,PATH,SHA)
 def read(name):return z.read(mf['files'][name]['member'])
 r=json.loads(read('INDEPENDENT_NATIVE_V1.json'))
 assert mf['original_scientific_actor']==r['original_scientific_actor']==SCI and mf['actual_fresh_reader']==r['actual_reader_source']==READER
 assert mf['bounded_prescribed_liquid_flux_physical_phase_full_energy_native_four_qualified']and r['status']=='INDEPENDENT_NATIVE_FOUR_OPEN_SOIL_PHASE_FULL_ENERGY_GROSS_DONOR_REFUSAL_AND_COLD_PASS'
 assert r['original_run_id']==48592303022 and r['actual_component_processes']==8 and r['actual_accepted_open_thermal_intervals']==44 and r['actual_trial_calls']==216 and r['actual_compile_link_commands']==4
 assert r['all_four_native_physical_continuation_words_exact']and r['all_original_HTTP_members_crc_and_sha_read']and not r['whole_SWAP_energy_qualified']and not r['general_coupled_soil_freezing_qualified']
 for name in ('read_native.py','native_variant.py','NATIVE_READER_DERIVATION_V1.json','read.py','driver58.py','run.py','native_run.py','portable.py'):
  old=git('show',READER+':tests/nomacro_science58/'+name);assert read('method/'+name)in(old,old.replace(b'\n',b'\r\n'))
  assert old==git('show','HEAD:tests/nomacro_science58/'+name),('Changed independent science method',name)
 metadata={'integration/nomacro-science58/STATUS.json','integration/nomacro-science58/RECOVERY.json'};deps=r['source_dependency_sha256']
 for name,pin in deps.items():
  b=git('show',SCI+':'+name);assert H(b)==pin and read('actual_reader_dependency/'+name)==b
  if name not in metadata:assert git('show','HEAD:'+name)==b,('Changed qualified physical/native dependency',name)
 raw,m=archive(r['raw_data'],r['raw_path'],r['raw_sha256']);apis=json.loads(raw.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(raw.read('ORIGINAL_JOBS_API.json'))
 assert len(apis)==len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 compilers=set();reports=[]
 for v in r['variants']:
  a=next(a for a in apis if a['id']==v['original_HTTP_id']);body=raw.read('original-http/'+str(a['id'])+'.zip')
  assert a['workflow_run']['head_sha']==SCI and a['workflow_run']['id']==48592303022
  assert len(body)==a['size_in_bytes']==v['original_HTTP_bytes']and H(body)==a['digest'][7:]==v['original_HTTP_sha256']
  zz=zipfile.ZipFile(io.BytesIO(body));assert zz.testzip()is None and set(zz.namelist())==set(v['original_members'])
  for name,pin in v['original_members'].items():
   b=zz.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  p=json.loads(zz.read('component/RESULT.json'));assert p['actual_source']==SCI and p['actual_trial_calls']==54 and p['accepted_open_thermal_intervals']==11 and p['actual_thermal_refusals']==35 and p['actual_native_refusals']==26 and p['actual_stale_commit_refusals']==11
  assert len(v['contexts'])==8 and len(v['gross_zero_net_zero_heat_discriminator'])==3 and v['all_actual_refusal_and_native_targets_exact']and v['all_own_cold_physical_and_parent_bytes_exact']
  limits=dict(phase=D.from_float(1e-12),mass=D.from_float(1e-12),global_mass=D.from_float(1e-12),local_energy=D.from_float(1e-5),global_energy=D.from_float(1e-5),temperature=D('1e-10'))
  for key,limit in limits.items():assert D(v['maximum'][key])<=limit
  for probe in v['gross_zero_net_zero_heat_discriminator']:
   assert probe['net_water_kg_m2']==probe['known_external_heat_J_m2']==0 and probe['unknown_active_donor_refused_without_publication']
   assert abs(D(probe['physical_fixed_origin_residual_J_m2']))<=D.from_float(1e-5)and D(probe['independent_root_error_C'])<=D('1e-10')
  compilers.add((v['compiler_sha256'],v['optimization']));reports.append(dict(original_HTTP_id=a['id'],original_HTTP_sha256=v['original_HTTP_sha256'],compiler_sha256=v['compiler_sha256'],optimization=v['optimization'],maximum=v['maximum'],gross_donor_controls=3))
 assert compilers=={(c,o)for c in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')for o in('O0','O2')}
 return dict(status='ORIGINAL_NATIVE4_OPEN_RIGID_SOIL_PRESCRIBED_LIQUID_FULL_ENERGY_GROSS_DONOR_REFUSAL_AND_COLD_QUALIFIED',actual_scientific_actor=SCI,original_run_id=48592303022,actual_independent_reader=READER,compact_data=DATA,compact_sha256=SHA,original_HTTP_data=r['raw_data'],original_reports=reports,semantic_dependencies=len(deps)-len(metadata),old_closed_owner_executed=False,new_models=0,all_four_native_physical_continuation_words_exact=True,general_coupled_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')

def parallel_admission():
 receipt=json.loads(git('show','2f3bebe640462401bc34a7b05c2f8881a021b61c:integration/macro-table12/ADMISSION_CUSTODY.json'))
 body=git('show',receipt['commit']+':'+receipt['path']);assert len(body)==receipt['bytes']and H(body)==receipt['sha256']
 with zipfile.ZipFile(io.BytesIO(body))as z:
  assert z.testzip()is None;mf=json.loads(z.read('manifest.json'));proof=json.loads(z.read('ADMISSION_PROOF.json'));assert proof==mf['proof']
  for row in mf['files']:
   b=z.read(row['path']);assert len(b)==row['bytes']and H(b)==row['sha256']
  assert proof['whole_C_S_M_trees_exact']and proof['all_original_source_raw_science_reports_exact']and proof['selected_C_original_HTTP_report_exact']and proof['selected_M_original_HTTP_report_exact']
  reports=[]
  for key,name in [('actual_C','ACTUAL_C.json'),('genuine_S','GENUINE_S.json'),('canonical_M','ACTUAL_M.json')]:
   actor=proof[key];assert actor==receipt[key]and git('rev-parse',actor+'^{tree}').decode().strip()==proof['tree'];r=json.loads(z.read(name));assert r['source'].pop('actual_head')==actor;reports.append(r)
  assert reports[0]==reports[1]==reports[2]and reports[0]['science']['data_commit']=='7deab37459d9bc7a64815f213d99c9a205705969'
  for label,actor in [('S',proof['genuine_S']),('M',proof['canonical_M'])]:
   a=json.loads(z.read(label+'_GIT.json'));assert a['sha']==actor and a['tree']['sha']==proof['tree']and a['verification']['verified']
   assert git('show','-s','--format=%P',actor).decode().split()==[p['sha']for p in a['parents']]==['f50dcf99a73c92411352790b8ce780499ac90528',proof['actual_C']]
 return dict(status='ACTUAL_ADMITTED_MACRO_TABLE12_C_GENUINE_S_M_ORIGINAL_REPORTS_PRESERVED',canonical_metadata='2f3bebe640462401bc34a7b05c2f8881a021b61c',admission_data=receipt['commit'],admission_sha256=receipt['sha256'],raw_science_data='7deab37459d9bc7a64815f213d99c9a205705969',all_original_roles_inherited_unchanged=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False,new_models=0)
