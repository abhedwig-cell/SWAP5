"""Manufactured four-day phase forcing fixed before any E30 production run."""
import argparse,hashlib,json,pathlib,re,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,output):
 output.mkdir(exist_ok=False);source=previous/'case';case=output/'case';shutil.copytree(source,case)
 before={p.relative_to(source).as_posix():H(p.read_bytes()) for p in source.rglob('*') if p.is_file()}
 p=case/'swap.swp';text=p.read_text(encoding='cp1252')
 # Extend the actual interval by one day; do not assume emitted sources ignore dates.
 pattern=r'(?m)^(\s*TEND\s*=\s*)[^!\n]+'
 match=re.search(pattern,text);assert match, 'Original TEND selector required'
 old=match[0];assert old.split('=')[1].strip()=='2002-05-04'
 text=text[:match.start()]+match[1]+'2002-05-05 '+text[match.end():]
 # Preserve the absent original optional selector. Actual admitted readswap
 # initializes SWSUBLIM=0; the experimental reader does not admit an explicit
 # SWSUBLIM input spelling. No selector guard is changed for this control.
 assert not re.search(r'(?mi)^\s*SWSUBLIM\s*=',text)
 p.write_text(text,encoding='cp1252',newline='\n')
 met=case/'283.met';lines=met.read_text(encoding='cp1252').splitlines();count=0
 controls={'01':(-2.,10.,0.),'02':(2.,2.,0.),'03':(2.,0.,0.),'04':(0.,0.,1.)}
 for i,line in enumerate(lines):
  row=line.split(',')
  if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in controls:
   ta,rain,et=controls[row[1]];row[5]=row[6]=str(ta);row[9]=str(rain);row[10]=str(et);row[11]='0.0';lines[i]=','.join(row);count+=1
 assert count==4;met.write_text('\n'.join(lines)+'\n',encoding='cp1252',newline='\n')
 after={p.relative_to(case).as_posix():H(p.read_bytes()) for p in case.rglob('*') if p.is_file()}
 assert set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met'}
 forcing=output/'energy30.dat';forcing.write_text('ENERGY30_ORIGINAL_DAY_SNOW_SOIL_V1\n0\n0 15 15 15 15 15\n15 15\n0\n2100 -50 50\nEXPLICIT_CONTROL_CP_ICE_2100_NOT_HISTORICAL\n4\n1 42000 -2 0 1 1 1 0\n2 2001480 0 2 1 1 1 0\n3 2001480 0 0 1 1 1 0\n4 2834580 0 0 1 1 1 0\n',encoding='ascii',newline='\n')
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
 method=pathlib.Path(__file__).read_bytes();prior=subprocess.run(['git','cat-file','blob',head+':tests/nomacro_energy30/prepare.py'],cwd=ROOT,capture_output=True)
 committed=prior.returncode==0 and prior.stdout==method.replace(b'\r\n',b'\n')
 report=dict(status='PROSPECTIVE_PILOT_INPUT_FIXED_BEFORE_PRODUCTION',actual_checkout_head=head,actual_method_source=head if committed else None,uncommitted_prospective_method=not committed,method_sha256=H(method),original_inputs=before,controlled_inputs=after,forcing_sha256=H(forcing.read_bytes()),manufactured_not_historical_weather_or_caloric_measurements=True,four_day_prescribed_heats_J_m2=[42000,2001480,2001480,2834580],old_qualified_periods_repeated=0,compiler_executions=0,production_model_executions=0,excluded_pair_actual_selections=0)
 (output/'INPUT_ROLES.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('original_inputs','controlled_inputs')}));return case,forcing
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.previous,a.output)
