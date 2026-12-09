"""Manufactured three-day open-phase application inputs fixed before execution."""
import argparse,hashlib,json,pathlib,re,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(retained,output):
 assert 'shortwave14000kJ/m2/day' in (ROOT/'tests/nomacro_energy43/CONTRACT_PROSPECTIVE.md').read_text()
 assert 'duration_seconds=86400d0*dt' in (ROOT/'app/soil_energy43/runtime.f90').read_text()
 output.mkdir(exist_ok=False);source=retained/'producer-case';case=output/'case';shutil.copytree(source,case)
 before={p.relative_to(source).as_posix():H(p.read_bytes()) for p in source.rglob('*') if p.is_file()}
 p=case/'swap.swp';s=p.read_text(encoding='cp1252')
 assert len(re.findall(r'(?m)^\s*SNOWINCO\s*=',s))==1
 s=re.sub(r'(?m)^(\s*SNOWINCO\s*=\s*)[^!\n]+',r'\g<1>3.0 ',s)
 assert re.search(r'(?m)^\s*TSTART\s*=\s*2002-05-10',s)
 assert re.search(r'(?m)^\s*TEND\s*=\s*2002-05-13',s)
 s=s.replace('TSTART = 2002-05-05','TSTART = 2002-05-10').replace('TEND = 2002-05-09','TEND = 2002-05-13')
 assert re.search(r'(?m)^\s*SWBOTBHEA\s*=\s*2',s)
 s,n=re.subn(r'(\s+DATET  TBOT\n).*?(\* End of table)',r'\g<1> 2002-05-10 5.0\n 2002-05-11 10.0\n 2002-05-12 5.0\n 2002-05-13 10.0\n\2',s,flags=re.S);assert n==1
 assert not re.search(r'(?mi)^\s*SWSUBLIM\s*=',s)
 p.write_text(s,encoding='cp1252',newline='\n')
 p=case/'283.met';lines=p.read_text(encoding='cp1252').splitlines();count=0
 controls={'10':(0.,0.,.25),'11':(0.,0.,.25),'12':(0.,0.,.25)}
 for i,line in enumerate(lines):
  row=line.split(',')
  if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in controls:
   ta,rain,et=controls[row[1]];row[4]='14000.0';row[5]=row[6]=str(ta);row[9]=str(rain);row[10]=str(et);row[11]='0.0';lines[i]=','.join(row);count+=1
 assert count==3;p.write_text('\n'.join(lines)+'\n',encoding='cp1252',newline='\n')
 after={p.relative_to(case).as_posix():H(p.read_bytes()) for p in case.rglob('*') if p.is_file()}
 assert set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met'}
 forcing=output/'energy43.dat';forcing.write_text('ENERGY43_RADIATIVE_OPEN_PHASE_SOIL_V1\n0\n0 15 15 15 15 15\n15 15\n0.01\n2100 -50 50\nEXPLICIT_CONTROL_CP_ICE_2100_NOT_HISTORICAL\n-5 0.1\n3\n1 0 0 0 1 1 1 0\n2 0 0 0 1 1 1 0\n3 0 0 0 1 1 1 0\n14000000 25920000 0.8 0.98 5.67e-8 432000\nEXPLICIT_RAW_WEATHER_CALENDAR_AND_MANUFACTURED_OPTICS_NOT_HISTORICAL\n',encoding='ascii',newline='\n')
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();method=pathlib.Path(__file__).read_bytes()
 original=subprocess.run(['git','cat-file','blob',head+':tests/nomacro_energy43/prepare.py'],cwd=ROOT,capture_output=True)
 committed=original.returncode==0 and original.stdout==method.replace(b'\r\n',b'\n')
 r=dict(status='OPEN_PHASE_PROSPECTIVE_INPUT_FIXED_BEFORE_PRODUCTION',actual_checkout_head=head,actual_method_source=head if committed else None,method_sha256=H(method),original_inputs=before,controlled_inputs=after,forcing_sha256=H(forcing.read_bytes()),manufactured_not_historical_weather_or_caloric_measurements=True,three_day_independent_stage_heat_J_m2=[0,0,0],daily_raw_shortwave_kJ_m2=14000,raw_weather_explicitly_bound_not_internal_Rad=True,old_qualified_periods_repeated=0,compiler_executions=0,production_model_executions=0,excluded_pair_actual_selections=0)
 (output/'INPUT_ROLES.json').write_text(json.dumps(r,indent=2)+'\n');return case,forcing
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--retained',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.retained,a.output)
