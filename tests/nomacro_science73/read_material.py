"""Independent Python caloric/DeVries/unit read of actual Fortran hex outputs."""
import argparse,json,math,struct
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
ROOT=Path(__file__).resolve().parents[2]
def number(h):return struct.unpack('>d',bytes.fromhex(h))[0]
def reference(phi,tex,theta):
 sand,silt,clay,organic=tex;dummy=organic/(1-organic);g=(1-phi)/(.370+.714*dummy)
 fq=(sand+silt)*g/2.7;fc=clay*g/2.7;fo=dummy*g/1.4
 solid=fq*2.128+fc*2.385+fo*2.496;air=max(0.,phi-theta)
 # Independent evaluation of the documented source-bound DeVries mixture.
 def weight(k,medium,shape):return .66/(1+(k/medium-1)*shape)+.33/(1+(k/medium-1)*(1-2*shape))
 qd,cd,od=[weight(k,.025,s) for k,s in [(8.8,.14),(2.92,.125),(.25,.5)]]
 qw,cw,ow=[weight(k,.57,s) for k,s in [(8.8,.14),(2.92,.125),(.25,.5)]]
 wd=weight(.57,.025,.14)
 airdry=.333-air/phi*.298
 shape=airdry if theta>.02 else .013+theta/.02*(airdry-.013)
 aw=weight(.025,.57,shape)
 def dry(w):return (fq*qd*8.8+fc*cd*2.92+fo*od*.25+air*.025+w*wd*.57)/(fq*qd+fc*cd+fo*od+air+w*wd)*1.25
 def wet(w):return (fq*qw*8.8+fc*cw*2.92+fo*ow*.25+air*aw*.025+w*.57)/(fq*qw+fc*cw+fo*ow+air*aw+w)
 if theta<=.02:k=dry(theta)
 elif theta>=.05:k=wet(theta)
 else:k=dry(.02)+(theta-.02)*(wet(.05)-dry(.02))/.03
 return solid,k*864
def read(paths,output):
 inp=(ROOT/'integration/nomacro-science73/INPUTS/material-original34.bits').read_bytes()
 pin=json.loads((ROOT/'integration/nomacro-science73/INPUTS/material-original34.bits.json').read_bytes())
 assert H(inp)==pin['input_sha256'];lines=inp.decode().splitlines();dt=number(lines[0]);rows=[list(map(number,l.split())) for l in lines[1:]]
 original=json.loads(git('show','24211f13f9ef14703ede1e90945b89115b7c2742:integration/nomacro-science66/ORIGINAL_MATERIAL_OBSERVATION_V1.json'))['routes'][0]['material']
 results=[];stdout=[]
 for folder in paths:
  b=json.loads((folder/'BUILD.json').read_bytes());assert b['status']=='MATERIAL_INTERFACE_EXECUTED_INDEPENDENT_READ_PENDING'
  actual=blobs(b['actual_source'],b['model_source_sha256']);assert {p:H(v) for p,v in actual.items()}==b['model_source_sha256']
  assert b['input_sha256']==H(inp) and b['actual_compiles']==7 and b['actual_material_processes']==2
  for event in b['events']:
   for stream in ['stdout','stderr']:assert H((folder/(event['kind']+'.'+stream)).read_bytes())==event[stream+'_sha256']
   assert event['returncode']==0
  for name,sha in b['object_sha256'].items():assert H((folder/name).read_bytes())==sha
  assert H((folder/'material73.exe').read_bytes())==b['executable_sha256']
  raw=(folder/'first.stdout').read_bytes();assert raw==(folder/'fresh_reconstruction.stdout').read_bytes();stdout.append(raw)
  cells={};faces={};bottom={};max_k_ulp=0;max_capacity_error=F(0);capacity_column={}
  for line in raw.decode().splitlines():
   words=line.split()
   if words[0]=='CELL':cells[int(words[1]),int(words[2])]=list(map(number,words[3:]))
   elif words[0]=='FACE':faces[int(words[1]),int(words[2])]=list(map(number,words[3:]))
   elif words[0]=='BOTTOM':bottom[int(words[1])]=number(words[2])
  assert len(cells)==306 and len(faces)==297 and len(bottom)==9
  assert raw.decode().splitlines()[-1]=='MATERIAL73_SOURCE_EXACT_9_QUERIES_6_REFUSALS_RETRY_EXACT'
  for case in range(9):
   error=F(0)
   for i in range(1,35):
    theta,cp,k,solid,phi,dz=cells[case,i];row=rows[i-1]
    assert phi==row[2] and dz==row[0] and solid==original['solid'][i-1]
    expected_theta=.5*(row[7]+row[8]) if case==0 else (phi if case==8 else [0.,.01,.02,.020000000000000004,.035,.049999999999999996,.05][case-1])
    assert theta==expected_theta
    expected_solid,expected_k=reference(phi,row[3:7],theta)
    assert solid==expected_solid
    ulps=abs(k-expected_k)/math.ulp(k);max_k_ulp=max(max_k_ulp,ulps);assert ulps<=16,(case,i,k,expected_k,ulps)
    capacity=F(solid)+F(theta)*F(4.18)+F(max(0.,phi-theta))*F(.001212)
    caperror=abs(F(cp)-capacity);max_capacity_error=max(max_capacity_error,caperror)
    # Independent caloric accounting bound at |T|<=40 C over the whole column.
    error+=caperror*10000*F(dz)*40
    if i<34:
     face,distance=faces[case,i];assert distance==rows[i][1]
     expected=F(.5*(k+cells[case,i+1][2]))*10000/(F(distance)*86400)
     assert face==float(expected),(case,i,'face dimensional conversion')
   expected_bottom=F(cells[case,34][2])*F(dt)*10000/(F(rows[-1][0])/2)
   assert bottom[case]==float(expected_bottom)
   assert error<F(1,100000),'unchanged caloric budget'
   capacity_column[case]=float(error)
  results.append(dict(actual_source=b['actual_source'],optimization=b['optimization'],raw_stdout_sha256=H(raw),
   material_queries=18,actual_processes=2,source_law_delegation_exact=True,all_34_original_dry_solids_exact=True,
   independent_DeVries_max_ULP_difference=max_k_ulp,independent_caloric_capacity_max_error_J_cm3_K=float(max_capacity_error),
   capacity_rounding_column_energy_bounds_J_m2_at_abs_T_40C=capacity_column,
   all_interior_and_bottom_dimensional_conversions_correctly_rounded=True,
   invalid_refusals_per_process=6,query_retry_exact=True,process_reconstruction_stdout_exact=True,
   richards_calls=0,heat_solve_calls=0))
 assert stdout[0]==stdout[1]
 report=dict(status='LOCAL_O0_O2_MATERIAL_INTERFACE_INDEPENDENTLY_READ',actual_reader=git('rev-parse','HEAD').decode().strip(),
  routes=results,local_O0_O2_entire_stdout_exact=True,original_input_sha256=H(inp),
  only_material_interface_qualified_locally=True,coupled_energy_qualified=False,whole_SWAP_energy_qualified=False,
  historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--builds',nargs=2,type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();read(a.builds,a.output)
