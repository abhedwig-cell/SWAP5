"""Same frozen native model/input, explicit timestep comparison; no Python solver."""
import argparse,csv,hashlib,importlib.util,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):return list(csv.DictReader(p.open()))
def final_profile(p):
 last={};clock=None
 with p.open() as f:
  for row in csv.DictReader(f):
   if row['time_seconds']!=clock:last={};clock=row['time_seconds']
   last[row['node']]=row
 return last
def run(reference,output,seconds):
 old=json.loads((reference/'NATIVE_RUN.json').read_text());argv=list(old['argv'])
 if sha(argv[0])!=old['exe_sha256'] or sha(old['source_archive'])!=old['source_archive_sha256']:raise ValueError('Frozen build changed')
 inputs={argv[i]:sha(argv[i]) for i in (1,2,8)}
 output.mkdir();argv[3]=str(output);argv[4]=str(seconds);started=time.perf_counter()
 with (output/'native_stdout.txt').open('w') as stdout,(output/'native_stderr.txt').open('w') as stderr:
  try:status=subprocess.run(argv,stdout=stdout,stderr=stderr,timeout=300).returncode
  except subprocess.TimeoutExpired:status=124
 receipt=old|dict(argv=argv,returncode=status,compile_s=0,native_s=time.perf_counter()-started,
  stdout=(output/'native_stdout.txt').read_text(),stderr=(output/'native_stderr.txt').read_text(),
  comparison_runner_sha256=sha(__file__),reference_receipt_sha256=sha(reference/'NATIVE_RUN.json'),input_sha256=inputs)
 (output/'NATIVE_RUN.json').write_text(json.dumps(receipt,indent=2))
 if status:raise RuntimeError('Native timestep control failed; raw receipt retained')
 if any(sha(p)!=digest for p,digest in inputs.items()):raise ValueError('Original inputs changed')
 spec=importlib.util.spec_from_file_location('audit',ROOT/'tests/b2-native/seasonal_audit.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
 physical=audit.audit(output,Path(argv[8]),detailed=False)
 a=rows(reference/'intervals.csv');b=rows(output/'intervals.csv');pa=final_profile(reference/'profiles.csv');pb=final_profile(output/'profiles.csv')
 if pa.keys()!=pb.keys() or a[0]['start_seconds']!=b[0]['start_seconds']:raise ValueError('Different native comparison domains')
 waterkeys=['rain_mm','snow_mm','wet_vapor_mm','soil_vapor_mm','transpiration_mm','runoff_mm']
 totals={key:dict(reference=sum(float(r[key]) for r in a),comparison=sum(float(r[key]) for r in b)) for key in waterkeys}
 for key in totals:totals[key]['difference']=totals[key]['comparison']-totals[key]['reference']
 profile={key:max(abs(float(pb[n][key])-float(pa[n][key])) for n in pa) for key in ['T_C','theta_total','theta_liquid','theta_ice','H_liquid_cm','K_J_cm_K_day']}
 stocks={key:dict(reference=float(a[-1][key]),comparison=float(b[-1][key]),difference=float(b[-1][key])-float(a[-1][key]))
  for key in ['ground_liquid_mm','ground_ice_mm','ground_T_C','canopy_liquid_mm','canopy_ice_mm','canopy_T_C','ground_SWE_mm','ground_snow_ice_mm','canopy_snow_ice_mm'] if key in a[-1]}
 flux={key:sum(float(r[key])*float(r['seconds']) for r in b)-sum(float(r[key])*float(r['seconds']) for r in a) for key in ['Rn_W_m2','H_W_m2','vapor_air_W_m2']}
 result=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',reference=str(reference),reference_maxstep_seconds=float(old['argv'][4]),comparison_maxstep_seconds=seconds,
  accepted_steps=len(b),retries=sum(int(r['retries']) for r in b),outer_iterations=sum(int(r['outer_iterations']) for r in b),native_s=receipt['native_s'],
  maximum_endpoint_profile_difference=profile,integrated_water_mm=totals,endpoint_stocks=stocks,integrated_flux_difference_J_m2=flux,independent_audit=physical)
 (output/'timestep_comparison.json').write_text(json.dumps(result,indent=2))
 print(json.dumps({k:v for k,v in result.items() if k!='independent_audit'},indent=2))
 return 0
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('reference',type=Path);p.add_argument('output',type=Path);p.add_argument('--seconds',type=float,required=True)
 a=p.parse_args();raise SystemExit(run(a.reference,a.output,a.seconds))
