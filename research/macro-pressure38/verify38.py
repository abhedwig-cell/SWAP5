"""Independent native and admitted public receipt verification."""
import sys,json,hashlib,struct,math,re
from pathlib import Path
root=Path(sys.argv[1]).resolve();d=Path(sys.argv[2]).resolve()
sys.path.insert(0,str(root/'app/hybrid_water'))
from macro_inventory_general07 import material_from_source_packet,read_inventory
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def eq(a,b):assert H(a)==H(b),(a,b);return H(a)
def payload(p,n):
    b=p.read_bytes()
    v=struct.unpack('<'+'d'*((len(b)-4)//8),b[:-4])
    return list(v[26:26+n])
def close(x,y,tol=1e-12):assert abs(x-y)<=tol,(x,y)
def inventory(p,mat):return read_inventory(p.read_bytes(),mat)
report={'canonical':'cd00a529353ceeb01e0e265d79c9fd1a33f41920','archive':{},'cases':{},'refinement':{},'solver':{},'control':{}}
archive=root/'reference/swap-4.3.1/projects'
members=load(archive/'MANIFEST.json')['members']
for name,meta in members.items():
    if not name.endswith('/swap.swp'):continue
    body=(archive/name).read_bytes()
    assert len(body)==meta['bytes'] and H(archive/name)==meta['sha256']
    switch,=re.findall(r'(?mi)^\s*SWMACRO\s*=\s*(\d+)',body.decode('cp1252'))
    report['archive'][name]={'swmacro':int(switch),'sha256':meta['sha256']}
assert sum(x['swmacro']==1 for x in report['archive'].values())==1
for name,n,accepted,last,k in [('grid5',5,5,5,1),('grid10',10,4,5,1),('grid10r2',10,10,10,2),('grid10r4',10,20,20,4)]:
    result={}
    for opt in ('O0','O2'):
        b=d/(name+opt);hot=d/(name+opt+'hot');cold=d/(name+opt+'cold');cons=d/('cons'+name+opt)
        mat=material_from_source_packet((b/'material.bin').read_bytes())
        public=load(hot/'RESULT.json');rec=load(hot/'accepted-history.json');cr=load(cold/'RESULT.json')
        assert public['accepted_interval']==accepted and public['requested_interval']==last and cr['accepted_interval']==accepted
        success=accepted==last
        expected='REQUESTED_INTERVALS_COMPLETED' if success else 'NATIVE_REFUSED_OR_CENSORED'
        assert public['status']==cr['status']==expected
        eq(hot/'accepted-history.json',cold/'accepted-history.json')
        eq(hot/'intervals.csv',cold/'intervals.csv')
        cut=2 if n==5 else 4*k
        ids=[];maxbal=0.;maxchild=0.;qin=qout=0.
        assert len(rec['rows'])==accepted
        for i,row in enumerate(rec['rows'],1):
            assert row['interval']==i
            p=hot/f'interval-{i:04d}';c=cons/str(i)
            a=inventory(p/'native-initial.bin',mat);z=inventory(p/'native-final.bin',mat)
            assert a['clock']==row['t0_day'] and z['clock']==row['t1_day'] and row['native_sha256']==z['sha256']
            if i>1:eq(p/'native-initial.bin',hot/f'interval-{i-1:04d}'/'native-final.bin')
            eq(p/'native-initial.bin',c/'native-initial.bin')
            eq(p/'native-final.bin',c/'native-final.bin')
            eq(p/'stdout',c/'stdout')
            if i>cut:eq(p/'native-final.bin',cold/f'interval-{i:04d}'/'native-final.bin')
            v=row['components_cm'];assert len(v)==10
            # independent stock and interface ledgers
            close(v[0],z['stocks_cm'][0]-a['stocks_cm'][0],1e-9)
            close(v[1],z['stocks_cm'][1]-a['stocks_cm'][1],1e-9)
            close(v[2],-v[3],1e-9)
            close(v[0],v[2]+sum(v[4:7]),1e-9)
            close(v[1],v[3]+v[7]-sum(v[8:10]),1e-9)
            bal=math.fsum([z['stock_cm'],-a['stock_cm'],-row['in_cm'],row['out_cm']])
            maxbal=max(maxbal,abs(bal),abs(row['cumulative_residual_cm']));maxchild=max(maxchild,row['maximum_child_component_residual_cm'])
            assert maxbal<=1e-9 and maxchild<=1e-10
            qin+=row['in_cm'];qout+=row['out_cm'];ids.append(z['sha256'])
            if opt=='O2':
                prev=d/(name+'O0hot')/f'interval-{i:04d}'
                eq(p/'native-initial.bin',prev/'native-initial.bin');eq(p/'native-final.bin',prev/'native-final.bin');eq(p/'stdout',prev/'stdout')
        close(qin,.001);close(qout,.001)
        z=inventory(hot/f'interval-{accepted:04d}'/'native-final.bin',mat)
        result[opt]={'completed':success,'accepted':accepted,'requested':last,'native_sha256_by_interval':ids,'initial_sha256':H(hot/'interval-0001/native-initial.bin'),
          'max_independent_balance_cm':maxbal,'max_child_balance_cm':maxchild,'total_external_input_cm':qin,'total_external_output_cm':qout,'final_groundwater_cm':z['groundwater_cm'],
          'final_stocks_cm':z['stocks_cm'],'max_native_seconds':max(r['seconds'] for r in public['routes']),
          'build_source_head':load(b/'APPLICATION.json')['build']['source_head'],'cold_replayed_from':cut,'private_conservative_identity':True}
        assert result[opt]['max_native_seconds']<=20 and result[opt]['build_source_head']==report['canonical']
        if not success:
            p=hot/f'interval-{last:04d}';c=cons/str(last);r=d/('runtime10'+opt)/str(last)
            for x in (p,c,r,cold/f'interval-{last:04d}'):
                assert not (x/'native-final.bin').exists()
                eq(x/'native-initial.bin',x/'native-refused.bin');eq(p/'native-refused.bin',x/'native-refused.bin')
            assert 'MOD38_RESULT F F          11           0           0' in (r/'stdout').read_text()
            result[opt]['refused_sha256']=H(p/'native-refused.bin')
            s=[line.split() for line in (r/'stdout').read_text().splitlines() if 'MOD38_SOLVE' in line]
            report['solver'][opt]=[{'dt_day':float(row[1]),'status':int(row[2]),'iterations':int(row[3]),'backtracking_attempts':int(row[4])} for row in s]
    report['cases'][name]=result
assert report['solver']['O0']==report['solver']['O2']
for opt in ('O0','O2'):
    a=d/('grid10r2'+opt+'hot');b=d/('grid10r4'+opt+'hot')
    head=[];gwl=[];macro=[]
    mat=material_from_source_packet((d/('grid10r2'+opt)/'material.bin').read_bytes())
    # Same material model can have another identity; use its own packet.
    mat2=material_from_source_packet((d/('grid10r4'+opt)/'material.bin').read_bytes())
    for i in range(1,6):
        p=a/f'interval-{2*i:04d}'/'native-final.bin';q=b/f'interval-{4*i:04d}'/'native-final.bin'
        x,y=payload(p,10),payload(q,10)
        head.append(max(abs(v-w) for v,w in zip(x,y)))
        x,y=inventory(p,mat),inventory(q,mat2)
        assert x['clock']==y['clock']
        gwl.append(abs(x['groundwater_cm']-y['groundwater_cm']));macro.append(abs(x['stocks_cm'][1]-y['stocks_cm'][1]))
    report['refinement'][opt]={'max_pressure_difference_each_common_endpoint_cm':head,'max_groundwater_difference_cm':max(gwl),'max_macro_stock_difference_cm':max(macro)}
    c=d/('control'+opt+'hot');status=load(c/'RESULT.json');assert status['status']=='REQUESTED_INTERVALS_COMPLETED' and status['accepted_interval']==2
    report['control'][opt]=[H(c/f'interval-{i:04d}'/'native-final.bin') for i in (1,2)]
assert report['control']['O0']==report['control']['O2']
Path(sys.argv[3]).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
print('78 completed public intervals; exact private/cold and O0/O2 identities; 2 coarse refuses')
