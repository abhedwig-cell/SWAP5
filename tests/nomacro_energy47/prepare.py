"""Fix labelled new warm bare two-day inputs, preserving original input bytes."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy47.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(retained,output):
 scope=check();contract=json.loads((ROOT/'tests/nomacro_energy47/CONTRACT_PROSPECTIVE_V1.json').read_bytes());c=contract['prospective_control'];assert c['shortwave_J_m2_day']==18000000 and c['dates']==['2002-05-10','2002-05-12']
 output.mkdir(exist_ok=False);source=retained/'producer-case';case=output/'case';shutil.copytree(source,case);before={p.relative_to(source).as_posix():H(p.read_bytes()) for p in source.rglob('*') if p.is_file()}
 p=case/'swap.swp';s=p.read_text(encoding='cp1252');assert re.search(r'(?m)^\s*TSTART\s*=\s*2002-05-10',s) and re.search(r'(?m)^\s*TEND\s*=\s*2002-05-13',s);s=s.replace('TEND = 2002-05-13','TEND = 2002-05-12');s,n=re.subn(r'(?m)^(\s*SNOWINCO\s*=\s*)[^!\n]+',r'\g<1>0.0 ',s);assert n==1;assert re.search(r'(?m)^\s*SWTILL\s*=\s*0',s);p.write_text(s,encoding='cp1252',newline='\n')
 p=case/'283.met';lines=p.read_text(encoding='cp1252').splitlines();count=0
 for i,line in enumerate(lines):
  row=line.split(',')
  if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in ['10','11']:
   row[4]='18000.0';row[5]=row[6]='15.0';row[9]='0.0';row[10]='0.25';row[11]='0.0';lines[i]=','.join(row);count+=1
 assert count==2;p.write_text('\n'.join(lines)+'\n',encoding='cp1252',newline='\n');after={p.relative_to(case).as_posix():H(p.read_bytes()) for p in case.rglob('*') if p.is_file()};assert set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met'}
 # Explicit new warm receiver; retained phase/Snow receives no inventory or
 # temperature. These settings are controls, not recovered measurements.
 # The first four records are the existing explicit thermal adapter header,
 # boundary mode, actual carrier donors and inactive boundary reservoirs.
 # No bulk Snow/ice temperature or inventory is introduced.
 forcing=output/'energy47.dat';forcing.write_text('ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1\n0\n0 15 15 15 15 15\n15 15\n2\n18000000 25920000 0.15 0.98 5.67e-8 432000 0.01 15\nEXPLICIT_CONTROL_NOT_HISTORICAL_OR_FIELD\n',encoding='ascii',newline='\n')
 record=dict(status='PROSPECTIVE_NEW_ACTUAL_WATER_WARM_BARE_INPUTS_FIXED_BEFORE_COMPILE',actual_emission_source=scope['actual_source'],original_inputs=before,controlled_inputs=after,forcing_sha256=H(forcing.read_bytes()),manufactured_control_not_measurements=True,compiler_executions=0,model_executions=0,old_original_periods_executed=0,excluded_pair_actual_selections=0);(output/'INPUT_ROLES.json').write_text(json.dumps(record,indent=2)+'\n');return case,forcing
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--retained',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.retained,a.output)
