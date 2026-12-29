"""Read complete actual normalized science and authenticated original reference."""
import argparse,hashlib,json,math,struct,sys,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01';sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_season13 import verify_bundle
from native_inventory import read_native
from macro_project import check_components
from physical_normalized13 import physical_words
from oracle_normalized13 import views,inspect_day
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--prefix',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--reference-root',type=Path);p.add_argument('--reference-zip',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--previous-bundle',type=Path);p.add_argument('--views-output',type=Path);a=p.parse_args();assert bool(a.reference_root)!=bool(a.reference_zip);assert not a.output.exists();meta,_=verify_bundle(a.bundle);opt=meta['build']['optimization'];hot=a.work/'full481';result=json.loads((hot/'RESULT.json').read_text());assert result['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'and result['accepted_day']==481;mass=json.loads((a.work/'FULL_AUDIT13.json').read_text());assert mass['complete']and mass['compiler_calls']==mass['model_calls']==0;rows=[json.loads(s)for s in(hot/'daily.jsonl').read_text().splitlines()];assert len(rows)==481
 j=dict(status='RUNNING',opt=opt,scope='Actual481day normalized common active crop/phase seasonal extension; original field only, no WOFOST/TSUM or macro thermal/chemistry or universal cross-host byte claim.',checks=[])
 def save():a.output.write_text(json.dumps(j,indent=2)+'\n')
 save()
 try:
  if a.previous_bundle:
   from binding_impact13 import verify_previous,verify_compiled_identity
   previous_meta,impact=verify_previous(a.previous_bundle);image=verify_compiled_identity(a.previous_bundle,a.bundle);assert result['binding']==previous_meta['binding'];j['validation_binding_extension']=dict(impact=impact,compiled_identity=image,actual_full_trajectory_binding=result['binding'],current_verified_bundle_binding=meta['binding'],fresh_current_head_full_model_claim=False)
  else:assert result['binding']==meta['binding']
  if a.reference_zip:
   expected=json.loads((D/'SOURCE_AND_RAW_CUSTODY12.json').read_text())['actual_binary_parts'][a.reference_zip.name];assert H(a.reference_zip.read_bytes())==expected['sha256'];archive=zipfile.ZipFile(a.reference_zip);assert archive.testzip() is None;base='macro12/arch-mod12-macro-'+opt+'/'
   def read_ref(name):return archive.read(base+name)
   authority=dict(kind='Actual accepted independent Linux12 original raw API ZIP',path=a.reference_zip.name,sha256=expected['sha256'],immutable_actor='207f03edf4412848d4f1b48925422d960af7e72b',run=49794749059)
  else:
   manifest=json.loads((D/('MACRO12_RAW.json'if opt=='O0'else'MACRO12_O2_RAW.json')).read_text())
   def read_ref(name):
    body=(a.reference_root/name).read_bytes();assert H(body)==manifest['members'][a.reference_root.name+'/'+name]['sha256'];return body
   authority=dict(kind='Actual Windows12 original native bytes authenticated against accepted raw manifest',path=str(a.reference_root),manifest='MACRO12_RAW.json'if opt=='O0'else'MACRO12_O2_RAW.json',immutable_actor='8cfb0903893ef5f850ea6b68bf37216fb122ca5d')
  app=json.loads(read_ref('macro-release06-'+opt+'/build006/APPLICATION.json'));old_id=app['project']['material_id'];new_id=meta['project']['material_id'];original_rows=[json.loads(s)for s in read_ref('macro-release06-evidence/public-run/daily.jsonl').decode().splitlines()];assert len(original_rows)==481
  original_material=read_ref('macro-release06-'+opt+'/build006/input/native-input/material.bin');normalized_material=(a.bundle/'input/native-input/material.bin').read_bytes();assert len(original_material)==len(normalized_material);words=(len(original_material)-4)//8;x=struct.unpack('<'+str(words)+'q',original_material[:-4]);y=struct.unpack('<'+str(words)+'q',normalized_material[:-4]);assert x[0]==50701 and y[0]==50702 and x[4]==old_id and y[4]==new_id;assert all(u==v for i,(u,v)in enumerate(zip(x,y))if i not in (0,4))
  calendar,knots=views(a.bundle,meta);harvests=[];daily=[];routes=json.loads((a.prefix/'RESULT.json').read_text())['day_routes']+result['day_routes'];assert len(routes)==481 and [r['day']for r in routes]==list(range(1,482));assert all(r['returncode']==0 and not r['censored']and r['seconds']<=r['limit_seconds']==20 and r['deadline_includes_process_creation']for r in routes)
  previous=None;comparisons=0;origin=None;ins=[];outs=[];max_daily=max_period=0.0;initial_stocks=None;component_sums=[[]for _ in range(10)]
  for day,row in enumerate(rows,1):
   folder=(a.prefix if day<=2 else hot)/f'day-{day:04d}';text=(folder/'stdout').read_text();observed=inspect_day(text,day,calendar[day-1]);daily.append(dict(day=day,**calendar[day-1],**observed))
   for line in text.splitlines():
    words=line.split()
    if words and words[0]=='PROJECT_HARVEST':harvests.append(int(float(words[1])))
   for name in ('native.bin-initial.bin','native.bin'):
    old=read_ref(f'macro-release06-evidence/public-run/day-{day:04d}/'+name);new=(folder/name).read_bytes();physical_words(old,new,old_id,new_id);comparisons+=1
   initial=(folder/'native.bin-initial.bin').read_bytes();final=(folder/'native.bin').read_bytes()
   if previous is not None:assert initial==previous
   previous=final;assert{n:v for n,v in row.items()if n!='native_sha256'}=={n:v for n,v in original_rows[day-1].items()if n!='native_sha256'}
   start_state=read_native(initial,normalized_material);end_state=read_native(final,normalized_material);assert start_state['clock']==day-1 and end_state['clock']==day and end_state['sha256']==row['native_sha256'];assert start_state['stocks_cm']==row['stocks_start_cm']and end_state['stocks_cm']==row['stocks_end_cm'];check_components(row['components_cm'],start_state['stocks_cm'],end_state['stocks_cm'],row['maximum_child_component_residual_cm'])
   if origin is None:origin=start_state['stock_cm'];initial_stocks=start_state['stocks_cm']
   ins.append(row['in_cm']);outs.append(row['out_cm']);assert all(math.isfinite(x)for x in(ins[-1],outs[-1]));daily_mass=math.fsum([end_state['stock_cm'],-start_state['stock_cm'],-ins[-1],outs[-1]]);period_mass=math.fsum([end_state['stock_cm'],-origin,-math.fsum(ins),math.fsum(outs)]);assert max(abs(daily_mass),abs(period_mass))<=1e-9;max_daily=max(max_daily,abs(daily_mass));max_period=max(max_period,abs(period_mass))
   for i,x in enumerate(row['components_cm']):component_sums[i].append(x)
  assert harvests==[232,481]and[sum(v['crop']==i for v in daily)for i in(1,0,2)]==[232,133,116]
  assert all(math.fsum(v['actual_root_cm']for v in daily if v['crop']==ci)>0 for ci in(1,2))and all(v['actual_root_cm']==0 for v in daily if v['crop']==0)
  cold=json.loads((a.work/'COLD_REPORT13.json').read_text());assert cold['status']=='ACTUAL_NORMALIZED_COMPLETE_NATIVE_COLD_AND_SELECTED_EXTERNAL_KNOT_HARVEST_ROTATION_COLD_PASS';assert len(cold['events'])==len(cold['selected_external_host_ranges'])and all(v['all_own_native_bytes_and_original_initial_history_exact']for v in cold['events'])
  owners=[]
  for day in(1,63,116,231,366,428,480):
   folder=a.work/('owner-day'+str(day));v=json.loads((folder/'REPORT13.json').read_text());assert v['status']=='ACTUAL_SEASONAL_MACRO_PROCESS_REFUSAL_FULL_ROLLBACK_INDEPENDENT_RETRY_AND_COLD_PASS'and v['rejection_headcalc_calls']>0;assert all(e['returncode']==0 and not e['censored']and e['seconds']<=e['limit_seconds']==20 for e in v['events']);assert(folder/'retry.bin-rejected.bin').read_bytes()==(folder/'retry.bin-initial.bin').read_bytes();assert(folder/'retry.bin').read_bytes()==(folder/'direct.bin').read_bytes();assert(folder/'cold-half.bin').read_bytes()==(folder/'two-half.bin').read_bytes();owners.append(dict(day=day,actual_accepted_root_cm=v['accepted_root_amount_cm'],actual_rejection_work=v['rejection_headcalc_calls']))
  preservation=json.loads((a.work/'bounded-current-preservation/REPORT13.json').read_text());assert preservation['status']=='ACTUAL_CURRENT_BOUNDED_ZERO10_CROP09_V2_AND_PHASE11_OWNERS_PASS'
  totals=list(map(math.fsum,component_sums));matrix=math.fsum([end_state['stocks_cm'][0],-initial_stocks[0],-totals[2],-totals[4],-totals[5],-totals[6]]);macro=math.fsum([end_state['stocks_cm'][1],-initial_stocks[1],-totals[3],-totals[7],totals[8],totals[9]]);assert max(abs(matrix),abs(macro),abs(math.fsum(totals[2:4])))<=1e-9
  (a.views_output or a.work/'SEASON_VIEWS13.json').write_text(json.dumps(daily,indent=2)+'\n')
  j['current_inventory_validator_full_readback']=dict(native_images=962,maximum_daily_mass_cm=max_daily,maximum_original_initial_mass_cm=max_period,whole_matrix_residual_cm=matrix,whole_macro_residual_cm=macro,whole_internal_exchange_residual_cm=math.fsum(totals[2:4]),actual_trajectory_binding=result['binding'],current_verification_binding=meta['binding'],model_calls=0)
  j.update(status='ACTUAL_FULL_NORMALIZED_ACTIVE_SEASONS_SOURCE_NATIVE_MASS_ROLLBACK_COLD_AUDIT_PASS',complete_days=481,source_prescribed_active_crop_days=[232,116],bare_days=133,actual_harvests=harvests,actual_source_windows=sum(v['source_windows']for v in daily),actual_root_receipts=sum(v['accepted_root_receipts']for v in daily),actual_complete_crop_root_cm={str(ci):math.fsum(v['actual_root_cm']for v in daily if v['crop']==ci)for ci in(1,2)},maximum_CDF_oracle_difference=max(v['maximum_CDF_difference']for v in daily),all_reachable_source_knots=knots,every_normalized_native_day_is_own_exact_cold=True,actual_original_physical_native_comparisons=comparisons,only_material_packet_schema_and_identity_differ=True,all_other_material_and_native_physical_words_exact=True,all_daily_physical_and_flux_records_exact_to_original_reference=True,reference_authority=authority,owners=owners,mass_audit='FULL_AUDIT13.json',max_original_initial_mass_cm=mass['maximum_original_initial_residual_cm'],max_daily_mass_cm=mass['maximum_daily_residual_cm'],max_native_day_seconds=max(r['seconds']for r in routes),native_limit_seconds=20,model_calls=0,compiler_calls=0,canonical_admitted=False)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],opt,flush=True)
if __name__=='__main__':main()
