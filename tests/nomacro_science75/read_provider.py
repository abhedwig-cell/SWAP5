"""Independent fixed-ice offset/impedance, declared callback and inverse read."""
import argparse,json,math,struct
from decimal import Decimal,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
def values(words):return [struct.unpack('>d',bytes.fromhex(w))[0] for w in words]
def main(directory,output):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 b=json.loads((directory/'BUILD.json').read_bytes());assert b['status']=='FIXED_ICE_PROVIDER_COMPONENT_EXECUTED_INDEPENDENT_READ_PENDING'
 assert b['actual_compiles']==2 and b['actual_links']==b['actual_component_processes']==1 and b['actual_Reference_model_steps']==0
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']
 assert {p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}==b['source_sha256']
 assert H((directory/'provider75.exe').read_bytes())==b['executable_sha256']
 ar=RetainedArchive(b['retained_provider'])
 for row in b['reused_objects'].values():assert H(ar.read(row['member']))==row['sha256']
 for event in b['events']:
  assert event['returncode']==0
  for stream in ['stdout','stderr']:assert H((directory/(event['kind']+'.'+stream)).read_bytes())==event[stream+'_sha256']
 assert not (directory/'component.stderr').read_bytes()
 header={};cases={};refusals=[];counts=None;inverse_refusal=None;marker=False;current=None
 for line in (directory/'component.stdout').read_text().splitlines():
  words=line.split();assert words;key=words[0]
  if key=='CASE':current={};cases[int(words[1])]=current;continue
  if key=='BIND_REFUSAL':refusals.append(list(map(int,words[1:])));continue
  if key=='SATURATED_INVERSE_REFUSAL':inverse_refusal=int(words[1]);continue
  if key=='COUNTS':counts=list(map(int,words[1:]));continue
  if key=='FIXED_ICE_PROVIDER_SEAM_ONLY_NO_REFERENCE_OR_THERMAL_MODEL_STEPS':marker=True;continue
  if current is None:assert key not in header;header[key]=words[1:]
  elif key=='POINT':current.setdefault(key,[]).append(words[1:])
  else:assert key not in current;current[key]=words[1:]
 assert set(header)=={'ICE','BETA','MATERIAL'} and set(cases)=={1,2,3,4,5}
 assert counts==[5,75,10] and inverse_refusal==7502 and marker
 assert [i for i,s in refusals]==list(range(1,11)) and all(s in [7501,7502] for i,s in refusals)
 ice=values(header['ICE']);beta=values(header['BETA']);material=values(header['MATERIAL'])
 assert ice==[0.,.03] and material==[.05,.45,1.,.02,.5,1.5,1/3,.006,7.]
 with localcontext() as c:
  c.prec=100;expected=[Decimal(10)**(-Decimal(material[-1])*Decimal(i)/(Decimal(material[1])-Decimal(material[0]))) for i in ice]
  beta_errors=[abs(v-float(e))/math.ulp(float(e)) for v,e in zip(beta,expected)];assert max(beta_errors)<=16
 rows=[];outside=[]
 for case,r in cases.items():
  v={k:values(w) for k,w in r.items() if k!='POINT'}
  for a,z in [('LIQUID_THETA','ZERO_THETA'),('LIQUID_K','ZERO_K'),('LIQUID_CAP','ZERO_CAP'),('LIQUID_DK','ZERO_DK'),('DELTA_LIQUID','DELTA_ZERO')]:assert r[a]==r[z]
  assert r['DELTA_LIQUID']==r['DELTA_TOTAL'] and r['LIQUID_CAP']==r['FROZEN_CAP']
  for j in range(2):
   assert all(math.isfinite(v[k][j]) for k in v)
   assert v['TOTAL_THETA'][j]==float(F(v['LIQUID_THETA'][j])+F(ice[j]))
   for base,actual in [('LIQUID_K','FROZEN_K'),('LIQUID_DK','FROZEN_DK')]:assert v[actual][j]==float(F(v[base][j])*F(beta[j]))
   if ice[j]==0:
    for base,actual in [('LIQUID_THETA','TOTAL_THETA'),('LIQUID_K','FROZEN_K'),('LIQUID_DK','FROZEN_DK')]:assert r[base][j]==r[actual][j]
   assert v['FROZEN_K'][j]>=0 and (v['FROZEN_K'][j]<=v['LIQUID_K'][j])
   if v['TOTAL_THETA'][j]>material[1]:outside.append(dict(case=case,node=j+1,role='UNCOMMITTED_NUMERICAL_EXTENSION_NOT_QUALIFIED_PHYSICAL_PORE_STATE'))
  assert len(r['POINT'])==2
  for j,words in enumerate(r['POINT']):
   node,old,actual=values(words);assert node==j+1 and old==v['LIQUID_K'][j]
   wanted=float(F(old)*F(beta[j]));assert abs(actual-wanted)<=16*math.ulp(wanted)
  inverse_max=0.
  if case<=3:
   assert all(-1e8<=h<0 for h in v['INVERSE_HEAD'])
   error=[abs(F(x)-F(y)) for x,y in zip(v['INVERSE_THETA'],v['LIQUID_THETA'])];assert max(error)<=F(1,10**16);inverse_max=float(max(error))
  else:assert 'INVERSE_HEAD' not in r and 'INVERSE_THETA' not in r
  rows.append(dict(case=case,all_zero_ice_parent_words_exact=True,constant_ice_stable_increment_words_exact=True,liquid_capacity_parent_words_exact=True,point_K_uses_liquid_law=True,inverse_forward_theta_max_error=inverse_max))
 assert len(outside)==3 and {r['case'] for r in outside}=={2,4,5}
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 result=dict(status='FIXED_ICE_PROVIDER_INDEPENDENT_COMPONENT_READ_PASS',actual_reader=actor,actual_producer=b['actual_source'],optimization=b['optimization'],cases=rows,
 beta_max_error_ULP=max(beta_errors),partial_demand_masks_observed=75,unavailable_bindings_refused=10,saturated_unidentified_pressure_inverse_refused=True,
 mathematical_extension_outside_physical_pores=outside,zero_ice_and_unmodified_node_parent_words_exact=True,
 fixed_ice_provider_seam_locally_qualified=True,actual_Reference_water_coupling_qualified=False,actual_thermal_coupling_qualified=False,
 original_first_O0_O2_component_failures_stay_failures=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
 reader_compiler_executions=0,reader_model_executions=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['cases','mathematical_extension_outside_physical_pores']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory,a.output)
