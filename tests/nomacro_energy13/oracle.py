"""100-digit SI caloric observer, independent of production implementation.

Enumerates directed edges and species transfers, and assembles each node's
physical budget as independent contributions; no production residual/matrix used.
"""
from decimal import Decimal as D, localcontext

def observe(c):
    with localcontext() as ctx:
        ctx.prec=100
        def exact(x): return D.from_float(x) if isinstance(x,float) else D(x)
        phase=c['phase'];p=len(phase);n=len(c['t0']);ref=exact(c['tref'])
        def h(i,t):return exact(c['href'][i])+exact(c['cp'][i])*(exact(t)-ref)
        stock=[[exact(c['m1'][i][j])-exact(c['m0'][i][j]) for j in range(n)] for i in range(p)]
        flow=[[D(0) for j in range(n)] for i in range(p)]
        u0=[exact(c['solid'][j])*(exact(c['t0'][j])-ref)+sum(exact(c['m0'][i][j])*h(i,c['t0'][j]) for i in range(p)) for j in range(n)]
        u1=[exact(c['solid'][j])*(exact(c['t1'][j])-ref)+sum(exact(c['m1'][i][j])*h(i,c['t1'][j]) for i in range(p)) for j in range(n)]
        contributions=[[] for j in range(n)];ef=[[D(0)]*(n+1) for i in range(p)]
        for i in range(p):
            for f,m in enumerate(c['face'][i]):
                m=exact(m)
                if not m:continue
                left=f-1;right=f;donor=left if m>0 else right
                t=c['boundary_t'][i][0 if donor<0 else 1] if donor<0 or donor==n else c['t1'][donor]
                energy=m*h(i,t);ef[i][f]=energy
                if left>=0: flow[i][left]-=m;contributions[left].append(-energy)
                if right<n: flow[i][right]+=m;contributions[right].append(energy)
            for j in range(n):
                add=exact(c['source_in'][i][j]);remove=exact(c['source_out'][i][j])
                flow[i][j]+=add-remove
                contributions[j].extend([add*h(i,c['source_t'][i][j]),-remove*h(i,c['t1'][j])])
                for k in range(p):
                    transfer=exact(c['transfer'][i][k][j])
                    flow[i][j]-=transfer;flow[k][j]+=transfer
        for f,q in enumerate(c['conduction']):
            q=exact(q)
            if f>0:contributions[f-1].append(-q)
            if f<n:contributions[f].append(q)
        net=[sum(contributions[j],exact(c['heat'][j])) for j in range(n)]
        residual=[u1[j]-u0[j]-net[j] for j in range(n)]
        dm=[[stock[i][j]-flow[i][j] for j in range(n)] for i in range(p)]
        pc=[sum(row) for row in dm]
        water=sum(pc[i] for i in range(p) if phase[i]!=4);gas=sum(pc[i] for i in range(p) if phase[i]==4)
        def flat(a):return [a[i][j] for j in range(len(a[0])) for i in range(len(a))]
        return {k:[str(x) for x in v] for k,v in dict(columns=[water,gas,sum(residual)],mass_residual=flat(dm),
          phase_column=pc,u0=u0,u1=u1,phase_energy_face=flat(ef),net_energy=net,energy_residual=residual).items()}
