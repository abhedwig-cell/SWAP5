"""Focused real production mapping only. Hard20s per native route; no periods."""
import argparse
import copy
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import time
import zlib

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_v5_mapping import prepare_source_bound_v5
from prepare import prepare


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--opt',choices=['O0','O2'],required=True)
    p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--prepared',type=Path,required=True)
    p.add_argument('--reuse-build',type=Path,help='Exact unchanged component objects only; new adapters and driver always rebuilt')
    a=p.parse_args()
    build=a.build_dir.resolve();out=a.output.resolve();prepared=a.prepared.resolve()
    for folder in (build,out):
        assert ROOT not in folder.parents and folder!=ROOT
        folder.mkdir(parents=True,exist_ok=False)
    declaration=json.loads((prepared/'declaration.json').read_text());case=prepared/'case'
    mapped=prepare_source_bound_v5(case,declaration)
    snapshot=out/'source-snapshot';mapped.materialize_sources(snapshot)
    (out/'mapped-input.json').write_text(json.dumps(mapped.receipt,indent=2)+'\n')
    packet=out/'material.bin';packet.write_bytes(mapped.material_packet)
    crop=out/'crop.bin';crop.write_bytes(mapped.crop_packet)
    fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe')
    env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1','GIT_NO_LAZY_FETCH':'1'}
    r=dict(scope='One real source-bound v5 material/initial/first forcing mapping, no Richards advance',
           source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
           compiler_sha256=sha(fc),optimization=a.opt,compile=[],runs={},public_command_ready=False,
           dynamic_steps=0,native_limit_seconds=20,complete=False)
    def persist(): (out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    def command(argv,limit=20):
        t=time.monotonic()
        try:
            q=subprocess.run([str(x) for x in argv],cwd=build,env=env,capture_output=True,text=True,timeout=limit)
            return dict(argv=[str(x) for x in argv],seconds=time.monotonic()-t,limit_seconds=limit,returncode=q.returncode,stdout=q.stdout,stderr=q.stderr)
        except subprocess.TimeoutExpired as e:
            r['censor']=dict(argv=[str(x) for x in argv],seconds=time.monotonic()-t,limit_seconds=limit,stdout=str(e.stdout),stderr=str(e.stderr),completed=False)
            persist();raise
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    probe='tests/macro_mapping07/mapping_case.f90';ordered,direct=dep.strict_closure(ROOT,[probe],[probe])
    flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-I'+str(build),'-J'+str(build)]
    if a.opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
    prior=None
    if a.reuse_build:
        prior=json.loads(a.reuse_build.read_text());assert prior['compiler_sha256']==sha(fc) and prior['optimization']==a.opt
        assert prior['link']['returncode']==0
        old_build=Path(prior['link']['argv'][-1]).parent
        previous={x['source']:x for x in prior['compile']}
        assert [f for f in prior['flags'] if not f.startswith(('-I','-J'))]==[f for f in flags if not f.startswith(('-I','-J'))]
        flags+=['-I'+str(old_build)]
        r['reused_build_receipt_sha256']=sha(a.reuse_build)
        r['reused_module_images']={p.name:sha(p) for p in old_build.glob('*.mod')}
    objects=[]
    for i,source in enumerate(ordered):
        obj=build/(str(i).zfill(3)+'-'+source.stem+'.o')
        name=source.relative_to(ROOT).as_posix()
        if prior and name.startswith('src/') and name not in ('src/adapter/mod_fmr_macropore_v5_input_mapping.f90','src/adapter/mod_fmr_macropore_v5_forcing_mapping.f90'):
            old=previous[name];assert old['source_sha256']==sha(source)
            original=old_build/obj.name;assert sha(original)==old['object_sha256']
            r['compile'].append(dict(old,reused_object=str(original),reused_component_only=True));objects.append(original);persist();continue
        c=command([fc,*flags,'-c',source,'-o',obj]);row=dict(source=source.relative_to(ROOT).as_posix(),source_sha256=sha(source),command=c)
        r['compile'].append(row);persist();assert c['returncode']==0,c
        row.update(object_sha256=sha(obj));objects.append(obj)
    exe=build/'mapping.exe';c=command([fc,*flags,*objects,'-o',exe]);r['link']=c;persist();assert c['returncode']==0,c
    r['flags']=flags;r['executable_sha256']=sha(exe)
    args=[snapshot/'andelst_meteo.998',snapshot/'andelst_rain.998',snapshot/'andelst_rain.999']
    def run(label,mode,material=packet,crop_path=crop,weather=None):
        dest=out/(label+'.bin');values=[*args]
        if weather is not None:values[0]=weather
        c=command([exe,mode,material,crop_path,*values,dest,str(mapped.material_id)]);r['runs'][label]=c;persist();assert c['returncode']==0,c
        return dest
    output=run('mapped','valid');again=run('repeat','valid');assert output.read_bytes()==again.read_bytes()
    # Genuine preflight refusals, before any packet/output publication.
    rejected=[]
    for name,change in [('missing-explicit-v5',lambda d:d.pop('physical_operator')),
                        ('wrong-operator',lambda d:d.update(physical_operator='manual-darcy-surface-connection-v1')),
                        ('implicit-dummy-coefficients',lambda d:d.pop('active_v5_sorptivity'))]:
        d=copy.deepcopy(declaration);change(d)
        try:prepare_source_bound_v5(case,d)
        except ValueError:rejected.append(name)
        else:raise AssertionError(name)
    for label,modify in [('original-full-heat1',lambda b:b.replace(b'  SWHEA = 0 ',b'  SWHEA = 1 ',1)),
                          ('changed-active-input',lambda b:b.replace(b'  CFBS = 1.2 ',b'  CFBS = 1.3 ',1))]:
        badcase=out/label;mapped.materialize_sources(badcase)
        swp=badcase/'swap.swp';before=swp.read_bytes();after=modify(before);assert after!=before;swp.write_bytes(after)
        try:prepare_source_bound_v5(badcase,declaration)
        except ValueError:rejected.append(label)
        else:raise AssertionError(label)
    invalids={'truncated-material':mapped.material_packet[:-8],
              'wrong-operator-packet':mapped.material_packet[:40]+struct.pack('<q',4)+mapped.material_packet[48:],
              'extra-material-word':mapped.material_packet+bytes(8)}
    changed=bytearray(mapped.material_packet);changed[300]^=1;invalids['corrupt-material']=bytes(changed)
    foreign=struct.pack('<q',mapped.material_id+1)
    body=mapped.material_packet[:32]+foreign+mapped.material_packet[40:-4]
    invalids['foreign-material-id']=body+struct.pack('<I',zlib.crc32(body))
    body=invalids['wrong-operator-packet'][:-4]
    invalids['wrong-operator-packet']=body+struct.pack('<I',zlib.crc32(body))
    for name,body in invalids.items():
        bad=out/(name+'-input.bin');bad.write_bytes(body);dest=run(name,'material-refusal',material=bad);assert not dest.exists()
    bad=out/'bad-crop.bin';bad.write_bytes(mapped.crop_packet[:-8]);assert not run('truncated-crop','forcing-refusal',crop_path=bad).exists()
    body=mapped.crop_packet[:56]+foreign+mapped.crop_packet[64:-4]
    bad=out/'foreign-crop.bin';bad.write_bytes(body+struct.pack('<I',zlib.crc32(body)))
    assert not run('foreign-forcing-id','forcing-refusal',crop_path=bad).exists()
    bad=out/'bad-weather.998';bad.write_bytes(b'not weather\n');assert not run('bad-weather','forcing-refusal',weather=bad).exists()
    r['preflight_refusals']=rejected
    # Decode the mapped output independently; the production adapter never sees these oracles.
    data=output.read_bytes();offset=0
    def take(name,count,kind='d'):
        nonlocal offset
        v=struct.unpack_from('<'+str(count)+kind,data,offset);offset+=8*count;return v
    header=take('header',4,'q');assert header==(112,5,8,mapped.material_id)
    names=['z','dz','heads','theta','matrix_area','static_volume','diameter','wall_correction','dynamic_volume','subsidence']
    actual={name:take(name,112) for name in names};actual['coefficients']=take('coefficients',42*112)
    for name in ['fraction','cdarcy','volume','water','sorptivity','theta_reference','absorption_time']:actual[name]=take(name,5*112)
    actual['potential_bottom']=take('potential_bottom',5,'q');actual['actual_bottom']=take('actual_bottom',5,'q')
    tail=take('summary',22);rooted=take('rooted',1,'q')[0];roots=take('roots',rooted+1);sink=take('sink',112)
    boundary=take('boundary',8)
    material={k:take(k,112)for k in ['sorption_max','sorption_alpha','sorption_parallel','shrink_a','shrink_b','shrink_c','shrink_d']}
    assert offset==len(data)
    assert boundary[0]==10 and abs(boundary[1]-(-80.9+.4*.002))<=1e-12
    assert abs(boundary[2]-(35795+.002))<=1e-12
    assert boundary[3:]==(-75.,500.,220.,-85.,1000.)
    oracle=prepared/'oracle';initial=json.loads((oracle/'initial-result.json').read_text());raw=(oracle/'initial-initial-context.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==initial['payload_sha256']
    expected={f['name']:struct.unpack('<'+str(f['bytes']//8)+('q' if f['type']=='i8' else 'd'),raw[f['offset']:f['offset']+f['bytes']]) for f in initial['schema']}
    errors={}
    for name in names+['fraction','cdarcy','volume','water','sorptivity','theta_reference','absorption_time']:
        delta=max(abs(x-y) for x,y in zip(actual[name],expected[name]));errors[name]=delta
        tolerance=1e-13 if name in ['dynamic_volume','subsidence'] else 1e-14
        assert delta<=tolerance,(name,delta,tolerance)
    for name in ['potential_bottom','actual_bottom']:assert actual[name]==expected[name]
    assert actual['coefficients']==expected['coefficients']
    for name in material:
        reference=[expected[name][l-1] for l in expected['layer']]
        delta=max(abs(x-y)for x,y in zip(material[name],reference));errors['material_'+name]=delta
        assert delta<=1e-14,(name,delta)
    original_stock=math.fsum(t*d*f for t,d,f in zip(expected['theta'],expected['dz'],expected['matrix_area']))+math.fsum(expected['water'])
    independent_stock=math.fsum(t*d*f for t,d,f in zip(actual['theta'],actual['dz'],actual['matrix_area']))+math.fsum(actual['water'])+tail[19]
    assert abs(independent_stock-original_stock)<=1e-9 and abs(independent_stock-tail[1])<=1e-9
    demand=struct.unpack('<8q21d',(oracle/'forcing-demand-context.bin').read_bytes())[8:]
    expected_forcing=[demand[i] for i in [0,6,7,8,9,10,13,3,4,11]]+[30.,0.,0.,demand[8],0.,0.,0.]
    for x,y in zip(tail[5:],expected_forcing):assert abs(x-y)<=1e-14,(x,y)
    rb=(oracle/'forcing-root-context.bin').read_bytes();rh=struct.unpack_from('<12q',rb);assert rooted==rh[1]
    expected_roots=struct.unpack_from('<'+str(rooted+1)+'d',rb,192)
    assert max(abs(x-y) for x,y in zip(roots,expected_roots))<=1e-14
    request=(oracle/'forcing-first-request.bin').read_bytes();expected_sink=struct.unpack_from('<112d',request,64+18*8)
    assert max(abs(x-y) for x,y in zip(sink,expected_sink))<=1e-14
    assert abs(tail[0]-expected['scalars'][15])<=1e-13
    r.update(complete=True,initial_mapping_errors=errors,independent_initial_inventory_cm=independent_stock,
             original_initial_inventory_cm=original_stock,inventory_difference_cm=independent_stock-original_stock,
             first_forcing_original_comparison=True,rooted_nodes=rooted,maximum_native_seconds=max(c['seconds'] for c in r['runs'].values()),
             output_sha256=sha(output),production_units=len(ordered)-1)
    persist();print(a.opt,'SOURCE_BOUND_V5_MAPPING_PASS',r['maximum_native_seconds'],flush=True)


if __name__=='__main__':main()
