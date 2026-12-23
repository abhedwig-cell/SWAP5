"""One fixed original trajectory via actual daily native states, no parameter selection."""
import argparse,json,math,struct,subprocess,sys,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser()
 for k in('prefix','initial','day2','day3','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--resume',type=Path)
 p.add_argument('--last-day',type=int,choices=(66,230),required=True);a=p.parse_args();d=json.loads(a.prefix.read_text());d2=json.loads(a.day2.read_text());d3=json.loads(a.day3.read_text())
 assert not d.get('canopy_endpoint_control',False)
 assert all(x['complete']for x in(d,d2,d3))and d['macro_hydraulic_profile']['name']in('surface-connected-initial','wet-wall-initial','continuous-head-initial')and d['perched_jacobian_enabled'];assert a.last_day in(66,230)
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 init=json.loads(a.initial.read_text());b=(a.initial.parent/'initial-context.bin').read_bytes();assert sha(a.initial.parent/'initial-context.bin')==init['payload_sha256'];f={x['name']:x for x in init['schema']}
 arrays={k:struct.unpack('<112d',b[f[k]['offset']:f[k]['offset']+f[k]['bytes']])for k in('dz','matrix_area','theta')};iw=f['water']
 storage0=math.fsum(t*z*m for t,z,m in zip(arrays['theta'],arrays['dz'],arrays['matrix_area']))+math.fsum(struct.unpack('<'+str(iw['bytes']//8)+'d',b[iw['offset']:iw['offset']+iw['bytes']]))
 def inventory(path):
  b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0];w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert(n,nd,w[3])==(112,5,d['macro_hydraulic_profile']['parameter_id']);water=start+7+nd+4*nd*n
  return math.fsum(arrays['dz'][i]*arrays['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 def rows(text):return[list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
 r1=next(x for run in d['runs'].values()for x in rows(run['stdout'])if x[0]==1);r2=next(x for run in d2['runs'].values()for x in rows(run['stdout'])if x[0]==2);r3=next(x for x in rows(d3['run']['stdout'])if x[0]==3)
 total_in=r1[3]+r2[3]+r3[3];total_out=r1[4]+r2[4]+r3[4]
 names=[n for n in d3['files']if n.endswith('-day-3.bin')];assert len(names)==1;origin=a.day3.parent/names[0];assert sha(origin)==d3['files'][names[0]]['sha256'];seed=inventory(origin)-storage0-total_in+total_out;assert abs(seed)<1e-9
 start_day=3
 if a.resume:
  previous=json.loads(a.resume.read_text());assert previous['complete']and previous['parameter_id']==d['macro_hydraulic_profile']['parameter_id']
  assert previous['prefix_receipt_sha256']==sha(a.prefix)and previous['last_selected_day']==66 and a.last_day==230
  last=previous['days'][-1];assert last['day']==66 and last['outcome']=='COMPLETED'
  child_receipt=Path(last['result_path']);assert sha(child_receipt)==last['receipt_sha256']
  origin=child_receipt.parent/'day-final.bin-day-67.bin';assert sha(origin)==last['boundary_sha256']
  total_in=last['total_in_to_boundary_cm'];total_out=last['total_out_to_boundary_cm'];start_day=67
  seed=inventory(origin)-storage0-total_in+total_out;assert abs(seed)<1e-9
 elif a.last_day!=66:raise ValueError('Preharvest continuation requires exact prior original prefix receipt')
 result=dict(scope=f"One declared{d['macro_hydraulic_profile']['parameter_id']}original forcing trajectory, fixed parameters/policy, actual own native daily continuation. Hard20sper native route, stop on first refusal/censor or original-initial cumulative1e-9water-budget failure. No solver parameter campaign.",origin_aware_rain_clock=d.get('origin_aware_rain_clock',False),optimization=d['optimization'],parameter_id=d['macro_hydraulic_profile']['parameter_id'],prefix_receipt_sha256=sha(a.prefix),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),start_day=start_day,last_selected_day=a.last_day,selected_endpoint_days=a.last_day+1+.002,initial_inventory_cm=storage0,seed_original_initial_to_day3_residual_cm=seed,days=[],complete=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 persist()
 if a.resume:result['resume_receipt_sha256']=sha(a.resume)
 for day in range(start_day,a.last_day+1):
  assert struct.unpack_from('<d',origin.read_bytes(),88)[0]==day;child=out/f'day-{day:03d}';args=[sys.executable,'-B',str(ROOT/'tests/macro_core/current_profile_day.py'),'--prefix',str(a.prefix),'--origin',str(origin),'--day',str(day),'--result-dir',str(child)]
  c=subprocess.run(args,cwd=ROOT,capture_output=True,text=True);(out/f'day-{day:03d}-driver.log').write_text(c.stdout+c.stderr)
  record=dict(day=day,origin_sha256=sha(origin),driver_returncode=c.returncode,result_path=str(child/'result.json'))
  if not(child/'result.json').exists():result.update(outcome='DRIVER_FAILURE',failed_day=day);result['days'].append(record);persist();break
  cd=json.loads((child/'result.json').read_text());record.update(receipt_sha256=sha(child/'result.json'),outcome=cd['outcome']);result['days'].append(record)
  if c.returncode or not cd['complete']:result.update(outcome=cd['outcome'],failed_day=day);persist();print(d['optimization'],day,result['outcome'],flush=True);break
  rr=rows(cd['run']['stdout']);boundary=next(x for x in rr if x[0]==day+1);last=rr[-1];assert last[0]==day+1+.002
  next_names=[n for n in cd['files']if n.endswith(f'-day-{day+1}.bin')];assert len(next_names)==1;next_origin=child/next_names[0];assert sha(next_origin)==cd['files'][next_names[0]]['sha256']
  end_native=Path(cd['run']['argv'][4]);assert sha(end_native)==cd['files'][end_native.name]['sha256']
  independent_boundary=inventory(next_origin)-storage0-total_in-boundary[3]+total_out+boundary[4]
  independent_endpoint=inventory(end_native)-storage0-total_in-last[3]+total_out+last[4]
  maximum_observed=max(abs(x[2]-storage0-total_in-x[3]+total_out+x[4])for x in rr)
  record.update(native_seconds=cd['run']['seconds'],end_days=last[0],boundary_sha256=sha(next_origin),endpoint_sha256=sha(end_native),original_initial_boundary_inventory_residual_cm=independent_boundary,original_initial_endpoint_inventory_residual_cm=independent_endpoint,maximum_original_initial_observed_interval_residual_cm=maximum_observed,total_in_to_boundary_cm=total_in+boundary[3],total_out_to_boundary_cm=total_out+boundary[4])
  if max(abs(independent_boundary),abs(independent_endpoint),maximum_observed)>1e-9:
   result.update(outcome='ORIGINAL_INITIAL_PERIOD_BUDGET_REFUSAL',failed_day=day);persist();print(d['optimization'],day,result['outcome'],independent_endpoint,flush=True);break
  total_in+=boundary[3];total_out+=boundary[4];origin=next_origin;persist()
  if day%5==0 or day>=64:print(d['optimization'],'day',day,'completed',round(cd['run']['seconds'],3),'seconds','whole-residual',independent_endpoint,flush=True)
 else:result.update(outcome='COMPLETED',complete=True,final_endpoint_days=a.last_day+1+.002);persist();print(d['optimization'],'ORIGINAL_PREFIX_COMPLETE',a.last_day+1+.002,flush=True)
if __name__=='__main__':main()
