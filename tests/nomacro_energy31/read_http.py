"""Read original native bytes; no compiler or production executable invocation."""
import argparse,hashlib,io,json,math,pathlib,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from run import scenarios,oracle,SOURCES,BASE
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def read(path,sha,producer,artifact):
 body=path.read_bytes();assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 assert all(not n.startswith(('/', '\\')) and '..' not in pathlib.PurePosixPath(n).parts for n in z.namelist())
 def b(n):return z.read('energy31/'+n)
 build=json.loads(b('BUILD.json'));result=json.loads(b('RESULT.json'));source=json.loads(z.read('SOURCE.json'))
 assert build['actual_source']==result['actual_source']==source['actual_head']==producer and source['baseline']==BASE
 assert source['old_entries_preserved']==22073 and not source['old_owner_executed'] and source['excluded_pair_actual_selections']==0
 pin=build['compiler_sha256'];opt=build['optimization'];assert pin in PINS and opt in ['O0','O2']
 assert '15.2.0' in build['compiler_version']
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];assert build['flags']==flags
 assert set(build['sources'])==set(SOURCES) and len(build['invocations'])==4 and set(build['objects'])=={'0.o','1.o','2.o'}
 for name,pin0 in build['sources'].items():
  raw=git('cat-file','blob',producer+':'+name);assert H(raw)==pin0 or H(raw.replace(b'\n',b'\r\n'))==pin0
  assert raw==git('cat-file','blob','HEAD:'+name)
 assert git('cat-file','blob',BASE+':'+SOURCES[0])==git('cat-file','blob',producer+':'+SOURCES[0])
 for i,(name,record) in enumerate(zip(SOURCES,build['invocations'][:3])):
  args=record['argv'];assert record['returncode']==0 and args[1:1+len(flags)]==flags
  at=args.index('-c');assert args[at+1].replace('\\','/').endswith('/'+name) and args[-2]=='-o' and args[-1].replace('\\','/').endswith('/'+str(i)+'.o')
  assert H(b(str(i)+'.o'))==build['objects'][str(i)+'.o']
  assert b(str(i)+'.stderr')==b(str(i)+'.stdout')==b''
 link=build['invocations'][3];assert link['returncode']==0 and link['argv'][1:1+len(flags)]==flags and b('link.stderr')==b''
 assert [x.replace('\\','/').rsplit('/',1)[-1] for x in link['argv'][1+len(flags):-2]]==['0.o','1.o','2.o'] and link['argv'][-2]=='-o'
 executable='phase31.exe' if pin.startswith('8635') else 'phase31';assert H(b(executable))==build['executable_sha256']
 assert b('STDERR.txt')==b'';cases=scenarios();assert json.loads(b('SCENARIOS.json'))==cases
 order=['cp','tmin','tmax','known','owner','liquid','ice','t','q','hknown'];request=str(len(cases))+'\n'+'\n'.join(' '.join(str(v['input'][k]) for k in order) for v in cases)+'\n'
 assert b('REQUEST.txt').replace(b'\r\n',b'\n')==request.encode()
 lines=b('STDOUT.txt').decode().splitlines();assert len(lines)==len(cases)==len(result['reports'])==36
 assert result['status']=='ACTUAL_PURE_WATER_PHASE_INVERSE_FIXED_MASS_ENERGY_AND_EXACT_RETRY_LOCAL_PASS' and result['compiler_sha256']==pin and result['optimization']==opt
 maximum=D(0);positives=negatives=0
 with localcontext() as ctx:
  ctx.prec=100
  for index,(case,line,record) in enumerate(zip(cases,lines,result['reports']),1):
   v=line.split();assert v[:2]==['RESULT',str(index)];status=int(v[2]);assert status==case['expected_status']==record['status'] and record['name']==case['name']
   assert record['actual_input_preservation_and_complete_exact_retry'] and v[5:7]==['F','F'] and v[13:15]==['F','F']
   if status:
    negatives+=1;assert v[4]=='F' and not record['candidate_available'] and list(map(float,v[7:10]))==[0.,0.,0.]
    if status==3106:assert v[3]=='T' # Original actual late production caloric refusal.
   else:
    positives+=1;assert v[3:5]==['T','T'] and v[11:13]==['T','T'] and record['candidate_available']
    actual=list(map(float,v[7:10]));expected=oracle(case['input']);assert expected==record['independent'] and actual==record['actual_liquid_ice_temperature']
    for value,key in zip(actual,['liquid','ice','temperature']):
     wanted=D(expected[key]);wanted=D(0) if abs(wanted)<D('1e-85') else wanted
     assert abs(D.from_float(value)-wanted)<=D.from_float(4*math.ulp(float(wanted)))+D('1e-85')
    l,i,t=map(D.from_float,actual);c=case['input'];energy=l*D(4180)*t+i*(-D(333580)+D.from_float(float(c['cp']))*t)-D(expected['target']);mass=l+i-D(expected['mass'])
    assert (t>=0 or l==0) and (t<=0 or i==0) and abs(mass)<=D('1e-12') and abs(energy)<=D('1e-5')
    assert str(energy)==record['independent_energy_residual_J_m2'] and str(mass)==record['independent_mass_residual_kg_m2'] and abs(energy-D.from_float(float(v[17])))<D('1e-20')
    maximum=max(maximum,abs(energy))
 assert positives==negatives==18 and str(maximum)==result['maximum_independent_energy_residual_J_m2']
 for field in ['soil_freezing_curve_qualified','whole_original_snow_application_qualified','whole_SWAP_energy_qualified']:assert not result[field]
 assert result['historical_scientific_equivalence']=='NOT_QUALIFIED' and result['excluded_pair_actual_selections']==0 and result['old_model_periods_repeated']==result['original_B1_units_compiled']==0
 return dict(status='ORIGINAL_NATIVE_HTTP_PURE_WATER_PHASE_INVERSE_INDEPENDENT_BALANCES_AND_REAL_REFUSAL_RETRY_PASS',artifact_id=str(artifact),original_HTTP_bytes=len(body),original_HTTP_sha256=sha,actual_scientific_source=producer,actual_reader_source=git('rev-parse','HEAD').decode().strip(),compiler_sha256=pin,optimization=opt,actual_objects_checked=3,positive_cases=positives,negative_cases=negatives,maximum_independent_energy_residual_J_m2=str(maximum),actual_input_preservation_and_complete_exact_retry=True,actual_late_caloric_refusal=True,compiler_executions=0,production_model_executions=0,independent_bisection_evaluations=positives*384,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=pathlib.Path,required=True);p.add_argument('--sha256',required=True);p.add_argument('--producer',required=True);p.add_argument('--artifact-id',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=read(a.zip,a.sha256,a.producer,a.artifact_id);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
