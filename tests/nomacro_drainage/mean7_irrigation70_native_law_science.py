"""Independent actual-object theta/CML/CMSY laws, no production loader or model."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,zipfile
from decimal import Decimal
from mean7_constituents61_native_law_science import law
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','profile','witness','original-build','build','report'):p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();assert not a.report.exists()
 assert all(name not in sys.modules for name in ('experimental_project','daily_host','daily_coupling','mean7_dispatch61','mean7_constituents61_native'))
 witness_raw=(a.witness/'RESULT.json').read_bytes();w=json.loads(witness_raw)
 assert w['status']=='REAL_ORIGINAL_RESTORED_NATIVE_THETA_DZ_READ_ONLY_WITNESS_PASS_ZERO_MODEL_DAYS' and w['Fortran_compiler_commands']==2 and w['native_initializations']==3 and w['physical_model_days']==0
 assert [c['returncode'] for c in w['commands']]==[0,0,100,100,100]
 profile_raw=(a.profile/'RESULT.json').read_bytes();q=json.loads(profile_raw);assert H(profile_raw)==w['original_profile_sha256']
 assert q['actual_source']==w['actual_original_primary_source']=='7c54061f294f985c01efbffbab9c1e50ca09cbb9'
 old=(a.original_build/'BUILD.json').read_bytes();current=(a.build/'BUILD.json').read_bytes();assert H(old)==w['original_primary_BUILD_sha256'] and H(current)==w['actual_BUILD_sha256']
 inputs={name:(a.inputs/name).read_bytes() for name in q['input_inventory']};assert all(H(b)==q['input_inventory'][n] for n,b in inputs.items())
 for c in w['commands']:
  for tail in ('stdout','stderr'):assert H((a.witness/(c['role']+'.'+tail)).read_bytes())==c[tail+'_sha256']
 for item in w['actual_linked_objects'].values():assert H(Path(item['path']).read_bytes())==item['sha256']
 rows={r['day']:r for r in map(json.loads,(a.profile/'trajectory/daily.jsonl').read_text().splitlines())};reports=[]
 assert [item['day'] for item in w['observations']]==[2,5,6]
 for item in w['observations']:
  day=item['day'];source=a.profile/'trajectory'/f'accepted-column-1-day-{day}.zip';raw=source.read_bytes();assert H(raw)==item['original_checkpoint_sha256']
  with zipfile.ZipFile(source) as z:
   manifest=json.loads(z.read('checkpoint.json'));native=z.read('macro.bin');end=z.read('result.end')
   assert manifest['binding']==json.loads(old)['binding'] and H(native)==manifest['files']['macro.bin'] and H(end)==manifest['files']['result.end']
  body=(a.witness/('day-'+str(day))/'original/native-theta-dz-witness.bin').read_bytes();assert H(body)==item['native_theta_dz_sha256'] and len(body)==item['native_theta_dz_bytes']
  result=law(body,native,end,inputs,rows[day]);assert result['status']=='INDEPENDENT_NATIVE_ORIGINAL_THETA_CML_CMSY_FREUNDLICH_LAW_PASS' and result['CDE_sorption'] is False
  reports.append(dict(day=day,original_checkpoint_sha256=H(raw),**result))
 result=dict(status='INDEPENDENT_ACTUAL_OBJECT_THETA_CML_CMSY_IRRIGATION70_NATIVE_LAWS_PASS_ZERO_MODEL_DAYS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),actual_original_primary_source=q['actual_source'],actual_base_model_compiled_source=w['actual_base_model_compiled_source'],actual_readonly_diagnostic_observer=w['actual_diagnostic_observer_source'],actual_witness_report_sha256=H(witness_raw),actual_original_BUILD_sha256=H(old),actual_current_BUILD_sha256=H(current),observations=reports,total_node_observations=102,maximum_integrated_absolute_constitutive_error_mg_cm2=str(max(Decimal(r['integrated_absolute_constitutive_error_mg_cm2']) for r in reports)),no_production_loader_or_native_validator_imported=True,compiler_executions=0,model_executions=0,original_roles_unchanged=True,whole_scientific_qualification=False,canonical_admission=False)
 a.report.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))

if __name__=='__main__':main()
