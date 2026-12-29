"""Preserve complete selected original-initial water prefix and own65/66native controls."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args();raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01';files=[];stats=[]
 init=json.loads((raw/'original-initialization-003/result.json').read_text());b=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in init['schema']};ar={k:struct.unpack('<112d',b[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in('dz','matrix_area','theta')};iw=fields['water']
 initial=math.fsum(t*d*m for t,d,m in zip(ar['theta'],ar['dz'],ar['matrix_area']))+math.fsum(struct.unpack('<'+str(iw['bytes']//8)+'d',b[iw['offset']:iw['offset']+iw['bytes']]))
 def inventory(f):
  b=f.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0];w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0];n=w[13];start=26+2*n;nd=w[start+2];assert(n,nd,w[3])==(112,5,509401);water=start+7+nd+4*nd*n
  return math.fsum(ar['dz'][i]*ar['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 def rows(text):return[list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
 for v in('O0','O2'):
  root=raw/f'local-clock-original-prefix-{v}-157';d=json.loads((root/'result.json').read_text());assert d['complete']and d['outcome']=='COMPLETED'and d['origin_aware_rain_clock'];assert len(d['days'])==64 and[d0['day']for d0 in d['days']]==list(range(3,67))
  first=json.loads((raw/f'local-clock-fixed-prefix-{v}-152/result.json').read_text());second=json.loads((raw/f'local-clock-fixed-day2-{v}-154/result.json').read_text());third=json.loads((raw/f'local-clock-fixed-day3-{v}-155/result.json').read_text())
  r1=next(x for run in first['runs'].values()for x in rows(run['stdout'])if x[0]==1);r2=next(x for run in second['runs'].values()for x in rows(run['stdout'])if x[0]==2);r3=next(x for x in rows(third['run']['stdout'])if x[0]==3)
  total_in=r1[3]+r2[3]+r3[3];total_out=r1[4]+r2[4]+r3[4];maximum=0.0;outer=0;native_seconds=[];own_cold=[]
  for record in d['days']:
   day=record['day'];child=root/f'day-{day:03d}';cd=json.loads((child/'result.json').read_text());assert cd['complete']and sha(child/'result.json')==record['receipt_sha256'];rr=rows(cd['run']['stdout']);end=next(x for x in rr if x[0]==day+1);last=rr[-1];assert last[0]==day+1+.002
   boundary=child/f'day-final.bin-day-{day+1}.bin';endpoint=child/'day-final.bin';assert sha(boundary)==record['boundary_sha256']and sha(endpoint)==record['endpoint_sha256'];assert cd['run']['seconds']<20
   e1=inventory(boundary)-initial-total_in-end[3]+total_out+end[4];e2=inventory(endpoint)-initial-total_in-last[3]+total_out+last[4];assert abs(e1-record['original_initial_boundary_inventory_residual_cm'])<1e-12 and abs(e2-record['original_initial_endpoint_inventory_residual_cm'])<1e-12
   observed=max(abs(x[2]-initial-total_in-x[3]+total_out+x[4])for x in rr);maximum=max(maximum,abs(e1),abs(e2),observed);assert maximum<1e-9;outer+=len(rr);native_seconds.append(cd['run']['seconds']);total_in+=end[3];total_out+=end[4]
  for boundary_day in(65,66,67):
   cold=raw/f'local-clock-cold{boundary_day}-{v}-158';c=json.loads((cold/'result.json').read_text());assert c['complete']and c['run']['seconds']<20;hot=root/f'day-{boundary_day-1:03d}/day-final.bin';origin=root/f'day-{boundary_day-1:03d}/day-final.bin-day-{boundary_day}.bin';assert(cold/'cold.bin').read_bytes()==hot.read_bytes()and(cold/'cold.bin-restored-initial.bin').read_bytes()==origin.read_bytes();own_cold.append(dict(day=boundary_day,endpoint_sha256=sha(hot),seconds=c['run']['seconds']))
   files += [('raw/'+cold.name+'/'+f.name,f)for f in cold.iterdir()if f.is_file()]
  stats.append(dict(optimization=v,original_initial_inventory_cm=initial,actual_endpoint_days=67.002,completed_original_whole_days=67,continued_daily_routes=64,continued_outer_intervals=outer,maximum_original_initial_inventory_residual_cm=maximum,final_original_initial_inventory_residual_cm=d['days'][-1]['original_initial_endpoint_inventory_residual_cm'],maximum_native_daily_seconds=max(native_seconds),day65_66_67_own_cold=own_cold,day67_002_native_sha256=sha(root/'day-066/day-final.bin')))
  files += [('raw/'+root.name+'/'+f.relative_to(root).as_posix(),f)for f in root.rglob('*')if f.is_file()]
 assert stats[0]['day67_002_native_sha256']==stats[1]['day67_002_native_sha256']
 for day in range(3,67):
  for suffix in('day-final.bin',f'day-final.bin-day-{day+1}.bin'):
   assert(raw/f'local-clock-original-prefix-O0-157/day-{day:03d}'/suffix).read_bytes()==(raw/f'local-clock-original-prefix-O2-157/day-{day:03d}'/suffix).read_bytes()
 for n in('tests/macro_core/original_daily_prefix.py','tests/macro_core/current_profile_day.py','tests/macro_core/current_profile_cold.py','tests/macro_core/package_original_day67.py'):
  files.append(('source/'+n,ROOT/n))
 archive=dest/'PRIORITY04_ORIGINAL_DAY67_EVIDENCE.zip';manifest=[];members=set()
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest;manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for x in manifest:
   b=z.read(x['member']);assert len(b)==x['bytes']and hashlib.sha256(b).hexdigest()==x['sha256']
 receipt=dict(outcome='ORIGINAL_INITIAL_WATER_PREFIX_TO_DAY67_002_DAYS65_66_AND_OWN_DAILY_NATIVE_PASS_O0_O2',scope='Actual same509401physical model and origin-aware original rain/crop/weather/drainage application from original initial state. Complete first67water days plus postday67DTMAX, authentic daily source/calendar transitions and exact own native65/66/67cold. Not a full480dayperiod, full heat, harvest/output history, independent application or canonical admission claim.',statistics=stats,source_prefix='PRIORITY04_LOCAL_CLOCK_PREFIX_RECEIPT.json supplies actual0to3prefix and own1/2/3cold, no relabelled earlier forcing frame. All64continuation days use fixed immutable policy and own integer-day native checkpoint; every original-initial observed prefix and independently decoded daily checkpoint stays inside1e-9cm.',budgets='OriginalDTMAX.002,DTMIN1e-5,30Newton/4backtracks/4retries/16committed transactions,6.25e-11allocated transaction mass,1e-9outer/original-initial inventory guard,20sper native route; no source/flux reduction.',archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),next_batch='Promote the scientifically qualified operator selection from test-only wiring to an explicit shared public configuration seam; predeclare limited representative mechanism applications and requalify only their affected surfaces. Keep full historical480day, harvest/output continuity, independent application and canonical admission open.',MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_ORIGINAL_DAY67_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
if __name__=='__main__':main()
