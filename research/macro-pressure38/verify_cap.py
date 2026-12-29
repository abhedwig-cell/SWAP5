"""Independent direct quadrature and one-domain storage test."""
from pathlib import Path
import math,sys,json
def close(a,b):
    if not math.isclose(a,b,abs_tol=1e-14,rel_tol=0):raise ValueError((a,b))
results={}
for file in sys.argv[1:]:
    rows=[]
    for line in Path(file).read_text().splitlines():
        k,mode,*v=map(float,line.split())
        donor,gwl,dt,inrate,outrate,cap,accepted,end,outfrac=v
        # Independently integrate using piecewise wall intervals. Rate density
        # is affine in elevation on each interval, so midpoint exact.
        cuts=sorted(set([-10.,0.]+[h for h in (donor,-8.) if -10<h<0]))
        incoming=outgoing=0.
        for lo,hi in zip(cuts,cuts[1:]):
            z=(lo+hi)/2
            if z<-8:
                density=.05*(donor+8.)
            else:
                density=.05*max(0.,donor-z)
            value=density*(hi-lo)/10.
            incoming+=max(value,0.);outgoing-=min(value,0.)
        close(inrate,incoming);close(outrate,outgoing)
        ceiling=.05*(10 if mode==1 else min(10,max(0,(gwl if mode==2 else donor)+10)))
        close(cap,ceiling)
        i=incoming*dt;o=outgoing*dt
        want=min(i,max(0.,ceiling-.10+o));actual_out=min(o,.10+want)
        close(accepted,want);close(end,.10+want-actual_out)
        close(outfrac,actual_out/o if o>0 else 1.)
        rows.append(dict(case=int(k),mode=int(mode),donor=donor,gwl=gwl,dt=dt,inrate=inrate,outrate=outrate,cap=cap,accepted=accepted,end=end))
    assert len(rows)==15
    a={(r['case'],r['mode']):r for r in rows}
    assert a[3,3]['accepted']<a[3,1]['accepted'] and a[3,3]['accepted']==a[3,2]['accepted']
    assert a[4,2]['accepted']==0 and a[4,3]['accepted']>0
    assert a[4,1]['end']>a[4,3]['cap'] and abs(a[4,3]['end']-a[4,3]['cap'])<1e-14
    assert a[1,1]['inrate']==a[1,1]['outrate']==0
    results[Path(file).name]=rows
assert len(results)==2 and len(set(json.dumps(r,sort_keys=True) for r in results.values()))==1
Path('cap_results.json').write_text(json.dumps(results,indent=2)+'\n')
print('15 cases exact O0/O2; independent quadrature and storage oracle')
