"""Manufactured two-day open-phase application inputs fixed before execution."""
import argparse,hashlib,json,pathlib,re,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(retained,output):
 output.mkdir(exist_ok=False);source=retained/'producer-case';case=output/'case';shutil.copytree(source,case)
 before={p.relative_to(source).as_posix():H(p.read_bytes()) for p in source.rglob('*') if p.is_file()}
 p=case/'swap.swp';s=p.read_text(encoding='cp1252')
 assert len(re.findall(r'(?m)^\s*SNOWINCO\s*=',s))==1
 s=re.sub(r'(?m)^(\s*SNOWINCO\s*=\s*)[^!\n]+',r'\g<1>0.5 ',s)
 assert re.search(r'(?m)^\s*TSTART\s*=\s*2002-05-03',s)
 assert re.search(r'(?m)^\s*TEND\s*=\s*2002-05-05',s)
 s=s.replace('TSTART = 2002-05-03','TSTART = 2002-05-05').replace('TEND = 2002-05-05','TEND = 2002-05-09')
 assert re.search(r'(?m)^\s*SWBOTBHEA\s*=\s*2',s)
 s,n=re.subn(r'(\s+DATET  TBOT\n).*?(\* End of table)',r'\g<1> 2002-05-05 5.0\n 2002-05-06 10.0\n 2002-05-07 5.0\n 2002-05-08 10.0\n 2002-05-09 5.0\n\2',s,flags=re.S);assert n==1
 assert not re.search(r'(?mi)^\s*SWSUBLIM\s*=',s)
 p.write_text(s,encoding='cp1252',newline='\n')
 p=case/'283.met';lines=p.read_text(encoding='cp1252').splitlines();count=0
 controls={'05':(0.,0.,0.),'06':(0.,0.,0.),'07':(0.,0.,0.),'08':(-10.,1.,0.)}
 for i,line in enumerate(lines):
  row=line.split(',')
  if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in controls:
   ta,rain,et=controls[row[1]];row[5]=row[6]=str(ta);row[9]=str(rain);row[10]=str(et);row[11]='0.0';lines[i]=','.join(row);count+=1
 assert count==4;p.write_text('\n'.join(lines)+'\n',encoding='cp1252',newline='\n')
 after={p.relative_to(case).as_posix():H(p.read_bytes()) for p in case.rglob('*') if p.is_file()}
 assert set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met'}
 forcing=output/'energy37.dat';forcing.write_text('ENERGY37_OPEN_PHASE_WARM_SOIL_V1\n0\n0 15 15 15 15 15\n15 15\n0.01\n2100 -50 50\nEXPLICIT_CONTROL_CP_ICE_2100_NOT_HISTORICAL\n-5 0.1\n4\n1 1600000 0 0 1 1 1 0\n2 150000 0 0 1 1 1 0\n3 0 0 0 1 1 1 0\n4 0 -10 0 1 1 1 0\n',encoding='ascii',newline='\n')
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();method=pathlib.Path(__file__).read_bytes()
 original=subprocess.run(['git','cat-file','blob',head+':tests/nomacro_energy37/prepare.py'],cwd=ROOT,capture_output=True)
 committed=original.returncode==0 and original.stdout==method.replace(b'\r\n',b'\n')
 r=dict(status='OPEN_PHASE_PROSPECTIVE_INPUT_FIXED_BEFORE_PRODUCTION',actual_checkout_head=head,actual_method_source=head if committed else None,method_sha256=H(method),original_inputs=before,controlled_inputs=after,forcing_sha256=H(forcing.read_bytes()),manufactured_not_historical_weather_or_caloric_measurements=True,four_day_prescribed_heats_J_m2=[1600000,150000,0,0],old_qualified_periods_repeated=0,compiler_executions=0,production_model_executions=0,excluded_pair_actual_selections=0)
 (output/'INPUT_ROLES.json').write_text(json.dumps(r,indent=2)+'\n');return case,forcing
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--retained',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.retained,a.output)
