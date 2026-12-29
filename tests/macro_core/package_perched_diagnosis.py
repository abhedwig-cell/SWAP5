"""Seal actual manual-prefix and perched-Jacobian diagnosis, including censors."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 phases=[('manual-initial-prefix',106),('manual-prefix-cold',107),('manual-next-day',108),('manual-own-day3',109),('manual-work',110),('manual-perched-fd',111),('manual-perched-fd',112),('manual-perched-enabled',113),('manual-perched-day3',114),('manual-perched-top-fd',115),('manual-perched-iterations',116)]
 labels=[f'{kind}-{v}-{n}'for v in ('O0','O2')for kind,n in phases]
 data={n:json.loads((raw/n/'result.json').read_text())for n in labels}
 init=json.loads((raw/'original-initialization-003/result.json').read_text());b=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in init['schema']}
 ar={k:struct.unpack('<112d',b[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in ('dz','matrix_area','theta')}
 iw=fields['water'];initial=math.fsum(t*d*f for t,d,f in zip(ar['theta'],ar['dz'],ar['matrix_area']))+math.fsum(struct.unpack('<'+str(iw['bytes']//8)+'d',b[iw['offset']:iw['offset']+iw['bytes']]))
 def inventory(f):
  b=f.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0];w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert(n,nd)==(112,5);water=start+7+nd+4*nd*n
  return math.fsum(ar['dz'][i]*ar['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 def rows(text):return[list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
 stats=[]
 for v in ('O0','O2'):
  for n in (106,107,108,110,112,113):assert data[next(f'{k}-{v}-{n}'for k,num in phases if num==n)]['complete']
  for n in (109,111,114,115,116):assert not data[next(f'{k}-{v}-{n}'for k,num in phases if num==n)]['complete']
  assert data[f'manual-own-day3-{v}-109']['outcome']=='CENSORED_WALL_20'
  first=max(data[f'manual-initial-prefix-{v}-106']['runs'].values(),key=lambda x:len(rows(x['stdout'])));second=data[f'manual-next-day-{v}-108']
  second_run=next(x for x in second['runs'].values()if len(rows(x['stdout']))>2)
  r1=next(x for x in rows(first['stdout'])if x[0]==1.0);r2=rows(second_run['stdout']);r2day=next(x for x in r2 if x[0]==2.0)
  prefix_res=inventory(raw/f'manual-next-day-{v}-108/next-day.bin')-initial-r1[3]-r2[-1][3]+r1[4]+r2[-1][4];assert abs(prefix_res)<1e-9
  endpoint=raw/f'manual-next-day-{v}-108/cold2.bin'
  for k,n in [('manual-work',110),('manual-perched-fd',112)]:assert(raw/f'{k}-{v}-{n}/forcing-window-day-cold-next2-final.bin').read_bytes()==endpoint.read_bytes()
  enabled=data[f'manual-perched-enabled-{v}-113'];erow=rows(enabled['run']['stdout'])[-1];eres=inventory(raw/f'manual-perched-enabled-{v}-113/final.bin')-inventory(raw/f'manual-next-day-{v}-108/day2.bin')-erow[3]+erow[4];assert abs(eres)<1e-9
  day=data[f'manual-perched-day3-{v}-114'];assert day['outcome']=='MODEL_REFUSAL';drows=rows(day['run']['stdout']);end=drows[-1][0];assert abs(end-2.206)<1e-12
  whole=inventory(raw/f'manual-perched-day3-{v}-114/final.bin-refusal-origin.bin')-initial-r1[3]-r2day[3]-drows[-1][3]+r1[4]+r2day[4]+drows[-1][4];assert abs(whole)<1e-9
  fd=next(iter(data[f'manual-perched-fd-{v}-112']['runs'].values()))['stdout'];fdrows=[l.split()for l in fd.splitlines()if l.strip().startswith('ANDELST_PERCHED_FD ')];assert len(fdrows)==8
  error=max(float(x[5])for x in fdrows);assert error<1e-10
  full=next(iter(data[f'manual-perched-iterations-{v}-116']['runs'].values()))['stdout'];partial=max(float(l.split()[5])for l in full.splitlines()if l.strip().startswith('ANDELST_PERCHED_FD '));assert partial>.17
  stats.append(dict(optimization=v,original_initial_inventory_cm=initial,whole_initial_to_day2_002_residual_cm=prefix_res,selected_interval_enabled_inventory_residual_cm=eres,whole_initial_to_refusal_residual_cm=whole,refusal_time_days=end,full_cell_FD_maximum_error=error,omitted_partial_top_FD_maximum_error=partial,baseline_work=[20,13,7,13,0,0,34,754,1455],enabled_work=[1,0,1,0,0,0,3,9,9],refusal_origin_sha256=sha(raw/f'manual-perched-day3-{v}-114/final.bin-refusal-origin.bin')))
 assert stats[0]['refusal_origin_sha256']==stats[1]['refusal_origin_sha256']
 files=[]
 for label,d in data.items():
  files += [('raw/'+label+'/'+f.name,f)for f in(raw/label).iterdir()if f.is_file()]
  for row in d.get('objects',[]):
   snap=row.get('compiled_snapshot')
   if snap:
    f=Path(snap);assert sha(f)==row['source_sha256'];files.append(('producer/'+label+'/'+f.name,f))
 for n in ('tests/macro_core/andelst.py','tests/macro_core/andelst_initial_case.f90','tests/macro_core/package_perched_diagnosis.py','integration/macro-core-priority04/PERCHED_TANGENT_CONTRACT.md'):
  files.append(('sealing-source-not-retroactive-producer/'+n,ROOT/n))
 archive=dest/'PRIORITY04_MANUAL_PREFIX_PERCHED_DIAGNOSIS.zip';manifest=[];members=set()
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest;manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='ACTUAL_MANUAL_INITIAL_PREFIX_AND_PERCHED_DIAGNOSIS_O0_O2',statistics=stats,scope='Actual509301prefix from original initial state to2.002, own daily/cold states. One planned day2to3.002without tangent censored20sbothvariants; with existing full-cell tangent naturally refuses2.206. Not a complete day3or historical period qualification.',diagnostic_failure='111generator variable shadowing bypassed optional bootstrap injection and used direct test route, ending on rain assertion. Original raw retained.112corrects the generator and matches uninstrumented fullnative endpoint exactly.111is not a production route pass.',derivative_scope='Full-cell tangent matches fullmacro columns at actualorigin. Partial top excluded by existing numerical policy;120FDrows per variant during30full-step derivative observations locate missing partial-top chain. All actual stock factors1.',archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),next_batch='Qualify separately designed analytic partial-top water-level chain with the unchanged physical flux and existing low-rank provider channel. Then original own continuation under20s; no raised budgets.',MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_PERCHED_DIAGNOSIS_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
if __name__=='__main__':main()
