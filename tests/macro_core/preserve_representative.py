"""Preserve public-profile and pre-correction mechanism evidence with original roles."""
import hashlib,json,zipfile
from pathlib import Path
from run import ROOT,sha
WORK=Path('C:/Users/Veldh012/SWAP5-work/01a1d419-6607-7c12-b0dc-f8ae427e8330-3bef53d8')
RAW=WORK/'priority04-core-evidence'
CENTRAL=Path('C:/Users/Veldh012/swap5-macro-complete01/integration/macro-complete01')
def main():
 target=CENTRAL/'PRIORITY04_PUBLIC_REPRESENTATIVE_EVIDENCE.zip';assert not target.exists()
 selected=[]
 for pat in ('public-profile-day65-*-159','representative-core-*-160','representative-core-*-161','representative-core-*-162','representative-core-*-163','representative-core-*-164','representative-core-*-165','representative-grid*-*-166','frozen-contact*-*-167'):
  selected+=list(RAW.glob(pat))
 files={}
 for directory in selected:
  for p in directory.rglob('*'):
   if p.is_file():files['raw/'+p.relative_to(RAW).as_posix()]=p
 for v in ('O0','O2'):
  root=WORK/('priority04-canonical-'+v)
  for pat in ('public-profile-day65-159','representative-core-16*','representative-grid*-166','frozen-contact*-167'):
   for directory in root.glob(pat):
    p=directory/'build.json'
    if p.exists():files['build/'+p.relative_to(WORK).as_posix()]=p
 for name in ('src/runtime/mod_fmr_macropore_core_profile.f90','tests/macro_core/representative_core.py','tests/macro_core/priority04_core_case.f90','integration/macro-core-priority04/REPRESENTATIVE_CORE_CASES.json','integration/macro-core-priority04/WET_WALL_DARCY_CONTRACT.md'):
  files['source/'+name]=ROOT/name
 manifest=[];bodies=set()
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for label,p in sorted(files.items()):
   data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='bodies/'+digest
   if digest not in bodies:z.writestr(member,data);bodies.add(digest)
   manifest.append(dict(path=label,bytes=len(data),sha256=digest,member=member))
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2)+'\n')
 with zipfile.ZipFile(target)as z:
  for row in manifest:
   data=z.read(row['member']);assert len(data)==row['bytes']and hashlib.sha256(data).hexdigest()==row['sha256']
 primary={};cold=[]
 for v in ('O0','O2'):
  r=json.loads((RAW/f'representative-core-{v}-163/result.json').read_text())
  primary[v]={k:dict(returncode=c['returncode'],seconds=c['seconds'])for k,c in r['runs'].items()if not k.startswith('refine')}
  for name in ('rain','drainage','wetdry'):
   hot=RAW/f'representative-core-{v}-163/{name}-hot.bin';other=hot.with_name(name+'-cold.bin');assert hot.read_bytes()==other.read_bytes();cold.append(dict(variant=v,case=name,sha256=sha(hot)))
 for name in ('rain','drainage','wetdry'):
  assert (RAW/f'representative-core-O0-163/{name}-hot.bin').read_bytes()==(RAW/f'representative-core-O2-163/{name}-hot.bin').read_bytes()
 grids={}
 for v in ('O0','O2'):
  r=json.loads((RAW/f'representative-core-{v}-165/result.json').read_text());base=r['integrated_endpoint_stocks']['refine-4-2'];grid={'2':base}
  for n in (4,8):
   r=json.loads((RAW/f'representative-grid{n}-{v}-166/result.json').read_text());line=next(x for x in r['runs'][f'grid-{n}']['stdout'].splitlines()if 'PRIORITY04_REFINED_STATE' in x);vals=line.split();grid[str(n)]=[float(vals[3]),float(vals[4])]
  grids[v]=dict(stocks_cm=grid,max_stock_difference_cm=max(abs(x-y)for n,vs in grid.items()for x,y in zip(vs,base)),criterion_cm=.001,pass_=False)
 receipt=dict(scope='Public509401/v1 selector preservation and declared manufactured process/interface cases; strict sensitivity negative and declared grid failure preserved. Not a full release qualification.',archive=dict(path=target.name,bytes=target.stat().st_size,sha256=sha(target),files=len(manifest),verified_all_bodies=True),public_selector_actual_day65_own_native_exact=True,primary_process_routes=primary,cold_native_exact=cold,O0_O2_primary_native_exact=True,time_sensitivity='Fixed2cell step1/2/4 stocks differ<=3.754514823484101e-7cm under unchanged backend depth-roundoff contract. Original strict rate1e-12 failure retained as NEGATIVE, not reclassified.',grid_sensitivity=grids,frozen_contact='O0/O2 exact frozen operator: Darcy0/11.943975766069594/17.806985768027115cm/day versus independent wet-wall18.970869537932437 for2/4/8cells; original top-cell omission with unreachable wet-wall multiplier.',source_contract='integration/macro-core-priority04/WET_WALL_DARCY_CONTRACT.md',negative_roles={'160':'legacy2cm binding refuses10cm before solve','161':'same binding refusal despite prepared constitutive owner','162':'stage-enabled confirms no inner solve','163':'all primary process/cold pass; sensitivity strict rate guard fails','164':'reported1.0089706847793423e-12 within unchanged backend1.12e-12roundoff floor','166':'physical grid criterion FAILS; no readiness claim'},MACRO_CORE_READY=False,canonical_admitted=False,full_macro_goal_achieved=False,next_batch='Implement explicit optional wet-wall contact quadrature and same local tangent, then qualify same fixed cases without changing coefficients/budgets.')
 (CENTRAL/'PRIORITY04_PUBLIC_REPRESENTATIVE_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(target.name,receipt['archive'],grids)
if __name__=='__main__':main()
