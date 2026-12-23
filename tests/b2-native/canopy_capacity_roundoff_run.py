"""Authentic public scalar FPE packet; not a full native trajectory proof."""
import argparse,subprocess,json,hashlib,struct,math,decimal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ACTUAL=('U',.007143377846930746,.31511501672873204,.31511501672873204,0.,.008663987529324969)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def textrow(row):return ' '.join(str(x) for x in row)+'\n'
def decode(stdout):
 out=[]
 for line in stdout.splitlines():
  if line.startswith('RESULT '):
   v=line.split();out.append((int(v[1]),[struct.unpack('<d',int(s,16).to_bytes(8,'little'))[0] for s in v[2:]]))
 return out
def run(output,old_path,negative_only=False):
 output.mkdir(exist_ok=True,parents=True);(output/'original-module.f90').write_bytes(old_path.read_bytes())
 (output/'current-module.f90').write_bytes((ROOT/'src/process/mod_b2_canopy_interval.f90').read_bytes())
 driver=ROOT/'tests/b2-native/canopy_capacity_roundoff_driver.f90';reports={}
 ordinary=[('U',0,0,0,0,1),('U',.2,0,0,0,1),('U',.2,0,.4,0,1),('U',.2,.3,.4,0,1),('U',1,.1,.4,0,1),('U',.2,5,.3,0,1),('U',1,1,.25,0,1),('U',.1,0,1e-20,0,1),('U',.1,0,1e20,0,1),('U',.1,0,-.2,0,1),('U',.5,.4,-1,0,1),('U',math.ulp(0.),0,0,0,1),('U',-.1,0,0,0,1),('U',0,0,0,0,0),('U',0,0,0,0,-1),('U',float('nan'),0,0,0,1)]
 ordinary += [('S',.2,.1,.3,-.05,1),('S',.2,.1,-.3,-.05,1),('S',0,0,0,-.1,1),('S',.0045802163131677546,0,-1.49587564274245e-6,-1e-8,.21)]
 for opt in ['O0','O2']:
  modes={}
  for mode in ['old']+([] if negative_only else ['current']):
   folder=output/(opt+'-'+mode);folder.mkdir(exist_ok=True);exe=folder/'test.exe'
   module=output/('original-module.f90' if mode=='old' else 'current-module.f90')
   command=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-J'+str(folder),str(module),str(driver),'-o',str(exe)]
   c=subprocess.run(command,cwd=folder,capture_output=True,text=True,timeout=30);assert c.returncode==0,c.stderr
   actual=subprocess.run([str(exe)],input=textrow(ACTUAL),capture_output=True,text=True,timeout=10)
   (folder/'actual.stdout').write_text(actual.stdout);(folder/'actual.stderr').write_text(actual.stderr)
   if mode=='old':assert actual.returncode!=0 and 'SIGFPE' in actual.stderr
   else:assert actual.returncode==0 and decode(actual.stdout)[0][0]==0
   control=subprocess.run([str(exe)],input=''.join(map(textrow,ordinary)),capture_output=True,text=True,timeout=10);assert control.returncode==0,control.stderr
   assert len(decode(control.stdout))==len(ordinary)
   (folder/'ordinary.stdout').write_text(control.stdout)
   modes[mode]={'command':command,'executable_sha256':sha(exe),'module_sha256':sha(module),'actual_returncode':actual.returncode,'actual_stdout':actual.stdout,'actual_stderr':actual.stderr,'ordinary_stdout':control.stdout}
  if not negative_only:
   assert modes['old']['ordinary_stdout']==modes['current']['ordinary_stdout']
   with decimal.localcontext() as ctx:
    ctx.prec=90;D=decimal.Decimal;_,s,r,d,_,cap=ACTUAL;s,r,d,cap=map(D.from_float,[s,r,d,cap]);x=d/cap;e=(-x).exp();p=(1-e)/x;q=(1-p)/x
    oracle=[(s*p+r*q)/cap,s*e+r*p,d*(s*p+r*q)/cap,D(0),D(0)]
    vals=decode(modes['current']['actual_stdout'])[0][1]
    errors=[float(abs(D.from_float(v)-expected)) for v,expected in zip(vals,oracle)]
    assert vals[1]>0 and vals[1]<=float(cap) and vals[4]==0
    assert max(errors[:3])<8*math.ulp(float(d))
    mass=float(s)+float(r)-vals[2]-vals[1];assert abs(mass)<=8*math.ulp(float(d))
    modes['high_precision_actual']={'oracle90digit':[str(x) for x in oracle],'absolute_errors':errors,'mass_residual_mm':mass}
   signed=list(ACTUAL);signed[0]='S'
   repeat=subprocess.run([str(output/(opt+'-current')/'test.exe')],input=textrow(ACTUAL)+textrow(signed)+textrow(ACTUAL),capture_output=True,text=True,timeout=10);assert repeat.returncode==0
   vals=decode(repeat.stdout);assert vals[0]==vals[1]==vals[2]
   raw_results=[line for line in repeat.stdout.splitlines() if line.startswith('RESULT ')]
   assert raw_results[0]==raw_results[2]
   modes['unsigned_repeat_words_exact']=True
   modes['signed_amounts_equal_unsigned_signed_zero_not_relabelled']=True
   stress=[]
   for exponent in [-1020,-950,-100,-10,0,10,100,950]:
    ss,rr,dd,cc=[math.ldexp(float(v),exponent) for v in ACTUAL[1:4]+ACTUAL[5:]]
    for stock in [ss,math.nextafter(cc,0),cc]:
     for incoming in [rr,math.nextafter(rr,0)]:
      for kind in ['U','S']:stress.append((kind,stock,incoming,dd,0.,cc))
   test=subprocess.run([str(output/(opt+'-current')/'test.exe')],input=''.join(map(textrow,stress)),capture_output=True,text=True,timeout=10)
   assert test.returncode==0,test.stderr
   results=decode(test.stdout);assert len(results)==len(stress)
   errors=[]
   for row,(status,v) in zip(stress,results):
    _,ss,rr,dd,_,cc=row;assert status==0 and 0<v[1]<=cc and v[4]>=0
    error=ss+rr-v[2]+v[3]-v[4]-v[1]
    assert abs(error)<=16*math.ulp(dd)+8*math.ulp(cc)
    errors.append(abs(error)/(math.ulp(dd)+math.ulp(cc)))
   (output/(opt+'-current')/'stress.stdout').write_text(test.stdout)
   modes['bounded_scaling_near_capacity_stress']={'calls':len(stress),'power_two_exponents':[-1020,-950,-100,-10,0,10,100,950],'all_signed_unsigned_FPE_trapped_calls_succeeded':True,'all_positive_subnormal_stocks_retained':True,'maximum_mass_residual_in_demand_plus_capacity_ULP':max(errors)}
   signed_driver=ROOT/'tests/b2-native/canopy_signed_driver.f90';signed_exe=output/(opt+'-current')/'signed-contract.exe'
   compile_signed=subprocess.run(['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-J'+str(output/(opt+'-current')),str(output/'current-module.f90'),str(signed_driver),'-o',str(signed_exe)],cwd=output/(opt+'-current'),capture_output=True,text=True,timeout=30)
   assert compile_signed.returncode==0,compile_signed.stderr
   contract=subprocess.run([str(signed_exe)],capture_output=True,text=True,timeout=10);assert contract.returncode==0 and 'B2_NATIVE_SIGNED_CANOPY_ODE=PASS' in contract.stdout
   modes['existing_signed_semigroup_mass_corner_contract']=contract.stdout
  reports[opt]=modes
 if not negative_only:assert reports['O0']['current']['actual_stdout']==reports['O2']['current']['actual_stdout']
 receipt={'scope':'AUTHENTIC_SCALAR_PROCESS_ONLY_NOT_CHRONOLOGICAL_OR_POPULATION_PROOF','negative_only':negative_only,'actual_arguments':ACTUAL,'ordinary_cases':len(ordinary),'reports':reports}
 (output/('negative-receipt.json' if negative_only else 'receipt.json')).write_text(json.dumps(receipt,indent=2)+'\n');print('NATIVE_CANOPY_CAPACITY_ROUNDOFF', 'OLD_NEGATIVE_REPRODUCED' if negative_only else 'PASS','O0/O2')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('old_module',type=Path);p.add_argument('--negative-only',action='store_true');a=p.parse_args();run(a.output.resolve(),a.old_module.resolve(),a.negative_only)
