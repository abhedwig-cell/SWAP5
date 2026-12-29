"""Private public-profile differential, no production or capsule edits."""
from pathlib import Path
import json,subprocess as sp,sys,hashlib
import re
root=Path(sys.argv[1]).resolve();bundle=Path(sys.argv[2]).resolve();stage=Path(sys.argv[3]).resolve()
mode=sys.argv[4];prior=Path(sys.argv[5]).resolve()
stage.mkdir(exist_ok=False,parents=True)
meta=json.loads((bundle/'APPLICATION.json').read_text());build=meta['build']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rsp=Path(bundle/'native-build/link.rsp').read_text()
for entry in build['compile']:
    assert sha(root/entry['source'])==entry['source_sha256'],entry['source']
    assert sha(Path(entry['object']))==entry['object_sha256'],entry['object']
row=next(r for r in build['compile'] if r['source']=='app/hybrid_water/macro_project08.f90')
s=(root/row['source']).read_text()
key=' if(s/=0)then\n  call app%copy_committed_for_crop'
assert s.count(key)==1
s=s.replace(key,""" if(s/=0)then
  write(*,*)'MOD38_STATUS',s
  if(allocated(results))then
    write(*,*)'MOD38_RESULT',results(1)%completed,results(1)%committed, &
      results(1)%solver_rejections,results(1)%temporal_rejections,results(1)%mass_rejections
  endif
  call app%copy_committed_for_crop""")
if mode=='conservative':
    key='p%macropore_active=.true.;allocate(p%macropore,source=m%macro)'
    assert s.count(key)==1
    s=s.replace(key,key+'\n   p%macropore%rate_template%limiter%conservative_storage_bounds=.true.')
    key=' close(u);forcing=selected'
    assert s.count(key)==1
    s=s.replace(key,key+';forcing%experimental_process_combinations=.true.')
    # The MOD35 derivative extension is also included. No top input is
    # present, so the redistribution branch should not be needed.
    r=next(r for r in build['compile'] if r['source'].endswith('/mod_ppa_wu05a15_exchange_derivative.f90'))
    d=stage/'mod_ppa_wu05a15_exchange_derivative.f90';d.write_bytes((root/r['source']).read_bytes())
    # Extract the exact patch hunks and apply against the verified source.
    patch=Path(__file__).with_name('mod35-derivative.patch')
    p=sp.run(['patch',str(d),str(patch)],capture_output=True,check=True)
    rsp=rsp.replace(r['object'],str(d))
if mode=='runtime-observe':
    r=next(r for r in build['compile'] if r['source'].endswith('/mod_macropore_single_column_runtime.f90'))
    d=stage/'mod_macropore_single_column_runtime.f90'
    lines=(root/r['source']).read_text().splitlines()
    out=[]
    for i,line in enumerate(lines,1):
        if line.strip()=='result%status=MACRO_RUNTIME_FAILED':
            out.append(f"        write(*,*) 'MOD38_STAGE', {i}")
        out.append(line)
        if line.strip()=='call solver%solve(request,workspace,corrector)':
            out.extend(["        write(*,*) 'MOD38_SOLVE',dt,corrector%status,corrector%diagnostics%nonlinear_iterations, &",
                        "            corrector%diagnostics%backtracking_attempts,corrector%unrounded_mass_balance_residual"])
    d.write_text('\n'.join(out)+'\n')
    rsp=rsp.replace(r['object'],str(d))
p=stage/'driver.f90';p.write_text(s)
exe=stage/'probe';rsp=rsp.replace(row['object'],str(p)).replace(build['executable'],str(exe))
rsp=rsp.replace('-J'+str(bundle/'native-build'),'-J'+str(stage))
(stage/'link.rsp').write_text(rsp)
sp.run([build['compiler'],'@'+str(stage/'link.rsp')],cwd=stage,check=True)
previous='-'
count=len(json.loads((bundle/'source/forcing.json').read_text())['intervals'])
for index in range(1,count+1) if mode=='conservative' else [5]:
    if mode in ('observe','runtime-observe'):previous=str(prior/'interval-0004/native-final.bin')
    case=stage/str(index);case.mkdir()
    prefix=case/'native'
    result=sp.run([str(exe),str(bundle),str(meta['material']['material_id']),str(index),str(prefix),previous],capture_output=True,timeout=20)
    (case/'stdout').write_bytes(result.stdout);(case/'stderr').write_bytes(result.stderr)
    print(mode,index,result.returncode,result.stdout.decode().splitlines()[-2:],flush=True)
    if result.returncode:
        assert (case/'native-refused.bin').read_bytes()==(case/'native-initial.bin').read_bytes(),'rollback bytes'
        if mode in ('observe','runtime-observe'):
            assert (case/'native-refused.bin').read_bytes()==(prior/'interval-0005/native-refused.bin').read_bytes()
        break
    previous=str(case/'native-final.bin')
