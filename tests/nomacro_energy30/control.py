"""Independent affine input design for the predeclared rain/contact control."""
import argparse,copy,hashlib,importlib.util,json,pathlib,re,shutil,subprocess,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
spec=importlib.util.spec_from_file_location('literal_energy08_residual_reference',ROOT/'reference/soil-energy08/oracle.py');reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(pilot,case,forcing,pilot_report,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 checked=json.loads(pilot_report.read_bytes());assert checked['status']=='INDEPENDENT_100_DIGIT_CELL_DAY_AND_NATIVE_PERIOD_BALANCES_PASS' and len(checked['days'])==4
 trace=pilot/'original/energy08-trace.txt';assert H(trace.read_bytes())==checked['soil_trace_sha256']
 records=list(frames(trace));start=records[0][0];selected=[r for r in records if r[0]<start+2]
 assert len(selected)==sum(q['thermal_steps'] for q in checked['days'][:2])
 # The target is a fixed prospective control input, not a measured model melt
 # or an energy/stock residual. Production results supply only water packets.
 target=D('200.148');k=20.
 def response(initial):
  temperature=[initial]*len(records[0][2]['dz']);contact=D(0)
  for time,dt,original,_ in selected:
   c=copy.deepcopy(original);c['temperature0']=temperature;c['contact']=[k*dt if time>=start+1 else 0.,0.];c['contact_t']=[0.,0.];c['contact_available']=[True,True]
   solved=reference.solve(c);temperature=list(map(float,solved['temperature']))
   contact+=D.from_float(c['contact'][0])*D.from_float(temperature[0])
  return contact
 with localcontext() as ctx:
  ctx.prec=100;zero=response(0.);one=response(1.);initial=float((target-zero)/(one-zero));assert 0<initial<=50
  supplied=response(initial);error=supplied-target;assert abs(error)<D('1e-10')
 output.mkdir(exist_ok=False);shutil.copytree(case,output/'case');p=output/'case/swap.swp';text=p.read_text(encoding='cp1252')
 m=re.search(r'(  TSOILTB =\n)(.*?)(\* End of table)',text,re.S);assert m
 rows=m[2].splitlines();assert len(rows)==4;replacement=''.join(row.split()[0]+' '+repr(initial)+'\n' for row in rows)
 text=text[:m.start(2)]+replacement+text[m.end(2):];p.write_text(text,encoding='cp1252',newline='\n')
 config=forcing.read_text();old='2 2001480 0 2 1 1 1 0';new='2 0 0 2 1 1 1 20';assert config.count(old)==1
 (output/'energy30.dat').write_text(config.replace(old,new),encoding='ascii',newline='\n')
 report=dict(status='INDEPENDENT_JOINT_RAIN_CONTACT_INITIAL_STATE_FIXED_BEFORE_PRODUCTION',actual_method_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),method_sha256=H(pathlib.Path(__file__).read_bytes()),pilot_soil_trace_sha256=H(trace.read_bytes()),pilot_independent_report_sha256=H(pilot_report.read_bytes()),uniform_initial_temperature_C=initial,predeclared_contact_target_J_cm2=str(target),predeclared_day2_atmospheric_heat_J_m2=0,predeclared_day2_contact_J_cm2_K_day=k,reference_contact_J_cm2=str(supplied),reference_rounding_error_J_cm2=str(error),reference_operator_solves=3*len(selected),reference_precision_digits=100,production_caloric_residuals_used_to_choose_heat=False,actual_water_event_packets_must_match=True,forcing_sha256=H((output/'energy30.dat').read_bytes()),compiler_executions=0,production_model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'CONTROL.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));return report
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pilot','case','forcing','pilot-report','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
 a=p.parse_args();prepare(a.pilot,a.case,a.forcing,a.pilot_report,a.output)
