"""Private algebraic potential difference experiment, unchanged solver gates."""
from pathlib import Path
import json,sys,subprocess as sp,hashlib
mode=sys.argv[5] if len(sys.argv)>5 else 'difference'
root,bundle,out,seed=map(lambda x:Path(x).resolve(),sys.argv[1:5])
out.mkdir(parents=True,exist_ok=False)
meta=json.loads((bundle/'APPLICATION.json').read_text());build=meta['build']
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rsp=(bundle/'native-build/link.rsp').read_text()
for row in build['compile']:
    assert H(root/row['source'])==row['source_sha256'],row['source']
    assert H(Path(row['object']))==row['object_sha256'],row['object']
for name,old,new in [('mod_macropore_hydraulic_wall_exchange.f90','delta=q%macro_level-matrix_level','delta=(q%macro_level-q%cell_elevation)-q%matrix_head'),
                     ('mod_macropore_hydraulic_wall_rates.f90','delta=q%macro_level-(q%matrix_head+q%cell_elevation)','delta=(q%macro_level-q%cell_elevation)-q%matrix_head')]:
    row=next(r for r in build['compile'] if r['source'].endswith('/'+name))
    s=(root/row['source']).read_text();assert s.count(old)==1
    s=s.replace(old,new)
    if mode=='local' and name=='mod_macropore_hydraulic_wall_exchange.f90':
        pairs=[('bottom=q%cell_elevation-.5d0*q%cell_thickness','bottom=-.5d0*q%cell_thickness'),
            ('top=q%cell_elevation+.5d0*q%cell_thickness','top=.5d0*q%cell_thickness'),
            ('matrix_level=q%matrix_head+q%cell_elevation','matrix_level=q%matrix_head'),
            ('wet_top=min(top,max(bottom,q%macro_level))','wet_top=min(top,max(bottom,q%macro_level-q%cell_elevation))'),
            ('bottom=z-.5d0*dz;top=z+.5d0*dz','bottom=-.5d0*dz;top=.5d0*dz'),
            ('wet_top=min(top,max(bottom,macro_level))','wet_top=min(top,max(bottom,macro_level-z))'),
            ('max(bottom,h+z)','max(bottom,h)')]
        for old,new in pairs:
            assert s.count(old)==1,old
            s=s.replace(old,new)
    src=out/name;src.write_text(s);rsp=rsp.replace(row['object'],str(src))
exe=out/'probe';rsp=rsp.replace(build['executable'],str(exe)).replace('-J'+str(bundle/'native-build'),'-J'+str(out))
(out/'link.rsp').write_text(rsp)
sp.run([build['compiler'],'@'+str(out/'link.rsp')],cwd=out,check=True)
for label,indices,previous in [('fixed',[5],str(seed)),('own',range(1,6),'-')]:
    for i in indices:
        case=out/(label+str(i));case.mkdir()
        q=sp.run([str(exe),str(bundle),str(meta['material']['material_id']),str(i),str(case/'native'),previous],capture_output=True,timeout=20)
        (case/'stdout').write_bytes(q.stdout);(case/'stderr').write_bytes(q.stderr)
        print(label,i,q.returncode,q.stdout.decode().splitlines()[-1:],flush=True)
        if q.returncode:
            assert q.returncode==2 and not (case/'native-final.bin').exists()
            assert (case/'native-initial.bin').read_bytes()==(case/'native-refused.bin').read_bytes()
            break
        previous=str(case/'native-final.bin')
