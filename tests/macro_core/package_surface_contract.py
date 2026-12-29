"""Preserve actual surface refusal and original source boundary component proof."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args();raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 labels=[f'{kind}-{v}-{n}'for v in('O0','O2')for kind,n in[('surface-refusal',126),('original-surface-contract',127),('original-surface-contract',128)]]
 data={n:json.loads((raw/n/'result.json').read_text())for n in labels};stats=[];files=[]
 prefix='forcing-window-day-cold-next2-final.bin'
 for v in('O0','O2'):
  d=data[f'original-surface-contract-{v}-128'];assert d['complete']and len(d['rows'])==21
  d0=data[f'original-surface-contract-{v}-127'];assert not d0['complete'];assert not data[f'surface-refusal-{v}-126']['complete']
  source=raw/f'partial-perched-day3-{v}-122/final.bin-refusal-origin.bin';p=raw/f'surface-refusal-{v}-126'
  assert(p/(prefix+'-refusal-origin.bin')).read_bytes()==source.read_bytes();assert(p/(prefix+'-restored-initial.bin')).read_bytes()==source.read_bytes()
  ls=next(iter(data[p.name]['runs'].values()))['stdout'].splitlines();macro=[l.split()for l in ls if l.strip().startswith('ANDELST_SURFACE_MACRO ')];assert any(int(l[5])==22 for l in macro)and any(int(l[5])==1 for l in macro)
  limits=[l.split()[1:]for l in ls if l.strip().startswith('ANDELST_SURFACE_LIMITS ')];assert all(all(float(x)==1 for x in l)for l in limits)
  stats.append(dict(optimization=v,original_component_rows=21,nearby_source_top_nodes=[x[5]for x in d['rows'][:7]],corrected_top_nodes=[x[8]for x in d['rows'][:7]],actual_gap_deficit_cm=d['rows'][0][3],critical_volume_cm=d['rows'][0][4],negative_controls_exact=14,point_rows_sha256=d['point_rows_sha256'],natural_refusal_owner_exact=True))
 assert stats[0]['point_rows_sha256']==stats[1]['point_rows_sha256']
 for name,d in data.items():
  files += [('raw/'+name+'/'+f.name,f)for f in(raw/name).iterdir()if f.is_file()]
  for row in d.get('objects',[]):
   f=row.get('compiled_snapshot')
   if f:assert sha(f)==row['source_sha256'];files.append(('producer/'+name+'/'+Path(f).name,Path(f)))
  for row in d.get('compile',[]):
   if 'source' in row:files.append(('producer/'+name+'/'+Path(row['source']).name,Path(row['source'])))
 for n in('tests/macro_core/original_surface_contract.py','tests/macro_core/package_surface_contract.py','integration/macro-core-priority04/SURFACE_CONNECTION_CONTRACT.md'):
  files.append(('sealing-source/'+n,ROOT/n))
 original=a.work_root/'macro-complete01-O2/original-worker-reference/build/swap-selected/calcgwl.f90';files.append(('authority/original-calcgwl.f90',original))
 manual=Path('C:/Users/Veldh012/swap431-contract06-work/sources/full_manual.txt');text=manual.read_text(encoding='utf-8',errors='strict');excerpt='\n'.join(text.splitlines()[6310:6330]);fragment=raw/'original-surface-contract-O2-128/manual-printed102-excerpt.txt';fragment.write_text(excerpt,encoding="utf-8");files.append(('authority/manual-printed102-excerpt.txt',fragment))
 archive=dest/'PRIORITY04_SURFACE_CONNECTION_CONTRACT_EVIDENCE.zip';manifest=[];members=set()
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest;manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='ORIGINAL_CALCGWL_SURFACE_INDEX_PRIORITY_DEFECT_COMPONENT_CONFIRMED_O0_O2',scope='Actual same-state refusal and original source component controls only; no corrected core implementation or trajectory admission.',statistics=stats,authority=dict(original_calcgwl_sha256=sha(original),original_source_archive_sha256='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151',manual_pdf_sha256='1cf1c350870fc7f7923dc17878fefa0dd2dc58b40fffb34b8d255d5a7fd2a82e',manual_text_sha256=sha(manual),printed_page=102),contract='A found saturated surface cell below the critical separating deficit must follow the existing saturated continuation. Exhausted index is a termination only if no saturated cell was found. Other volume/head/flux/stock rules unchanged.',qualification_scope='Only originalCALCGWL/caller compiled O0/O2, other original donor objects verified O2.127CLI wrapper failure retained;128uses original CLI and reaches all21points. No dynamic model steps.',archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),next_batch='Implement one-condition physical restoration under explicit509401immutable input identity. Qualify actual509301origin transfer, same-state rates, negative/rollback/directretry and own cold under O0/O2and20sroute cap; no full-prefix relabelling.',MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_SURFACE_CONNECTION_CONTRACT_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
if __name__=='__main__':main()
