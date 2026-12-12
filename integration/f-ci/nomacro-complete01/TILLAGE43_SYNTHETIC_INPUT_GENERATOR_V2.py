"""Explicit synthetic management fixture; never authentic historical field input.

Draft for the next work unit. It changes no production code and runs no model.
Only the event table/density/reconsolidation coefficients are invented. Geometry,
weather, crop, hydraulic coefficients and other original inputs stay literal.
"""
from pathlib import Path
import hashlib,json,re,subprocess
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
BASE='be576dd85e48e7d61366231c1bc5743c7238d0d7'
PREFIX='reference/swap-4.3.1/projects/2.grassgrowth/'
SHA=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
def create(destination):
 destination=Path(destination);assert destination.is_dir() and not list(destination.iterdir())
 paths=git('ls-tree','-r','--name-only',BASE,'--',PREFIX).decode().splitlines()
 originals={p.removeprefix(PREFIX):git('show',BASE+':'+p) for p in paths}
 assert originals and 'swap.swp' in originals
 rows=[]
 for name,density,intensity,rate,second in [
  ('mild-single',1250.0,0.5,0.01,False),
  ('loosen-single',1000.0,1.0,0.1,False),
  ('loosen-repeat',1000.0,1.0,0.1,True)]:
  root=destination/name;root.mkdir()
  for relative,raw in originals.items():
   target=root/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
  raw=originals['swap.swp'];text=raw.decode('cp1252')
  text,n=re.subn(r'(?m)^(\s*TEND\s*=\s*)1984-12-31',r'\g<1>1980-05-28',text);assert n==1
  text,n=re.subn(r'(?m)^(\s*TSTART\s*=\s*)1980-01-01',r'\g<1>1980-04-24',text);assert n==1
  assert not re.search(r'(?mi)^\s*SWTILL\s*=',text)
  events=[('1980-04-24',15.0,intensity,1)]
  if second:events.append(('1980-05-08',15.0,intensity,1))
  table=['','* SYNTHETIC SOFTWARE TEST INPUT; NOT HISTORICAL FIELD DATA',
   ' SWTILL = 1',' i_n_model = 1',' iRedist = 2',
   ' Date_tillage Z_tillage I_tillage Type_tillage']
  table += [f' {d} {z:.1f} {i:.3f} {t}' for d,z,i,t in events]
  table += ['* End of table',' iType_Tillage Rho_cons Rho_tillage k_R',
   f' 1 1300.0 {density:.1f} {rate:.4f}','* End of table','']
  text=text.rstrip('\r\n')+'\r\n'+'\r\n'.join(table)
  (root/'swap.swp').write_bytes(text.encode('cp1252'))
  assert 100<=density<=3000 and 0<=intensity<=1 and 1e-4<=rate<=10
  rows.append(dict(case=name,synthetic_events=events,synthetic_coefficients=dict(Rho_cons=1300.0,Rho_tillage=density,k_R=rate),
   inventory={p.relative_to(root).as_posix():SHA(p.read_bytes()) for p in root.rglob('*') if p.is_file()}))
 manifest=dict(status='SYNTHETIC_FIXTURES_NOT_READER_OR_MODEL_QUALIFIED',source=BASE,original_project=PREFIX,
  authorization='User explicitly authorized invented test parameters: verzin zelf maar wat',
  provenance='Synthetic management and reconsolidation test parameters; no authentic-input or scientific-equivalence claim',
  original_inputs={p:SHA(b) for p,b in originals.items()},declared_changes=['TSTART1980-04-24 and TEND1980-05-28 select35days covered by original boundary table','SWTILL enabled','explicit synthetic dated events and density/reconsolidation table'],
  soil_horizon_depth_cm=15.0,initial_and_consolidated_density=1300.0,first_event_at_initial_day=True,
  contexts=rows,model_executions=0,compiler_executions=0)
 (destination/'SYNTHETIC_SOURCE.json').write_text(json.dumps(manifest,indent=2)+'\n')
 return manifest
