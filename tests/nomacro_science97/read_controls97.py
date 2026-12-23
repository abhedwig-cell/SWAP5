"""Fresh independent strict-water prefix read and physical corruption controls."""
import argparse,json,struct,sys
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science97.prefix97 import audit,decode,strict_source,observer_source
from tests.nomacro_science95.read_actual95 import NAMES,capacities
def controls(raw):
 rows=decode(raw);v=rows[0][1];n=34;loc={};offset=128
 for k in NAMES:loc[k]=offset;offset+=8*(n+int(k in ['distance','q']))
 def altered(k,i,value):
  b=bytearray(raw);struct.pack_into('<d',b,loc[k]+8*i,float(value));return b
 cases=[('truncated_prefix',raw[:-1]),('opposite_cell_mass_errors_column_still_cancels',altered('q',n//2,v['q'][n//2]+F(1,10000))),('foreign_midpoint_capacity',altered('capacity',0,v['capacity'][0]+F(1,100))),('foreign_material',altered('quartz',0,v['quartz'][0]+F(1,100))),('foreign_initial_temperature',altered('T0',0,v['T0'][0]+1))]
 b=bytearray(raw);struct.pack_into('<d',b,72+3*8,.001);cases.append(('fictitious_exterior_water',b))
 b=altered('water1',n//2,v['water1'][n//2]+F(1,10000));j=n//2+1;struct.pack_into('<d',b,loc['water1']+8*j,float(v['water1'][j]-F(1,10000)*v['dz'][n//2]/v['dz'][j]));cases.append(('opposite_water_stock_errors_column_mass_preserved',b))
 b=altered('T1',n//2,v['T1'][n//2]+F(1,100));cp=capacities(v,'water1');delta=F(1,100)*v['dz'][n//2]*cp[n//2]/(v['dz'][j]*cp[j]);struct.pack_into('<d',b,loc['T1']+8*j,float(v['T1'][j]-delta));new=decode(b)[0][1];assert abs(sum(dz*c*(a-o) for dz,c,a,o in zip(v['dz'],cp,new['T1'],v['T1'])))<=F(1,10**9);cases.append(('opposite_temperature_errors_column_energy_preserved',b))
 refused=[]
 for name,b in cases:
  try:audit(bytes(b))
  except (AssertionError,struct.error) as e:refused.append(dict(name=name,reason=str(e),refused=True))
  else:raise AssertionError(('Accepted invalid97 physical control',name))
 assert len(refused)==8;return refused
def read(bundle,output):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');b=json.loads((bundle/'BUILD_EXECUTION97.json').read_bytes());source=b['actual_source'];assert source=='658499a377f3026ec484f5b26c3540e67084c931' and b['status']=='BOUNDED97_STRICT_WATER_PREFIX_PASS_ORIGINAL_HEAT_NEGATIVES_PRESERVED_FULL_CLI_CENSORED'
 assert b['actual_compiles']==2 and b['actual_links']==b['actual_model_processes']==1 and b['original_full_CLI_period_censored'] and b['new_calendar_days_completed']==0 and b['original_heat_inventory_negatives_preserved']==10
 assert len(b['events'])==4 and [e['returncode'] for e in b['events']]==[0,0,0,97]
 assert H((bundle/'original97-prefix.exe').read_bytes())==b['executable_sha256'] and H((bundle/'headcalc97.f90').read_bytes())==b['generated_headcalc_sha256'] and H((bundle/'observer97.f90').read_bytes())==b['generated_observer_sha256']
 opt=b['optimization'];c=json.loads((R/'tests/nomacro_science97/PROSPECTIVE_STRICT_WATER_PREFIX97_V1.json').read_bytes());a=RetainedArchive(c['original95_custody'])
 assert strict_source(a.read('builds/local-'+opt+'/build/swap-selected/headcalc.f90'))==(bundle/'headcalc97.f90').read_bytes();assert observer_source(git('show',source+':tests/nomacro_science95/original_heat_observer95.f90'))==(bundle/'observer97.f90').read_bytes()
 for name,sha in b['input_inventory'].items():assert H((bundle/'results'/name).read_bytes())==sha and (bundle/'results'/name).read_bytes()==a.read('prepared/cases-v5/case1/'+name)
 raw=(bundle/'results/accepted-water-heat97.bin').read_bytes();fresh=audit(raw);original=json.loads((bundle/'INDEPENDENT_BALANCE_READ97_V1.json').read_bytes());assert fresh==original,'Fresh strict97 arithmetic differs from original report'
 ctrl=controls(raw);r=dict(status='FRESH97_ORIGINAL_STRICT_WATER_PREFIX_AND_RETAINED_HEAT_NEGATIVES_WITH_EIGHT_PHYSICAL_CONTROLS_PASS',actual_independent_reader_source=actor,actual_model_producer=source,optimization=opt,raw_sha256=H(raw),original_producer_report_all_fields_exact=True,all_original_report_and_raw_bytes_preserved=True,model=fresh,controls=ctrl,count=len(ctrl),compiler_executions=0,model_executions=0,original_periods_reexecuted=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['status','optimization','count','actual_independent_reader_source']}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.bundle,a.output)
