"""Independent source-table/density integration for every prescribed day."""
from datetime import date
import math,struct,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/macro_table12'))
from oracle import packet,interpolate

def views(bundle,meta):
 native=Path(bundle)/'input/native-input';body=(native/'material.bin').read_bytes();n=struct.unpack_from('<q',body,8)[0];origin=struct.unpack_from('<d',body,48)[0];dz=struct.unpack_from('<'+str(n)+'d',body,48+16*8+n*8);bottom=[math.fsum(dz[:i+1])for i in range(n)];calendar=[];knots=[];epoch=date(1899,12,31)
 for ci,entry in enumerate(meta['project']['calendar'],1):
  start,stop,name,kind=entry;assert kind=='1';first=(date.fromisoformat(start)-epoch).days-origin;last=(date.fromisoformat(stop)-epoch).days-origin;h,v,t=packet((native/('crop-'+str(ci)+'.bin')).read_bytes());cycle=h[0];stages=[0.0]
  for _ in range(cycle):stages.append(min(stages[-1]+2/cycle,2.0))
  assert last-first+1==cycle
  maxnode=next(i+1 for i,d in enumerate(bottom)if d>v[0]-1e-8);coords=[0]+[min(1,d/v[0])for d in bottom[:maxnode]];density=[interpolate(t[3],x)for x in coords];weights=[(coords[i]-coords[i-1])*(density[i]+density[i-1])/2 for i in range(1,len(coords))];cumulative=[0]+[math.fsum(weights[:i])for i in range(1,len(weights)+1)];fractions=[x/cumulative[-1]for x in cumulative]
  for age in range(cycle):
   stage=stages[age];lai=interpolate(t[1],stage);rd=min(interpolate(t[2],stage),v[0]);nodes=next(i+1 for i,b in enumerate(bottom)if rd-b<1e-8);cdf=[interpolate(list(zip(coords,fractions)),b/bottom[nodes-1])for b in[0]+bottom[:nodes]];cdf[-1]=1.0
   calendar.append(dict(day0=int(first+age),crop=ci,age=age,stage=stage,lai=lai,root_depth_cm=rd,rooted_nodes=nodes,cdf=cdf,cover=1-math.exp(-(v[1]*v[2])*lai),capacity_cm=v[3]*lai))
  for knot in sorted({x for table in t[:3]for x,_ in table if 0<x<stages[-2]}):
   crossing=next(age for age in range(1,cycle)if stages[age]>=knot)
   knots.append(dict(crop=ci,source_knot=knot,before_day0=int(first+crossing-1),after_day0=int(first+crossing),cold_start=int(first+crossing-1),cold_end=min(meta['project']['complete_days'],int(first+crossing+1))))
 by_day={r['day0']:r for r in calendar}
 for day in range(meta['project']['complete_days']):
  if day not in by_day:by_day[day]=dict(day0=day,crop=0,age=0,stage=0.0,lai=0.0,root_depth_cm=0.0,rooted_nodes=0,cdf=[],cover=0.0,capacity_cm=0.0)
 return by_day,knots

def inspect_day(text,day,expected):
 forcing=[];cdfs={};roots=[];phases=[]
 for line in text.splitlines():
  words=line.split()
  if not words:continue
  if words[0]=='PROJECT_SOURCE':
   time=float(words[1]);active=words[2]=='T';ci=int(words[3]);age=int(words[4]);stage=float(words[5]);assert day-1<=time<day;assert(active,ci,age,stage)==(expected['crop']!=0,expected['crop'],expected['age'],expected['stage']);phases.append(time)
  if words[0]=='NORMALIZED13_FORCING':forcing.append(list(map(float,words[1:])))
  if words[0]=='NORMALIZED13_CDF':
   time=float(words[1]);assert time not in cdfs;cdfs[time]=list(map(float,words[2:]))
  if words[0]=='NORMALIZED13_ROOT':roots.append(list(map(float,words[1:])))
 assert forcing and roots and(day==1 or phases)
 differences=[]
 for v in forcing:
  assert len(v)==5 and all(math.isfinite(x)for x in v);time,n,cover,capacity,potential=v;assert day-1<=time<day and n==expected['rooted_nodes']and potential>=0
  assert abs(cover-expected['cover'])<=8*math.ulp(1)and abs(capacity-expected['capacity_cm'])<=8*math.ulp(max(abs(expected['capacity_cm']),1))
  actual=cdfs[time];assert len(actual)==len(expected['cdf'])and all(math.isfinite(x)for x in actual)
  if actual:
   assert actual[0]==0 and actual[-1]==1 and all(0<=a<=b<=1 for a,b in zip(actual,actual[1:]));difference=max(abs(a-b)for a,b in zip(actual,expected['cdf']));assert difference<=64*math.ulp(1);differences.append(difference)
 assert len(forcing)==len(cdfs)
 for v in roots:
  assert len(v)==6 and all(math.isfinite(x)for x in v)and day-1<=v[0]<v[1]<=day and min(v[2:])>=0
  assert abs(v[3]-v[2]-v[4]-v[5])<=1e-12
  if expected['crop']==0:assert v[2:]==[0.0]*4
 return dict(source_windows=len(forcing),accepted_root_receipts=len(roots),actual_root_cm=math.fsum(x[2]for x in roots),maximum_CDF_difference=max(differences,default=0.0),all_actual_source_views_match_independent_tables=True)
