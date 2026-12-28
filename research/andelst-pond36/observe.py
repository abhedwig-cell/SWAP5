"""Private observation of accepted SWAP5 intervals. Apply only to the pinned MOD35 diagnostic."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import time

sys.path.insert(0,'app/hybrid_water')
import macro_project as project
from native_inventory import read_native

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check(test,label):
    if not test:
        raise ValueError(label)

def build(bundle, directory, source, derivative, factor):
    meta, base=project.verify_bundle(bundle)
    config=meta['build']
    for row in config['compile']:
        check(sha(Path(row['object']))==row['object_sha256'],row['source'])
    check(sha(source)=='c04d6d4136a86ee2a401bba001b931587031668cbe4a401a579123c86172c9ea','MOD35 driver')
    check(sha(derivative)=='38b56cc554f8d8de042bfcb256cba59bab269c4ade0667856027618936ede017','exchange module')
    directory.mkdir()
    text=source.read_text()
    def change(before,after):
        nonlocal text
        check(text.count(before)==1,before)
        text=text.replace(before,after)
    change('dt=material%values(3)/1d0',f'dt=material%values(3)/{factor}d0')
    change(' call publish(trim(output)//\'-initial.bin\');call inventory(stocks0)',""" open(981,file='state.bin',access='stream',form='unformatted',status='new')
 open(982,file='flux.bin',access='stream',form='unformatted',status='new')
 next_time=t0
 call publish(trim(output)//'-initial.bin');call inventory(stocks0)""")
    change('    sum(p%macropore%water_domain_cp),p%ponding_depth,p%rutter%canopy_storage()]',"""    sum(p%macropore%water_domain_cp),p%ponding_depth,p%rutter%canopy_storage()]
   write(981)next_time,p%groundwater_level,stocks,p%pressure_head(1:112),p%water_content(1:112),sum(p%macropore%water_domain_cp,dim=2)""")
    change("    mr=c(1)-c(3)-sum(c(5:7))", """    write(982)a%t0,a%t1,c,a%macropore_pond_accepted_cm,a%macropore_rapid_outflow_cm, &
      a%macropore_matrix_exchange,a%macropore_water_end(:,1),a%macropore_pond_requested_cm, &
      a%macropore_requested_cm,a%macropore_accepted_cm,a%macropore_returned_cm
    mr=c(1)-c(3)-sum(c(5:7))""")
    driver=directory/'driver.f90'
    driver.write_text(text)
    rsp=(bundle/'native-build/link.rsp').read_text()
    exe=directory/'window'
    for old,new in [(str(base),exe),(config['compile'][275]['object'],derivative),
                    (config['compile'][290]['object'],driver),('-J'+str(bundle/'native-build'),'-J'+str(directory))]:
        check(rsp.count(old)==1,old)
        rsp=rsp.replace(old,str(new))
    (directory/'link.rsp').write_text(rsp)
    sp.run(['gfortran','@link.rsp'],cwd=directory,check=True)
    return meta,exe

def day(bundle,meta,exe,seed,n,path,expected):
    native=bundle/'input/native-input'
    mat=(native/'material.bin').read_bytes()
    path.mkdir()
    target=path/'end.bin'
    start=time.monotonic()
    proc=sp.run([str(exe),str(native),str(seed),str(target),str(meta['project']['material_id']),str(n)],
                cwd=path,capture_output=True,timeout=20)
    seconds=time.monotonic()-start
    (path/'stdout').write_bytes(proc.stdout)
    (path/'stderr').write_bytes(proc.stderr)
    check(proc.returncode==0 and seconds<=20 and target.is_file(),str(proc.stderr[-350:]))
    check(seed.read_bytes()==Path(str(target)+'-initial.bin').read_bytes(),'Start bytes')
    if expected is not None:
        check(sha(seed)==expected['initial'] and sha(target)==expected['final'],'MOD35 reproduction')
    old,new=[read_native(p.read_bytes(),mat) for p in (seed,target)]
    check(old['clock']==n-1 and new['clock']==n,'clock')
    if expected is not None:
        check(new['groundwater_cm']==expected['groundwater_cm'],'GWL')
    lines=proc.stdout.decode().splitlines()
    c,=[list(map(float,x.split()[1:])) for x in lines if 'PROJECT_COMPONENTS' in x]
    v,=[list(map(float,x.split()[1:])) for x in lines if 'PROJECT_INVENTORY' in x]
    project.check_components(c[2:12],old['stocks_cm'],new['stocks_cm'],c[-1])
    if expected is not None:
        check(c[2:12]==expected['components_cm'],'daily components')
    residual=new['stock_cm']-old['stock_cm']-v[10]+v[11]
    check(abs(residual)<=1e-9,'balance')
    if expected is not None:
        check(residual==expected['residual_cm'],'reference balance')
    check(not any('OBS34_SPLIT' in l for l in lines),'unexpected split')
    record=dict(day=n,seconds=seconds,exe=sha(exe),start=sha(seed),final=sha(target),state=sha(path/'state.bin'),
                flux=sha(path/'flux.bin'),stdout=sha(path/'stdout'),residual_cm=residual)
    (path/'check.json').write_text(json.dumps(record,indent=2)+'\n')
    print(n,round(seconds,2),new['groundwater_cm'],flush=True)
    return target
