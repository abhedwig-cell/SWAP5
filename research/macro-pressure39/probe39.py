"""Private instrumented link against verified MOD38 source/build and exact seed."""
import pathlib as p,sys,hashlib,json,subprocess as sp,os
root,bundle,out,seed=map(lambda x:p.Path(x).resolve(),sys.argv[1:5]);mode=sys.argv[5] if len(sys.argv)>5 else 'observe'
out.mkdir(exist_ok=False,parents=True)
meta=json.loads((bundle/'APPLICATION.json').read_text());build=meta['build']
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
for row in build['compile']:
    assert sha(root/row['source'])==row['source_sha256'],row['source']
    assert sha(p.Path(row['object']))==row['object_sha256'],row['object']
row=next(r for r in build['compile'] if r['source']=='src/legacy/b1_10_port/headcalc.f90')
s=(root/row['source']).read_text()
if mode in ('observe','candidate'):
    key='      call jacobian_F()'
    assert s.count(key)==1
    s=s.replace(key,key+'''
      if(NN==10.and.abs(dt-0.001d0)<1d-12)then
         write(*,*)'M39_FLAGS',state%numbit,provider_dynamic_top_active,state%ftoph, &
            picard_conductivity_iteration,consistent_provider_conductivity,fsi_ws%unsaturated_flags(3),provider_macropore_active
         call mod39_snapshot()
      endif''')
    key='         Fmax = maxval(dabs(fsi_ws%residual(1:NN)))'
    assert s.count(key)==1
    s=s.replace(key,key+"""
         if(NN==10.and.abs(dt-0.001d0)<1d-12)then
            write(*,*)'M39_BT',state%numbit,itry,factor,sump,Fmax,maxloc(abs(fsi_ws%residual(:NN)),dim=1), &
                 maxval(abs(state%h(:NN)-fsi_ws%old_head(:NN)))
            write(*,*)'M39_BTH',state%h(:NN)
         endif""")
    key='end subroutine headcalc'
    assert s.count(key)==1
    s=s.replace(key,(p.Path(__file__).with_name('observe39.inc')).read_text()+'\n'+key)
else: raise ValueError(mode)
src=out/'headcalc.f90';src.write_text(s)
exe=out/'probe';rsp=(bundle/'native-build/link.rsp').read_text().replace(row['object'],str(src)).replace(build['executable'],str(exe))
rsp=rsp.replace('-J'+str(bundle/'native-build'),'-J'+str(out))
(out/'link.rsp').write_text(rsp)
sp.run([build['compiler'],'@'+str(out/'link.rsp')],cwd=out,check=True)
q=sp.run([str(exe),str(bundle),str(meta['material']['material_id']),'5',str(out/'native'),str(seed)],capture_output=True,timeout=20)
(out/'stdout').write_bytes(q.stdout);(out/'stderr').write_bytes(q.stderr)
print('returncode',q.returncode,'stdout',len(q.stdout),'stderr',q.stderr.decode()[-350:])
assert q.returncode==(0 if mode=='candidate' else 2)
assert (out/'native-initial.bin').read_bytes()==seed.read_bytes()
if mode=='observe': assert (out/'native-refused.bin').read_bytes()==seed.read_bytes()
else: assert (out/'native-final.bin').exists()
