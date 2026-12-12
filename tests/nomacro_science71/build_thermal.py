"""Full thermal/surface parent on retained native water; no native water replay."""
import argparse,hashlib,io,json,os,shutil,struct,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fortran_build import MODULE,USE,INTRINSICS
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='aec3288487b246f50326fd9a215cd31c35a5a7a0'
ARCHIVE='integration/nomacro-science71/RAW/SCIENCE71_LOCAL_DYNAMIC_SURFACE_WATER_O0_O2_V1.zip'
SHA='457d947e1b442d90861e03e3b7d51439922bbeb797ea676cc822b415ec4c0d10'

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def main(output,opt):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    output.mkdir(exist_ok=False)
    # Exact retained archive/member decoding, no rerun of already qualified water.
    raw=git('show',DATA+':'+ARCHIVE);assert H(raw)==SHA
    z=zipfile.ZipFile(io.BytesIO(raw));mf=json.loads(z.read('MANIFEST.json'))
    assert mf['result']['local_native_surface_water_observer_O0_O2_qualified']
    inputs=[];locators=[];proof=[]
    for n in [2,4]:
        name=f'science71-native-water-observer-O0-v3/compiled/model_N{n}.stdout'
        row=mf['files'][name];body=z.read(row['member']);assert H(body)==row['sha256'] and len(body)==row['bytes']
        # Both optimizations really emitted identical complete original bytes.
        other=mf['files'][f'science71-native-water-observer-O2-v1/compiled/model_N{n}.stdout']
        b2=z.read(other['member']);assert b2==body and H(b2)==other['sha256']
        locators.append(dict(logical_member=name,**row));(output/f'original_water_N{n}.stdout').write_bytes(body)
        cases=body.decode().split('CASE ')[1:];assert len(cases)==6
        for case in range(1,7):
            lines=cases[case-1].splitlines();assert lines[0].split()==[str(n),str(case)]
            def values(label):
                words=next(x for x in lines if x.startswith(label+' ')).split()[1:]
                return [struct.unpack('>d',bytes.fromhex(v))[0] for v in words]
            forcing=values('FORCING');mass=values('SURFACE_MASS');assert len(mass)==7
            raw_surface=values('NATIVE_SURFACE')
            pool=next(x for x in lines if x.startswith('SURFACE_RESIDUAL ')).split()[1]
            inputs.append(f'{n} {case}')
            inputs.append(' '.join(map(str,[forcing[0],*mass,*raw_surface])))
            inputs.append(pool)
            rest=[*values('DZ'),*values('THETA0'),*values('THETA1'),*values('FACE'),*values('SOURCE'),*values('SINK'),*values('HYDRAULIC')]
            inputs.append(' '.join(map(str,rest)))
            proof.append(dict(nodes=n,case=case,dt_day=forcing[0],surface_mass=mass,retained_member=name))
    data=('\n'.join(inputs)+'\n').encode();(output/'ACTUAL_WATER_INPUT.txt').write_bytes(data)
    custody=dict(data=DATA,path=ARCHIVE,sha256=SHA,blob=git('rev-parse',DATA+':'+ARCHIVE).decode().strip(),members=locators,rows=proof,input_sha256=H(data),new_water_model_executions=0)
    (output/'WATER_INPUT_CUSTODY.json').write_text(json.dumps(custody,indent=2)+'\n')
    # Module-only DFS. The application closure appends external HeadCalc; this
    # process driver has no such external procedure and links the real USE graph.
    target=ROOT/'tests/nomacro_science71/thermal_driver71.f90';providers={};imports={}
    for p in [*sorted((ROOT/'src').rglob('*.f90')),target]:
        txt=p.read_text();imports[p]={x.lower() for x in USE.findall(txt)}-INTRINSICS
        for name in MODULE.findall(txt):
            name=name.lower();assert name not in providers or providers[name]==p
            providers[name]=p
    units=[];seen=set();active=set()
    def visit(p):
        if p in seen:return
        assert p not in active;active.add(p)
        for name in sorted(imports[p]):
            assert name in providers,(p,name)
            if providers[name]!=p:visit(providers[name])
        active.remove(p);seen.add(p);units.append(p)
    visit(target);assert all('headcalc' not in p.name.lower() for p in units)
    fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow','-J'+str(output),'-I'+str(output)]
    models={p.relative_to(ROOT).as_posix():H(git('show',actual+':'+p.relative_to(ROOT).as_posix())) for p in units}
    report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),flags=flags,model_source_sha256=models,events=[],status='BUILDING',whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(argv,kind,stdin=None):
        save();started=time.monotonic()
        try:r=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60,input=stdin)
        except subprocess.TimeoutExpired as e:
            (output/(kind+'.stdout')).write_bytes(e.stdout or b'');(output/(kind+'.stderr')).write_bytes(e.stderr or b'');report['events'].append(dict(kind=kind,command=list(map(str,argv)),status='CENSORED_TIMEOUT',timeout=60));save();raise
        (output/(kind+'.stdout')).write_bytes(r.stdout);(output/(kind+'.stderr')).write_bytes(r.stderr)
        report['events'].append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-started));save();r.check_returncode()
    save();objects=[]
    for i,p in enumerate(units):
        obj=output/(str(i)+'.o');run([fc,*flags,'-c',p,'-o',obj],'compile'+str(i));objects.append(obj)
    exe=output/'thermal_surface71.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes());save()
    run([exe],'model',data)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    report.update(status='REAL_THERMAL_SURFACE71_EXECUTED_INDEPENDENT_READ_PENDING',compiled_closure_files=len(units),compiler_executions=len(units)+1,model_executions=1,new_water_model_executions=0);save()
    print(json.dumps({k:report[k] for k in ['status','actual_source','compiled_closure_files','compiler_executions','model_executions','new_water_model_executions']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
