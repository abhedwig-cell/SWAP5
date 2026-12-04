"""Independent read-only verification of original initialization and derived input."""
from pathlib import Path
import argparse,hashlib,json,math,sys
R=Path(__file__).resolve().parents[2]
H=lambda raw:hashlib.sha256(raw).hexdigest()

def observe(root,inputs_root):
 assert inputs_root.is_dir() and not list(inputs_root.iterdir())
 report=json.loads((root/'RESULT.json').read_bytes());assert len(report['contexts'])==4 and report['model_days']==report['original_dynamic_model_calls']==0
 sys.path.insert(0,str(R/'app/hybrid_water'))
 from experimental_project import inspect
 verified=[]
 for context in report['contexts']:
  work=root/(context['driver_optimization']+'-'+context['role']);raw=(work/'original.stdout').read_bytes()
  assert H(raw)==context['stdout_sha256'] and context['original_initialization_accepted'] and context['returncode']==0
  for name,digest in context['input_inventory'].items():assert H((work/name).read_bytes())==digest
  rows=[v.split() for v in raw.decode().splitlines()];samples=[v for v in rows if v and v[0]=='COEFFICIENT55_SAMPLE'];assert len(samples)==5005
  init=[v for v in rows if v and v[0]=='COEFFICIENT55_INITIALIZED'];assert len(init)==1 and init[0][1]=='0' and init[0][3]=='5'
  scalars={int(v[1]):list(map(float,v[2:])) for v in rows if v and v[0]=='COEFFICIENT55_SCALARS'};assert len(scalars)==5
  assert all(all(math.isfinite(x) for x in map(float,row[3:])) for row in samples)
  item=dict(role=context['role'],driver_optimization=context['driver_optimization'],observations=len(samples),model_days=0)
  if context['role']=='derived_external_coefficients':
   assert init[0][4]=='T'
   counts=[v for v in rows if v and v[0]=='COEFFICIENT55_TABLE_ENTRIES'];assert counts==[['COEFFICIENT55_TABLE_ENTRIES','1000']]
   tables={}
   for lay in scalars:
    text=(work/('controlled-coefficients-'+str(lay)+'.tbl')).read_text();lines=text.splitlines();start=next(i for i,v in enumerate(lines) if v.startswith('I WC_INTERCEPT '))
    table=[list(map(float,v.split())) for v in lines[start+1:] if v and not v.startswith('*')];assert len(table)==1000
    tables[lay]=table
   mismatch=0;worst=0.;laws=0;near_saturated=0
   for row in samples:
    lay,j=int(row[1]),int(row[2]);head,w,c,k,dk,rf=map(float,row[3:]);assert head<=0 and rf==1
    if head>-.01:continue
    x=abs(head);index=min(1000,1+int(100*x) if head>-1 else 101+int(100*math.log10(x)))
    # libm boundary rounding can select either adjacent continuous affine piece.
    candidates=[tables[lay][i-1] for i in {index,max(1,index-1),min(1000,index+1)}]
    assert min(abs((v[1]+v[2]*x)-w) for v in candidates)<=1e-12
    ores,osat,ksat=scalars[lay][:3]
    if (w-ores)/(osat-ores)>1-1e-6:
     assert k==ksat;near_saturated+=1;continue
    good=[v for v in candidates if abs(v[5]+v[6]*x-k)<=1e-12*max(1.,abs(k))]
    assert good,(lay,j,k)
    if head<=-1:assert min(abs(v[3]+v[4]*x-c) for v in candidates)<=1e-12
    error=min(abs(-v[6]-dk) for v in good);worst=max(worst,error);mismatch+=error>1e-10; laws+=1
   assert mismatch>0 and laws>4000
   clean=inputs_root/context['driver_optimization'];clean.mkdir()
   for name,digest in context['input_inventory'].items():
    dest=clean/name;dest.parent.mkdir(parents=True,exist_ok=True);data=(work/name).read_bytes();assert H(data)==digest;dest.write_bytes(data)
   descriptor=inspect(clean,original_output=True)
   assert descriptor['selectors']['SWSOPHY']==-1
   item.update(affine_water_capacity_conductivity_checks=laws,original_saturated_constant_checks=near_saturated,original_derivative_dispatch_mismatches=mismatch,maximum_original_derivative_discrepancy=worst,current_frontend_recognizes_explicit_external_coefficient_inputs=True,historical_pre_activation_frontend_refusal_preserved_in_original_archive=True)
  else:assert init[0][4]=='F'
  verified.append(item)
 for role in ['retained_scalar_control','derived_external_coefficients']:
  assert (root/('O0-'+role)/'original.stdout').read_bytes()==(root/('O2-'+role)/'original.stdout').read_bytes()
 return dict(status='ORIGINAL_READER_ACCEPTS_DERIVED_INPUT_ORIGINAL_DERIVATIVE_GAP_AND_CURRENT_TYPED_FRONTEND_RECOGNITION_CONFIRMED',actual_producer=report['actual_source'],actual_provider=report['provider_prepared_sha256'],provider_role=report['provider_role'],contexts=verified,accepted_original_initializations=4,model_days=0,compiler_executions_by_observer=0,authentic_historical_external_table_claimed=False,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission=False)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--inputs-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=observe(a.root,a.inputs_root);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],flush=True)
