"""Independent source-table and density-integral checks, without hydraulic calls."""
import bisect,math,struct
def packet(body):
 h=struct.unpack_from('<8q',body);v=struct.unpack_from('<16d',body,64);at=64+16*8;tables=[]
 for n in h[1:5]:
  pairs=list(zip(*[iter(struct.unpack_from('<'+str(2*n)+'d',body,at))]*2));tables.append(pairs);at+=16*n
 return h,v,tables
def interpolate(table,x):
 if x<=table[0][0]:return table[0][1]
 if x>=table[-1][0]:return table[-1][1]
 j=bisect.bisect_left([p[0]for p in table],x);a,b=table[j-1],table[j];return a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
def expected(crop,material):
 h,v,t=packet(crop);increment=2/h[0];stage=0;stages={0:0}
 for day in range(1,64):stage=min(stage+increment,2);stages[day]=stage
 knot=min(tab[1][0]for tab in t[:3]);assert knot==t[1][1][0]==t[2][1][0]and stages[62]<knot<stages[63]
 n=struct.unpack_from('<q',material,8)[0];dz=struct.unpack_from('<'+str(n)+'d',material,48+16*8+n*8);bottom=[math.fsum(dz[:i+1])for i in range(n)];maxnode=next(i+1 for i,d in enumerate(bottom)if d>v[0]-1e-8);coords=[0]+[min(1,d/v[0])for d in bottom[:maxnode]];density=[interpolate(t[3],x)for x in coords];weights=[(coords[i]-coords[i-1])*(density[i]+density[i-1])/2 for i in range(1,len(coords))];cumulative=[0]+[math.fsum(weights[:i])for i in range(1,len(weights)+1)];total=cumulative[-1];fractions=[x/total for x in cumulative]
 result={}
 for name,s in [('day62',stages[62]),('day63',stages[63]),('left',math.nextafter(knot,-math.inf)),('exact',knot),('right',math.nextafter(knot,math.inf))]:
  lai=interpolate(t[1],s);rd=min(interpolate(t[2],s),v[0]);nodes=next(i+1 for i,b in enumerate(bottom)if rd-b<1e-8);cdf=[interpolate(list(zip(coords,fractions)),b/bottom[nodes-1])for b in[0]+bottom[:nodes]];cdf[-1]=1
  result[name]=dict(stage=s,lai=lai,root_depth=rd,rooted_nodes=nodes,cdf=cdf)
 return result
def validate(stdout,crop,material):
 views={};cdfs={}
 for l in stdout.splitlines():
  p=l.split()
  if p and p[0]=='TABLE12_VIEW':views[p[1]]=list(map(float,p[2:]))
  if p and p[0]=='TABLE12_CDF':cdfs[p[1]]=list(map(float,p[2:]))
 expected_views=expected(crop,material);assert set(views)==set(cdfs)==set(expected_views)
 for name,e in expected_views.items():
  v=views[name];cdf=cdfs[name];assert len(v)==6 and all(math.isfinite(x)for x in v+cdf)
  for actual,reference in zip(v[:4],[e['stage'],e['lai'],e['root_depth'],e['rooted_nodes']]):assert abs(actual-reference)<=8*math.ulp(max(abs(reference),1)),(name,actual,reference)
  assert len(cdf)==e['rooted_nodes']+1 and cdf[0]==0 and cdf[-1]==1 and all(0<=a<=b<=1 for a,b in zip(cdf,cdf[1:]))
  assert max(abs(a-b)for a,b in zip(cdf,e['cdf']))<=64*math.ulp(1),(name,'density integral mismatch')
 assert views['day62'][3]==30 and views['day63'][3]==31 and views['day63'][1]>views['day62'][1]and views['day63'][2]>views['day62'][2]
 assert cdfs['left']==cdfs['exact']==cdfs['right']and max(abs(views['left'][i]-views['right'][i])for i in(1,2))<1e-12
 return dict(views=views,cdf=cdfs,source_knot=expected_views['exact']['stage'],daily_knot_crossing=[62,63],source_table_continuity=True,rooted_support_change=[30,31],maximum_cdf_oracle_difference=max(abs(a-b)for n,e in expected_views.items()for a,b in zip(cdfs[n],e['cdf'])))
