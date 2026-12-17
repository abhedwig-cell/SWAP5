"""Read actual joint native chain, independent weather phenology and root integrals."""
import argparse,hashlib,json,math,struct,sys,traceback
from datetime import date
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'));sys.path.insert(0,str(R/'tests/macro_table12'))
from macro_biology14 import verify_bundle,prepare
from biology_native14 import read_biology
from native_inventory import read_native
from macro_project import check_components
from oracle import packet,interpolate
H=lambda b:hashlib.sha256(b).hexdigest()

def inspect_roots(text,day,expected):
 forcing=[];cdfs={};roots=[];differences=[]
 for line in text.splitlines():
  w=line.split()
  if not w:continue
  if w[0]=='NORMALIZED13_FORCING':forcing.append(list(map(float,w[1:])))
  if w[0]=='NORMALIZED13_CDF':
   t=float(w[1]);assert t not in cdfs;cdfs[t]=list(map(float,w[2:]))
  if w[0]=='NORMALIZED13_ROOT':roots.append(list(map(float,w[1:])))
 assert forcing and roots and len(forcing)==len(cdfs)
 for f in forcing:
  assert len(f)==5 and all(math.isfinite(x)for x in f);time,n,cover,capacity,potential=f;assert day-1<=time<day and n==expected['rooted_nodes']and potential>=0
  assert abs(cover-expected['cover'])<=8*math.ulp(1)and abs(capacity-expected['capacity_cm'])<=8*math.ulp(max(1.,abs(expected['capacity_cm'])))
  actual=cdfs[time];assert len(actual)==len(expected['cdf'])
  if actual:
   assert actual[0]==0 and actual[-1]==1 and all(0<=a<=b<=1 for a,b in zip(actual,actual[1:]));difference=max(abs(a-b)for a,b in zip(actual,expected['cdf']));assert difference<=64*math.ulp(1);differences.append(difference)
 for v in roots:
  assert len(v)==6 and all(math.isfinite(x)for x in v)and day-1<=v[0]<v[1]<=day and min(v[2:])>=0 and abs(v[3]-v[2]-v[4]-v[5])<=1e-12
  if not expected['crop']:assert v[2:]==[0.]*4
 return dict(source_windows=len(forcing),accepted_root_receipts=len(roots),actual_root_cm=math.fsum(v[2]for v in roots),maximum_CDF_difference=max(differences,default=0.))

def audit(bundle,prefix,run,complete=True,original_tsum=False,coherent_equivalent=None):
 authority=None
 if coherent_equivalent:
  from coherent_actor14 import verify_equivalent
  meta,authority=verify_equivalent(bundle,coherent_equivalent);prepared=prepare(bundle/'source'/meta['manifest_name']);params=prepared['biology_parameters'];doc=prepared['document14']
 elif original_tsum:
  from prior_actor14 import verify_prior
  meta,authority=verify_prior(bundle);doc=json.loads((bundle/'source'/meta['manifest_name']).read_bytes());params=list(struct.unpack_from('<29d',(bundle/'input/native-input/biology14.bin').read_bytes(),32))
 else:meta,_=verify_bundle(bundle);prepared=prepare(bundle/'source'/meta['manifest_name']);params=prepared['biology_parameters'];doc=prepared['document14']
 mode=meta['project']['mode'];rows=[json.loads(s)for s in(run/'daily.jsonl').read_text().splitlines()];result=json.loads((run/'RESULT.json').read_bytes())
 if complete:assert result['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'and len(rows)==481
 native=bundle/'input/native-input';mat=(native/'material.bin').read_bytes();n=struct.unpack_from('<q',mat,8)[0];origin=struct.unpack_from('<d',mat,48)[0];dz=struct.unpack_from('<'+str(n)+'d',mat,48+16*8+n*8);bottom=[math.fsum(dz[:i+1])for i in range(n)]
 weather={}
 for path in (native/'sources').glob('andelst_meteo.*'):
  for line in path.read_text().splitlines():
   w=line.split()
   if w and w[0].startswith("'ANDE"):
    weather[(date(int(w[3]),int(w[2]),int(w[1]))-date(1899,12,31)).days-origin]=(float(w[5]),float(w[6]))
 croptext=(bundle/'source'/doc['biology_source']['path']).read_text(encoding='cp1252')
 from macro_v5_mapping import crop_table
 thermal=list(zip(*[iter(crop_table(croptext,'DTSMTB'))]*2))if mode==1 else None
 tables={ci:packet((native/('crop-'+str(ci)+'.bin')).read_bytes())for ci in(1,2)};max_daily=max_period=0.;ins=[];outs=[];previous_soil=previous_crop=None;initial_stock=None;events=[];daily=[];routes=[];rootknots=[]
 for day,row in enumerate(rows,1):
  from trajectory14 import folder as actual_folder
  folder=actual_folder(prefix,run,day);soil0=(folder/'native.bin-initial.bin').read_bytes();soil1=(folder/'native.bin').read_bytes();crop0=(folder/'native.bin-crop-initial.bin').read_bytes();crop1=(folder/'native.bin-crop.bin').read_bytes()
  if previous_soil is not None:assert soil0==previous_soil and crop0==previous_crop
  previous_soil=soil1;previous_crop=crop1;a=read_biology(crop0,meta,day-1);b=read_biology(crop1,meta,day,row['biology']);s0=read_native(soil0,mat);s1=read_native(soil1,mat)
  assert s0['clock']==day-1 and s1['clock']==day and H(soil1)==row['native_sha256']and H(crop0)==row['biology_initial_sha256']and H(crop1)==row['biology_sha256'];assert s0['stocks_cm']==row['stocks_start_cm']and s1['stocks_cm']==row['stocks_end_cm'];check_components(row['components_cm'],s0['stocks_cm'],s1['stocks_cm'],row['maximum_child_component_residual_cm'])
  if initial_stock is None:initial_stock=s0['stock_cm']
  ins.append(row['in_cm']);outs.append(row['out_cm']);res=math.fsum([s1['stock_cm'],-s0['stock_cm'],-ins[-1],outs[-1]]);cum=math.fsum([s1['stock_cm'],-initial_stock,-math.fsum(ins),math.fsum(outs)]);assert max(abs(res),abs(cum))<=1e-9;max_daily=max(max_daily,abs(res));max_period=max(max_period,abs(cum))
  text=(folder/'stdout').read_text();execution=json.loads((folder/'NATIVE_EXECUTION14.json').read_bytes());assert execution['returncode']==0 and not execution['censored']and execution['seconds']<=execution['limit_seconds']==20 and execution['deadline_includes_process_creation'];routes.append(execution['seconds'])
  expected=dict(crop=0,age=0,stage=0.,lai=0.,root_depth_cm=0.,rooted_nodes=0,cdf=[],cover=0.,capacity_cm=0.)
  h,v,t=tables[a['crop']]
  if a['active']:
   stage=a['dvs'];rd=min(interpolate(t[2],stage),v[0]);nodes=next(i+1 for i,d in enumerate(bottom)if rd-d<1e-8);maxnode=next(i+1 for i,d in enumerate(bottom)if d>v[0]-1e-8);coords=[0]+[min(1,d/v[0])for d in bottom[:maxnode]];density=[interpolate(t[3],x)for x in coords];weights=[(coords[i]-coords[i-1])*(density[i]+density[i-1])/2 for i in range(1,len(coords))];cumulative=[0]+[math.fsum(weights[:i])for i in range(1,len(weights)+1)];fractions=[x/cumulative[-1]for x in cumulative];cdf=[interpolate(list(zip(coords,fractions)),d/bottom[nodes-1])for d in[0]+bottom[:nodes]];cdf[-1]=1.
   lai=math.fsum(x*y for x,y in zip(a['leaf_biomass'],a['specific_leaf_area']))+params[23]*a['stem']+params[24]*a['storage']if mode==1 else interpolate(t[1],stage)
   expected.update(crop=a['crop'],stage=stage,lai=lai,root_depth_cm=rd,rooted_nodes=nodes,cdf=cdf,cover=1-math.exp(-(params[26]*params[27])*lai),capacity_cm=params[25]*lai)
  # PROJECT_SOURCE is immutable calendar metadata (IDEV1); biology views replace
  # only the explicit prepared forcing. Verify those independently below.
  root=inspect_roots(text,day,expected);daily.append(dict(day=day,active=a['active'],crop=a['crop'],dvs=a['dvs'],**root))
  if a['active']and a['crop']==b['crop']:
   tmin,tmax=weather[day-1];mean=(tmin+tmax)*.5;increment=interpolate(thermal,mean)if mode==1 else max(0.,mean-params[17]);dvs=min(2.,a['dvs']+increment/(params[3]if a['dvs']<1 else params[4]))
   if mode==1 and a['dvs']<1<=dvs:dvs=1.
   assert abs(b['dvs']-dvs)<=8*math.ulp(max(1.,dvs))and abs(b['tsum']-(a['tsum']+increment))<=8*math.ulp(max(1.,b['tsum']));assert b['events']==a['events']+1
   if mode==1:assert b['minimum_temperature_history']==[float(min(b['events'],7)),tmin,*a['minimum_temperature_history'][1:7]]
   for name,crossing in [('anthesis',1.),('maturity',2.)]:
    if a['dvs']<crossing<=b['dvs']:events.append(dict(day=day,crop=a['crop'],event=name,dvs=b['dvs']))
   for knot in sorted({x for tab in t[:3]for x,_ in tab}):
    if a['dvs']<knot<=b['dvs']:rootknots.append(dict(day=day,crop=a['crop'],source_knot=knot))
  elif a['crop']==b['crop']:
   for name in ('dvs','tsum','events'):assert a[name]==b[name]
  else:assert b['crop']==2 and day==365 and b['events']==0 and b['dvs']==b['tsum']==0
 if complete:assert any(v['crop']==1 and v['event']=='maturity'for v in events)
 return dict(status='ACTUAL_FULL_JOINT_NATIVE_WEATHER_PHENOLOGY_ROOT_MASS_AUDIT_PASS'if complete else'ACTUAL_PREFIX_READBACK_PASS',original_actor_authority=authority,days=len(rows),phenology_events=events,source_knots=rootknots,daily=daily,maximum_daily_mass_cm=max_daily,maximum_original_initial_mass_cm=max_period,maximum_native_seconds=max(routes),model_calls=0,compiler_calls=0,second_occurrence_final_state=rows[-1]['biology'],scope='Independent TSUM/DVS, root-density and full water/native continuity; unchanged classic biomass component authority remains separately required, not an independent full crop donor result.')

def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--prefix',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--prefix-only',action='store_true');p.add_argument('--original-tsum',action='store_true');p.add_argument('--coherent-equivalent',type=Path);a=p.parse_args()
 try:j=audit(a.bundle,a.prefix,a.run,not a.prefix_only,a.original_tsum,a.coherent_equivalent)
 except Exception as e:j=dict(status='ACTUAL_AUDIT_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());a.output.write_text(json.dumps(j,indent=2)+'\n');raise
 a.output.write_text(json.dumps(j,indent=2)+'\n');print(j['status'])
if __name__=='__main__':main()
