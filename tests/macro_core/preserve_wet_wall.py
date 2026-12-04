"""Preserve wet-wall corrected process evidence and explicit negative roles."""
import hashlib,json,zipfile,subprocess
from pathlib import Path
from run import ROOT,sha
from preserve_representative import WORK,RAW,CENTRAL

def main():
 target=CENTRAL/'PRIORITY04_WET_WALL_EVIDENCE.zip';assert not target.exists()
 patterns=('wet-wall-core-*-168','wet-wall-frozen2-*-169','wet-wall-core-*-170','wet-wall-grid*-*-171','wet-wall-frozen*-*-172','wet-wall-default-build-*-173','wet-wall-default-*-174')
 files={}
 for pat in patterns:
  for directory in RAW.glob(pat):
   for p in directory.rglob('*'):
    if p.is_file():files['raw/'+p.relative_to(RAW).as_posix()]=p
 for v in ('O0','O2'):
  for pat in ('wet-wall-core-168','wet-wall-frozen2-169','wet-wall-core-170','wet-wall-grid*-171','wet-wall-frozen*-172','wet-wall-default-173'):
   for directory in (WORK/('priority04-canonical-'+v)).glob(pat):
    p=directory/'build.json'
    if p.exists():files['build/'+p.relative_to(WORK).as_posix()]=p
 for name in ('src/runtime/mod_fmr_macropore_core_profile.f90','src/process/macropore/mod_ppa_wu05a6_unsat_absorption_rate.f90','src/process/macropore/mod_ppa_wu05a15_exchange_derivative.f90','tests/macro_core/representative_core.py','integration/macro-core-priority04/WET_WALL_DARCY_CONTRACT.md'):
  files['source/'+name]=ROOT/name
 manifest=[];bodies=set()
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,p in sorted(files.items()):
   data=p.read_bytes();h=hashlib.sha256(data).hexdigest();member='bodies/'+h
   if h not in bodies:z.writestr(member,data);bodies.add(h)
   manifest.append(dict(path=name,bytes=len(data),sha256=h,member=member))
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2)+'\n')
 with zipfile.ZipFile(target)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 stats={};natives={};maximum_fd=0;maximum_frozen=0
 for v in ('O0','O2'):
  process=json.loads((RAW/f'wet-wall-core-{v}-170/result.json').read_text());assert process['complete']and process['wet_wall_darcy']
  base=process['integrated_endpoint_stocks']['refine-4-2'];grids={'2':base};fds=[]
  for n in (2,4,8):
   phase=f'wet-wall-frozen2-{v}-169'if n==2 else f'wet-wall-frozen{n}-{v}-172'
   d=json.loads((RAW/phase/'result.json').read_text());assert d['complete']
   for line in d['runs']['operator-audit']['stdout'].splitlines():
    row=line.split()
    if row and row[0]=='FROZEN_CONTACT_FD':maximum_fd=max(maximum_fd,float(row[-1]))
    if row and row[0]=='FROZEN_CONTACT_TOTAL':maximum_frozen=max(maximum_frozen,abs(float(row[2])-float(row[3])))
   if n>2:
    d=json.loads((RAW/f'wet-wall-grid{n}-{v}-171/result.json').read_text());assert d['complete']
    row=next(x for x in d['runs'][f'grid-{n}']['stdout'].splitlines()if 'PRIORITY04_REFINED_STATE' in x).split();grids[str(n)]=list(map(float,row[3:5]))
  grid_diff=max(abs(x-y)for pair in grids.values()for x,y in zip(pair,base));assert grid_diff<=.001
  stats[v]=dict(process_routes=len(process['runs']),maximum_process_native_seconds=process['maximum_route_seconds'],temporal_max_stock_difference_cm=max(process['integrated_stock_differences_cm'].values()),grid_stocks_cm=grids,grid_max_stock_difference_cm=grid_diff)
  for label in ('rain','drainage','wetdry'):
   hot=RAW/f'wet-wall-core-{v}-170/{label}-hot.bin';cold=hot.with_name(label+'-cold.bin');assert hot.read_bytes()==cold.read_bytes();natives[v+'-'+label]=sha(hot)
  old=json.loads((RAW/f'surface-default-{v}-137/result.json').read_text());new=json.loads((RAW/f'wet-wall-default-{v}-174/result.json').read_text());assert old['files']==new['files']and new['complete']
 for label in ('rain','drainage','wetdry'):assert natives['O0-'+label]==natives['O2-'+label]
 receipt=dict(scope='Explicit wet-wall-v2 manual operator; independent manufactured10cm process/interface applications through existing single production Richards kernel. No original field-equivalence or full480day claim.',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),archive=dict(path=target.name,bytes=target.stat().st_size,sha256=sha(target),files=len(manifest),verified_all_bodies=True),statistics=stats,native_own_hot_cold_and_O0_O2_exact=natives,default_preservation='O0/O2 coherent181unit rebuild and19native routes each; every old standard and macro-off native byte identical to137.',physical_contract='Exact wet-wall hydrostatic quadrature; original top-cell exclusion is identified source defect with unreachable fraction branch. Legacy default unchanged; fresh609xxxmanufactured /509501original identities.',frozen_integral_max_error_cm_day=maximum_frozen,local_head_moisture_FD_max_error=maximum_fd,rollback='Actual one-iteration nonlinear rejection, unchanged accepted matrix and complete macro authority; retained-backend smaller retry agrees with direct smaller solve. Own accepted rain/drainage/wet-dry cold endpoints exact.',negative_role_168='Strict additional fixed1e-12rate assertion fails at wet checkpoint actual1.2008172234345693e-12within unchanged native2.24e-12depth-roundoff rate. Retained NEGATIVE, not reclassified.',criterion_170='Actual full fresh residual <=unchanged native effective max(requested1e-12,2.8e-16depth/atomic duration); independent separate leaf inventories<=1e-12cm, global1e-9, transaction6.25e-11 unchanged.',grid_criterion_cm=.001,module_interface_qualified=True,MACRO_CORE_READY=False,canonical_admitted=False,full_macro_goal_achieved=False,next_batch='Fresh original-input509501Andelst prefix and original-initial cumulative inventories; own daily native controls. Preserve separate509401/v1 reference. Canonical and full480day/independent applications remain open.')
 (CENTRAL/'PRIORITY04_WET_WALL_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(receipt['archive']);print(stats);print('FD',maximum_fd,'frozen',maximum_frozen)
if __name__=='__main__':main()
