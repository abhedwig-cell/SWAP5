"""Reconcile native intervals and compare exchange conservatively on a common time axis."""
from pathlib import Path
import numpy as np
import csv, json, hashlib, argparse

def require(test,label):
    if not test:
        raise ValueError(label)

def close(x,y,eps,label):
    err=float(np.max(abs(np.asarray(x)-np.asarray(y))))
    require(err<=eps,f'{label} {err}')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def array(p,width):
    x=np.fromfile(p,'<f8').reshape(-1,width)
    require(np.isfinite(x).all() and len(x)>0,str(p))
    return x

def original(folder,n,baseline,daily,history=None):
    d=np.loadtxt(folder/'daily34.txt')
    x=array(folder/'steps36.bin',356)
    require(d.shape==(482,480) and np.isfinite(d).all(),'Incomplete 4.3.1')
    cutoff=0 if baseline else (300 if folder.parent.name=='event300' else 301)
    if history is not None:
        cutoff=history
    close(d[:cutoff or 482],daily[:cutoff or 482],0.,'prior history')
    x=x[(x[:,0]>=n-1)&(x[:,0]<n)]
    require(x[0,0]==n-1 and np.all(x[:,1]>0) and np.all(x[:,-1]==5),'clock or domain')
    close(np.diff(x[:,0]),x[:-1,1],1e-9,'step length')
    t=np.r_[0.,np.cumsum(x[:,1])]
    close(t[-1],1.,1e-9,'day')
    t[-1]=1.
    close(x[:,4],x[:,350:355].sum(axis=1),1e-10,'five domain sum')
    close(x[:,10],x[:,238:350].sum(axis=1),1e-10,'node exchange sum')
    head=np.vstack([d[n-1,32:144],x[:,14:126]])
    theta=np.vstack([d[n-1,144:256],x[:,126:238]])
    states=np.vstack([np.r_[d[n-1,2:4],sum(d[n-1,4:6]),d[n-1,6:8]],x[:,2:7]])
    close(np.r_[states[-1,:4],head[-1],theta[-1]],np.r_[d[n,2:4],sum(d[n,4:6]),d[n,6],d[n,32:256]],1e-10,'daily reference')
    amounts=x[:,1,None]*np.column_stack([x[:,10],x[:,11],x[:,12]+x[:,13],x[:,8],x[:,12],x[:,238:350]])
    delta=d[n]-d[n-1]
    ref=[sum(delta[28:32])-sum(delta[24:28]),delta[19],sum(delta[20:24]),delta[12],sum(delta[20:22])]
    close(amounts[:,:5].sum(0),ref,1e-8,'daily original rates')
    # sicact is observed before integral(3) updates canopy water. Record it separately.
    out=series(t,states,head,theta,t,amounts,d[n,256:368]*d[n,368:480])
    out['canopy_delta']=states[-1,4]-d[n,7]
    return out

def trial(folder,n,daily,ref):
    s=array(folder/'state.bin',235)
    f=array(folder/'flux.bin',135)
    a=json.loads((folder/'check.json').read_text())
    for key,name in [('state','state.bin'),('flux','flux.bin'),('stdout','stdout')]:
        require(a[key]==sha(folder/name),name)
    require(a['day']==n and a['seconds']<=20 and abs(a['residual_cm'])<=1e-9,'trial check')
    if ref:
        require(a['start']==ref['initial'] and a['final']==ref['final'],'prior SHA')
        close(f[:,2:12].sum(0),ref['components_cm'],1e-10,'daily trial components')
    close(f[1:,0],f[:-1,1],0.,'substep continuity')
    close([s[0,0],s[-1,0],f[0,0],f[-1,1]],[n-1,n,n-1,n],0.,'trial day')
    close(s[:,230:].sum(1),s[:,3],1e-10,'trial domain sum')
    t=s[:,0]-(n-1)
    tf=np.r_[0,f[:,1]-(n-1)]
    dt=np.diff(tf)
    amounts=np.column_stack([f[:,4],f[:,11],f[:,9],f[:,7],f[:,12],f[:,14:126]*dt[:,None]])
    close(f[:,10],0,1e-12,'additional macro outlet')
    close(f[:,11],f[:,13],1e-12,'rapid outlet')
    close(amounts[:,5:].sum(1),amounts[:,0],1e-12,'trial node exchange')
    return series(t,s[:,1:6],s[:,6:118],s[:,118:230],tf,amounts,daily[n,256:368]*daily[n,368:480])

def series(t,s,h,theta,tf,a,weights):
    require(np.all(np.diff(t)>0) and np.all(np.diff(tf)>0),'step order')
    close(theta@weights,s[:,1],1e-8,'matrix inventory')
    c=np.vstack([np.zeros(a.shape[1]),np.cumsum(a,0)])
    end=np.searchsorted(tf,t)
    close(tf[end],t,1e-12,'state to flux alignment')
    residual=np.diff(s[:,2])-np.diff(c[end,2]-c[end,0]-c[end,1])
    close(residual,0.,1e-8,'accepted macro stock')
    return dict(t=t,s=s,h=h,theta=theta,tf=tf,a=a,c=c,res=residual)


def interpolate(t,x,grid):
    j=np.clip(np.searchsorted(t,grid,side='right'),1,len(t)-1)
    w=(grid-t[j-1])/(t[j]-t[j-1])
    return x[j-1]+w[:,None]*(x[j]-x[j-1])

def bins(r,count=24):
    grid=np.linspace(0,1,count+1)
    x=interpolate(r['tf'],r['c'],grid)
    v=np.diff(x,axis=0)
    close(v.sum(0),r['a'].sum(0),1e-10,'volume resampling')
    # Durations are exact for the step-end quadrature on each native mesh.
    elapsed=np.diff(r['t'])
    weighted=np.cumsum(r['s'][1:,0]*elapsed)
    w=interpolate(r['t'],np.r_[0.,weighted][:,None],grid)
    return dict(v=v,mean=np.diff(w[:,0])*count,**{k:interpolate(r['t'],r[k],grid)[1:] for k in ('s','h','theta')})

def metrics(r):
    weights=np.diff(r['t'])
    x=r['s'][1:,0]
    h=r['h'][1:]
    dis=np.count_nonzero(np.diff(h<0,axis=1),axis=1)>1
    k=int(np.argmax(abs(np.diff(r['s'][:,0]))))
    v=r['a'].sum(0)
    return dict(pre_integral_canopy_minus_daily_cm=r.get('canopy_delta'),states=len(weights),flux_steps=len(r['a']),gwl_cm=x[-1],time_mean_cm=weights@x,
                largest_jump_cm=x[k]-r['s'][k,0],jump_end_hour=24*r['t'][k+1],
                multiple_crossing_hours=24*sum(weights[dis]),exchange_cm=v[0],
                rapid_cm=v[1],top_cm=v[2],bottom_cm=v[3],lateral_cm=v[4],
                max_macro_error_cm=max(abs(r['res'])),net_macro_error_cm=sum(r['res']))

def contrast(a,b):
    # b minus a. Signed change and sum of magnitudes are different quantities.
    x,y=bins(a),bins(b)
    v=y['v']-x['v']
    delta=y['h']-x['h']
    k,j=map(int,np.unravel_index(abs(delta).argmax(),delta.shape))
    cell=v[:,5:]
    i,m=map(int,np.unravel_index(abs(cell).argmax(),cell.shape))
    return dict(end_gwl_cm=(y['s']-x['s'])[-1,0],hourly_mean_gwl_mae_cm=np.mean(abs(y['mean']-x['mean'])),
                hourly_end_gwl_mae_cm=np.mean(abs(y['s'][:,0]-x['s'][:,0])),
                max_abs_head_difference_cm=abs(delta[k,j]),head_end_hour=k+1,pressure_node=j+1,
                max_abs_theta_difference=np.max(abs(y['theta']-x['theta'])),
                signed_exchange_difference_cm=v[:,0].sum(),hourly_abs_exchange_sum_cm=abs(v[:,0]).sum(),
                layer_hour_abs_exchange_sum_cm=abs(cell).sum(),max_abs_layer_hour_cm=abs(cell[i,m]),
                exchange_end_hour=i+1,exchange_node=m+1,exchange_difference_cm=cell[i,m],
                hourly_abs_rapid_sum_cm=abs(v[:,1]).sum(),hourly_abs_top_sum_cm=abs(v[:,2]).sum(),
                hourly_abs_bottom_sum_cm=abs(v[:,3]).sum())

def analyze(root,study35,output):
    output.mkdir()
    d=np.loadtxt(root/'event0/obs_water/daily34.txt')
    refs=[json.loads(line) for line in (study35/'accepted.jsonl').read_text().splitlines()]
    result={}
    hourly=[]
    proof={}
    for n in (104,299,300,301,302,410,438):
        base=root/'vO2-1'/str(n)
        runs={'original':original(root/'event0/obs_water',n,True,d),'candidate':trial(base,n,d,refs[n-1])}
        if n in (104,300,301,410,438):
            control=root/'vO0-1'/str(n)
            require(json.loads((control/'check.json').read_text())['final']==refs[n-1]['final'],'O0 endpoint')
            for f in ('state.bin','flux.bin','stdout'):
                require(sha(base/f)==sha(root/'vO0-1'/str(n)/f),f'O0 compare {n} {f}')
        if n==301:
            for tag,path in [('half','event301'),('quarter','event301quarter'),('pair','event300')]:
                runs[tag]=original(root/path/'obs_water',n,False,d)
        if n==300:
            runs['pair']=original(root/'event300/obs_water',n,False,d)
        if n in (104,301,410,438):
            for divisor in ([2,4] if n==301 else [2]):
                folder=root/f'vO2-{divisor}'/str(n)
                require(json.loads((folder/'check.json').read_text())['start']==refs[n-1]['initial'],'different window seed')
                runs['window'+str(divisor)]=trial(folder,n,d,None)
        for tag,r in runs.items():
            b=bins(r)
            for i in range(24):
                h=b['h'][i]
                idx=np.where(np.diff(h<0))[0]+1
                hourly.append(dict(day=n,run=tag,end_hour=i+1,mean_gwl=b['mean'][i],gwl=b['s'][i,0],
                                   matrix=b['s'][i,1],macropore=b['s'][i,2],
                                   exchange=b['v'][i,0],rapid=b['v'][i,1],top=b['v'][i,2],bottom=b['v'][i,3],
                                   lateral=b['v'][i,4],sign_changes_after_node=' '.join(map(str,idx)),
                                   **{f'h{j}':h[j-1] for j in (21,23,26,28,37,40,41,54,76)}))
        pairs=[('original','candidate')]+[('original',k) for k in ('half','quarter','pair') if k in runs]
        pairs+=[('candidate',k) for k in ('window2','window4') if k in runs]
        pairs+=[(k,'candidate') for k in ('half','quarter','pair') if k in runs]
        result[n]=dict(runs={k:metrics(r) for k,r in runs.items()},
                       contrasts={f'{a}_to_{b}':contrast(runs[a],runs[b]) for a,b in pairs})
    for p in sorted(root.glob('vO*/*/check.json')):
        proof[str(p.parent.relative_to(root))]=json.loads(p.read_bytes())
    for p in sorted(root.glob('event*/obs_water')):
        proof[p.parent.name]={f:sha(p/f) for f in ('daily34.txt','steps36.bin')}
    for name,obj in [('metrics',result),('audit',proof)]:
        (output/(name+'.json')).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
    with (output/'hourly.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(hourly[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(hourly)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('study35',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    analyze(args.root,args.study35,args.output)
