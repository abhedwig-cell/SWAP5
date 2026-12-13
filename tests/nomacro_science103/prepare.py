"""Exact retained soil/grass inputs with explicit manufactured active-root selectors."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from app.soil_energy08 import original_project as public
from app.soil_energy08 import water_acceptance as water

def prepare(out):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert out.is_dir() and not any(out.iterdir())
 prospect=json.loads((R/'tests/nomacro_science103/PROSPECTIVE_ROOT103_V1.json').read_bytes());a=RetainedArchive(prospect['local102']);prefix='input-cache-qualified/heat-reversal/';case=out/'active-root';case.mkdir();rows={};edits=[]
 for name in sorted(a.manifest['files']):
  if not name.startswith(prefix):continue
  relative=name[len(prefix):];assert '/' not in relative;body=a.read(name);(case/relative).write_bytes(body);rows[relative]=dict(pin=prospect['local102'],logical_member=name,bytes=len(body),sha256=H(body))
 assert len(rows)==10
 forcing=a.read('input-cache-qualified/forcing.dat');(out/'forcing.dat').write_bytes(forcing)
 def selector(name,key,wanted):
  p=case/name;raw=p.read_bytes();s=raw.decode('cp1252');pattern=r'(?m)^(\s*'+re.escape(key)+r'\s*=\s*)[+-]?\d+'
  s,n=re.subn(pattern,lambda m:m.group(1)+str(wanted),s);assert n==1,(name,key,n);body=s.encode('cp1252');p.write_bytes(body);edits.append(dict(file=name,selector=key,selected=wanted,before_sha256=H(raw),after_sha256=H(body)))
 selector('swap.swp','SWCROP',1)
 p=case/'swap.swp';raw=p.read_bytes();s=raw.decode('cp1252');start=s.index('  CROPSTART    CROPEND  CROPFIL CROPTYPE');end=s.index('* End of table',start);before=s[start:end];newline='\r\n' if '\r\n' in s else '\n';crop_start=public.inputs.one(s,'TSTART',r'\d{4}-\d{2}-\d{2}');assert crop_start=='2002-05-10';replacement='  CROPSTART    CROPEND  CROPFIL CROPTYPE'+newline+crop_start+" 2002-10-15 'grass' 2"+newline;s=s[:start]+replacement+s[end:];p.write_bytes(s.encode('cp1252'));edits.append(dict(file=p.name,edit='Explicit manufactured one dynamic-grass schedule starts exactly at simulation origin',original_table=before,before_sha256=H(raw),after_sha256=H(p.read_bytes())))
 for key,value in prospect['manufactured_selection']['grass_switch_edits'].items():selector('grass.crp',key,value)
 p=case/'283.met';raw=p.read_bytes();s=raw.decode('cp1252');lines=s.splitlines(keepends=True);changed=[]
 for i,line in enumerate(lines):
  fields=line.strip().split(',')
  if len(fields)!=12:continue
  if fields[1] not in ['09','10','11'] or fields[2:4]!=['05','2002']:continue
  if fields[1] in ['10','11']:assert float(fields[9])==0 and float(fields[10])==0
  before=fields[10];fields[10]='1.0';ending='\r\n' if line.endswith('\r\n') else '\n';lines[i]=','.join(fields)+ending;changed.append(dict(day=fields[1],before_ETref_mm_day=before,after_ETref_mm_day=fields[10]))
 assert len(changed)==3;p.write_bytes(''.join(lines).encode('cp1252'));edits.append(dict(file=p.name,edit='Explicit manufactured reference demand, preserve all other fields',days=changed,before_sha256=H(raw),after_sha256=H(p.read_bytes())))
 selected=public.preflight(case,out/'forcing.dat');water.require(case,water.STRICT);assert selected['SWCROP']==1 and selected['SWMACRO']==selected['SWTILL']==selected['SWDRA']==0 and selected['SWBOTB']==6
 project=public.inputs.load(case,original_output=True)
 report=dict(status='ROOT103_RETAINED_INPUTS_AND_EXPLICIT_MANUFACTURED_PREFLIGHT_PASS_NO_MODELS',actual_source=actor,retained_inputs=rows,explicit_manufactured_edits=edits,final_input_sha256={p.name:H(p.read_bytes()) for p in case.iterdir()},forcing=dict(pin=prospect['local102'],logical_member='input-cache-qualified/forcing.dat',sha256=H(forcing)),selectors=selected,model=project.model,case=project.case,actual_active_crop_or_uptake_not_yet_proven=True,compiler_executions=0,model_executions=0,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (out/'PREPARED103.json').write_text(json.dumps(report,indent=2)+'\n');assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');print(report['status']);return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);prepare(p.parse_args().output.resolve())
