"""Independent original-HTTP reader; no compiler or physics executions.

Reconstruct packets, inspect every output and read-only/control snapshot, and
evaluate physical equations at100digits. Saved producer PASS is not authority.
"""
import argparse,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
from driver import source,FIELDS
from run import ROOT,sha,scenarios,flatten_f
from oracle import observe
from reuse import DATA,RAW,RAW_SHA,HTTP,convert,read_request,read_result,FLAGS

def packet_from_bytes(b):
    lines=iter(b.decode().splitlines());p,n=map(int,next(lines).split());values=next(lines).split()
    q=dict(zip(('tref','tmin','tmax'),map(float,values[:3])))
    q.update(properties_available=values[3]=='T',conduction_role=int(values[4]),solid_role=int(values[5]),
      phase_owner=next(lines),conduction_owner=next(lines))
    shapes=dict(phase=[p],cp=[p],href=[p],t0=[n],t1=[n],solid=[n],m0=[p,n],m1=[p,n],face=[p,n+1],
      source_in=[p,n],source_out=[p,n],source_t=[p,n],boundary_t=[p,2],transfer=[p,p,n],conduction=[n+1],heat=[n],
      inventory_known=[p,2],source_t_known=[p,n],boundary_t_known=[p,2],solid_known=[n],conduction_known=[n+1],heat_known=[n],transfer_known=[n])
    for key,kind in FIELDS.items():
        converter=int if kind[0]=='i' else (lambda x:x=='T') if kind[0]=='l' else float
        data=list(map(converter,next(lines).split()));shape=shapes[key]
        def unfold(offset,dims,stride):
            if not dims:return data[offset]
            return [unfold(offset+i*stride,dims[1:],stride*dims[0]) for i in range(dims[0])]
        assert len(data)==__import__('math').prod(shape);q[key]=unfold(0,shape,1)
    assert next(lines,None) is None;return q

def result_from_bytes(b):
    lines=b.decode().splitlines();head=lines[0].split();assert len(head)==5
    q=dict(status=int(head[0]),evaluated=head[1]=='T',admissible=head[2]=='T')
    assert head[3:]==['F','F']
    keys=['columns','mass_residual','phase_column','u0','u1','phase_energy_face','net_energy','energy_residual']
    for k,line in zip(keys,lines[1:]):q[k]=list(map(float,line.split()))
    assert len(lines)==(9 if q['evaluated'] else 2)
    return q

def physics(c,q):
    ref=observe(c)
    for k,values in ref.items():
        limits=[D('6.25e-14')]*len(values) if k in ('mass_residual','phase_column') else [D('6.25e-7')]*len(values)
        if k=='columns':limits[:2]=[D('6.25e-14')]*2
        assert len(q[k])==len(values)
        assert all(abs(D.from_float(v)-D(x))<=tol for v,x,tol in zip(q[k],values,limits)),k
    mass=max(abs(D(x)) for x in ref['mass_residual']+ref['phase_column']+ref['columns'][:2])
    energy=max(abs(D(x)) for x in ref['energy_residual']+[ref['columns'][2]])
    expected=4 if mass>D.from_float(1.e-12) else 5 if energy>D.from_float(1.e-5) else 0
    assert q['status']==expected
    return energy

def read(body,science,raw):
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    report=json.loads(z.read('component/RESULT.json'));build=json.loads(z.read('component/BUILD.json'))
    assert build['source_commit']==science
    module=subprocess.check_output(['git','cat-file','blob',science+':src/process/mod_phase_energy13.f90'],cwd=ROOT)
    assert build['production_sha256'] in (sha(module),sha(module.replace(b'\n',b'\r\n')))
    generated=z.read('component/driver.f90');assert generated.replace(b'\r\n',b'\n').decode()==source()
    assert build['driver_sha256']==sha(source().encode())
    assert build['compile_link_closure']==['mod_phase_energy13.f90','generated driver.f90']
    assert len(build['compiler_sha256'])==64 and build['compiler_version']
    exe='component/driver.exe' if 'component/driver.exe' in z.namelist() else 'component/driver'
    assert sha(z.read(exe))==build['executable_sha256']
    for path in ('tests/nomacro_energy13/driver.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/reuse.py'):
        actual=subprocess.check_output(['git','cat-file','blob',science+':'+path],cwd=ROOT)
        assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==actual
    positive=scenarios();assert len(positive)==27
    assert len(report['successes'])==27 and len(report['refusals'])==29
    input_refusals=('missing-inventory','missing-donor','missing-source-donor','missing-heat','missing-conduction',
      'missing-solid','missing-transfer','unknown-phase','duplicate-phase','uninitialized','wrong-latent-sign',
      'zero-cp','water-to-air','diagonal-transfer','negative-mass','temperature-domain','missing-face','short-m1',
      'missing-availability','nan-last')
    expected_refusals={n:1 for n in input_refusals}
    expected_refusals.update({n:2 for n in ('apparent-latent-overlap','unknown-conduction-role','unknown-solid-role','missing-phase-owner')})
    expected_refusals.update({'late-phase-imbalance':4,'unreported-transfer-water-column-closes':4,
      'late-energy-imbalance':5,'local-energy-cancels-in-column':5,'unrepresentable-inventory':3})
    assert set(report['successes'])==set(positive) and set(report['refusals'])==set(expected_refusals)
    max_energy=D(0);count=0
    def inspect(prefix):
        nonlocal count
        c=json.loads(z.read(prefix+'request.json'));assert packet_from_bytes(z.read(prefix+'request.txt'))==c
        q=result_from_bytes(z.read(prefix+'result.txt'))
        assert q['admissible']==(q['status']==0)
        assert z.read(prefix+'request-before.bin')==z.read(prefix+'request-after.bin')
        assert z.read(prefix+'control-before.txt')==z.read(prefix+'control-retry.txt')
        control=result_from_bytes(z.read(prefix+'control-before.txt'));assert control['status']==0 and control['admissible']
        stderr=prefix+('stderr.txt' if prefix+'stderr.txt' in z.namelist() else 'stderr')
        assert not z.read(stderr)
        if q['status'] in (0,4,5):assert q['evaluated'];physics(c,q)
        else:assert not q['evaluated'] and q['columns']==[0.,0.,0.]
        count+=1;return c,q
    for name,c in positive.items():
        actual,q=inspect('component/'+name+'/');assert actual==c and q['status']==0
        max_energy=max(max_energy,physics(c,q))
    for name,saved in report['refusals'].items():
        c,q=inspect('component/refuse-'+name+'/');assert q['status']==saved['status']==expected_refusals[name]!=0
    assert sha(raw)==RAW_SHA
    oldzip=zipfile.ZipFile(io.BytesIO(raw));reused=0
    for artifact,expected in HTTP.items():
        original=oldzip.read('audit/'+artifact+'.zip');assert sha(original)==expected
        old=zipfile.ZipFile(io.BytesIO(original))
        prefixes=sorted(x[:-len('input.json')] for x in old.namelist() if x.startswith('qualification/primitive/old-') and x.endswith('/input.json'))
        assert len(prefixes)==12
        for prefix in prefixes:
            oldc=json.loads(old.read(prefix+'input.json'))['case']
            framed=read_request(iter(old.read(prefix+'request.txt').decode().splitlines()));expected_old=dict(oldc)
            for flag in FLAGS:expected_old.setdefault(flag,False)
            assert framed==expected_old
            oldq=read_result(iter(old.read(prefix+'result.txt').decode().splitlines()),len(oldc['dz']))
            c,q=inspect('reuse/'+artifact+'-'+prefix.split('/')[-2]+'/')
            assert c==convert(oldc,oldq) and q['status']==0
            max_energy=max(max_energy,physics(c,q));reused+=1
    assert reused==48 and count==104
    return dict(status='ORIGINAL_HTTP_PHASE_MASS_LOCAL_COLUMN_ENERGY_AND_READONLY_RETRY_PASS',original_HTTP_sha256=sha(body),
      scientific_source=science,original_old_raw_data=DATA,original_old_RAW_sha256=RAW_SHA,positive_controls=27,refusals=29,
      exact_original_trajectories_reused=48,new_component_queries_read=104,repeated_thermal_or_historical_runs=0,
      max_independent_energy_residual_J_m2=str(max_energy),whole_SWAP_energy_qualified=False,phase_equilibrium_qualified=False,
      universal_internal_rollback_qualified=False,scientific_equivalence='NOT_QUALIFIED',excluded_tillage_bottom9_model_and_negative_selections=0)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--science',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--raw',type=Path)
    a=p.parse_args();raw=a.raw.read_bytes() if a.raw else subprocess.check_output(['git','show',DATA+':'+RAW],cwd=ROOT)
    q=read(a.artifact.read_bytes(),a.science,raw);a.output.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
