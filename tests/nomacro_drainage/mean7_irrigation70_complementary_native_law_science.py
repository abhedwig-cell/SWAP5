"""Read actual same-build original-object theta and constituent node laws."""
from pathlib import Path
import argparse,hashlib,json,math,struct,subprocess,sys,zipfile
from mean7_constituents61_native_law_science import law
from mean7_constituents61_archive_science import geometry
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','profile','witness','build','report'):p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();assert not a.report.exists()
 assert all(n not in sys.modules for n in ('experimental_project','daily_host','daily_coupling','mean7_dispatch61','mean7_constituents61_native'))
 wr=(a.witness/'RESULT.json').read_bytes();w=json.loads(wr);pr=(a.profile/'RESULT.json').read_bytes();q=json.loads(pr);br=(a.build/'BUILD.json').read_bytes();meta=json.loads(br)
 assert w['status']=='REAL_ORIGINAL_RESTORED_NATIVE_THETA_DZ_READ_ONLY_WITNESS_PASS_ZERO_MODEL_DAYS' and w['Fortran_compiler_commands']==2 and w['native_initializations']==3 and w['physical_model_days']==0
 assert [c['returncode'] for c in w['commands']]==[0,0,100,100,100]
 assert H(pr)==w['original_profile_sha256'] and H(br)==q['actual_BUILD_sha256']==w['actual_BUILD_sha256']==w['original_primary_BUILD_sha256']
 assert q['actual_source']==w['actual_original_primary_source']
 inputs={n:(a.inputs/n).read_bytes() for n in q['input_inventory']};assert all(H(b)==q['input_inventory'][n] for n,b in inputs.items())
 for c in w['commands']:
  for tail in ('stdout','stderr'):assert H((a.witness/(c['role']+'.'+tail)).read_bytes())==c[tail+'_sha256']
 for item in w['actual_linked_objects'].values():assert H(Path(item['path']).read_bytes())==item['sha256']
 rows={r['day']:r for r in map(json.loads,(a.profile/'trajectory/daily.jsonl').read_text().splitlines())};reports=[]
 assert [v['day'] for v in w['observations']]==([1,2,3] if q['days']==4 else [2,5,6])
 for item in w['observations']:
  day=item['day'];source=a.profile/'trajectory'/f'accepted-column-1-day-{day}.zip';raw=source.read_bytes();assert H(raw)==item['original_checkpoint_sha256']
  with zipfile.ZipFile(source) as z:
   manifest=json.loads(z.read('checkpoint.json'));native=z.read('macro.bin');end=z.read('result.end');assert manifest['binding']==meta['binding'] and H(native)==manifest['files']['macro.bin'] and H(end)==manifest['files']['result.end']
  body=(a.witness/('day-'+str(day))/'original/native-theta-dz-witness.bin').read_bytes();assert H(body)==item['native_theta_dz_sha256'] and len(body)==item['native_theta_dz_bytes']
  if 'age_state_cm_day' in rows[day] or 'solute_ledger_mg_cm2' in rows[day]:result=law(body,native,end,inputs,rows[day])
  else:
   n=struct.unpack_from('<i',body)[0];assert n==34 and len(body)==4+16*n
   theta=struct.unpack_from('<34d',body,4);width=struct.unpack_from('<34d',body,4+8*n);assert width==geometry(inputs['Kavg_Szymkiewicz_0001_0034.unf']) and all(math.isfinite(v) and v>0 for v in (*theta,*width))
   error=abs(math.fsum(t*d for t,d in zip(theta,width))-rows[day]['stock_end_cm'][0]);assert error<=1e-10;result=dict(status='INDEPENDENT_ORIGINAL_NATIVE_THETA_WATER_VOLUME_PASS',nodes=n,water_volume_error_cm=error)
  reports.append(dict(day=day,original_checkpoint_sha256=H(raw),**result))
 result=dict(status='INDEPENDENT_SAME_BUILD_ORIGINAL_OBJECT_THETA_AND_CONSTITUENT_NODE_LAWS_PASS_ZERO_MODEL_DAYS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),actual_original_primary_source=q['actual_source'],actual_BUILD_sha256=H(br),actual_witness_report_sha256=H(wr),observations=reports,total_node_observations=102,no_production_loader_or_native_validator_imported=True,compiler_executions=0,model_executions=0,original_roles_unchanged=True,whole_scientific_qualification=False,canonical_admission=False)
 a.report.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
if __name__=='__main__':main()
