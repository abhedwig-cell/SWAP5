"""New May active-crop carrier; fresh external inventory, original full native cold."""
import argparse,copy,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,time,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy22 import original_project as model
from app.soil_energy08.protocol import frames
spec=importlib.util.spec_from_file_location('energy22_provider',ROOT/'tests/nomacro_energy16/build.py');provider=importlib.util.module_from_spec(spec);spec.loader.exec_module(provider)
spec=importlib.util.spec_from_file_location('energy22_soil_oracle',ROOT/'reference/soil-energy08/oracle.py');oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(oracle)
H=lambda b:hashlib.sha256(b).hexdigest()

def observe(directory):
    maxima={k:D(0) for k in ('soil','skin','leaf','whole','root_mass')};count=0;active=0;wet_active=0;tiny_wet=0;large_wet=0
    original={};lines=iter((directory/'energy22-original-input.txt').read_text(encoding='ascii').splitlines());sequence=0
    for line in lines:
        h=line.split();assert h[0]=='ORIGINAL22_INPUT' and len(h)==8
        sequence+=1;ct=int(next(lines));scalars=list(map(float,next(lines).split()));qr=list(map(float,next(lines).split()))
        assert len(scalars)==20 and len(qr)==int(h[3]);original[sequence]=(h,ct,scalars,qr)
    with (directory/'energy22-surface.txt').open(encoding='ascii') as rows,localcontext() as ctx:
        ctx.prec=100;ex=D.from_float;cl=ex(4.18);cv=ex(1.819);latent=D(2501);limit=D('1e-9')
        for t,dt,c,r in frames(directory/'energy08-trace.txt'):
            header=next(rows).split();assert header[0]=='ENERGY22_SURFACE' and list(map(float,header[1:3]))==[t,dt]
            n=int(header[3]);v=list(map(float,next(rows).split()));roots=list(map(float,next(rows).split()));assert n==len(c['dz'])==len(roots) and len(v)==16
            h,ct,scalars,qr=original[int(header[4])]
            assert list(map(float,h[1:3]))==[t,dt] and int(h[3])==n and ct==1
            emerged=h[6:] == ['1','T'];assert emerged or h[6:]==['0','F']
            assert (1<=int(h[5])<=2 if emerged else 0<=int(h[5])<=2) and scalars[4:7]==[0.]*3
            assert 0<=scalars[3]<=1 and scalars[1]==scalars[2]>=0
            gross,irrig,net,nird,bulk=map(ex,scalars[12:17]);inter=ex(scalars[1]);step=ex(dt)
            water=(gross+irrig-net-nird-inter)*step
            assert abs(water)<=min(D('1e-10'),128*ex(2**-52)*(gross+irrig+net+nird+inter)*step)
            wet=list(map(float,next(rows).split()));assert len(wet)==6
            I,Iv,Train,im,irain,ivapor=map(ex,wet)
            assert float(I)==scalars[1]*dt and I==Iv and im==0
            if emerged:assert Train==bulk
            else:assert I==Iv==0
            assert v[4]==(scalars[14]+scalars[15]+scalars[17])*dt
            assert v[6]==scalars[19]*dt and v[7]==scalars[18]
            wet_active+=I>0;tiny_wet+=I>0 and scalars[1]<1e-6;large_wet+=I>0 and scalars[1]>=1e-6
            assert scalars[9]==.5*(scalars[10]+scalars[11])
            if emerged:assert scalars[7]>0 and 1e-6<scalars[8]<1-1e-6
            else:assert scalars[7:9]==[0.,0.] and scalars[0]==0 and all(v==0 for v in qr)
            assert roots==[value*dt for value in qr] and v[12]==scalars[0]*dt
            Qs,Hs,Ta,K,R,Tr,Es,O,Ts,Ql,Hl,Tl,E,reported,lo,hi=map(ex,v)
            x=list(map(ex,roots));temp=list(map(ex,r['temperature']));assert all(lo<=a<=hi for a in temp+[Tl])
            assert c['reference']==0 and c['water_cp']==4.18 and c['heat_into'][0]==c['gas_face'][0]==0
            assert c['contact'][0]==float(K) and c['contact_t'][0]==c['water_boundary_t'][0]==float(Ts)
            local=oracle.solve(c,r['temperature']);soil=max(map(lambda s:abs(D(s)),local['cell_residual']+[local['column_residual']]))
            root=cl*sum((x[i]*temp[i] for i in range(n)),D(0));mass=sum(x,D(0))-E
            assert all(D(0)<=x[i]<=ex(c['water_out'][i]) for i in range(n))
            assert abs(mass)<=min(D('1e-10'),128*ex(2**-52)*(sum(x,D(0))+E))
            wf=ex(c['water_face'][0]);top_water=cl*wf*(Ts if wf>=0 else temp[0])
            ground=K*(Ts-temp[0])+top_water
            skin=Qs+Hs*(Ta-Ts)+cl*R*Tr-Es*(latent+cv*Ts)-cl*O*Ts-ground
            leaf=Ql+Hl*(Ta-Tl)+root+cl*I*Train-(E+Iv)*(latent+cv*Tl)
            assert abs(irain-cl*I*Train)<=128*ex(2**-52)*max(D(1),abs(irain))
            assert abs(ivapor-Iv*(latent+cv*Tl))<=128*ex(2**-52)*max(D(1),abs(ivapor))
            storage=D(0);external=D(0);cg=ex(c['gas_cp'])
            for i in range(n):
                c0=ex(c['solid'][i])+cl*ex(c['water0'][i])+cg*(ex(c['porosity'][i])-ex(c['water0'][i]))
                c1=ex(c['solid'][i])+cl*ex(c['water1'][i])+cg*(ex(c['porosity'][i])-ex(c['water1'][i]))
                storage+=ex(c['dz'][i])*(c1*temp[i]-c0*ex(c['temperature0'][i]))
                external+=cl*ex(c['water_in'][i])*ex(c['water_source_t'][i])+cg*ex(c['gas_in'][i])*ex(c['gas_source_t'][i])
                external-=(cl*(ex(c['water_out'][i])-x[i])+cg*ex(c['gas_out'][i]))*temp[i]
            external+=ex(c['heat_into'][1])+ex(c['contact'][1])*(ex(c['contact_t'][1])-temp[-1])
            for phase,cp in [('water',cl),('gas',cg)]:
                bottom=ex(c[phase+'_face'][-1]);external-=cp*bottom*(temp[-1] if bottom>=0 else ex(c[phase+'_boundary_t'][1]))
            whole=storage-external-Qs-Ql-Hs*(Ta-Ts)-Hl*(Ta-Tl)-cl*R*Tr+Es*(latent+cv*Ts)+(E+Iv)*(latent+cv*Tl)+cl*O*Ts-cl*I*Train
            assert max(soil,abs(skin),abs(leaf),abs(whole))<=limit,(count,str(whole),str(skin),str(leaf),str(soil))
            assert abs(whole-reported)<=128*ex(2**-52)*max(D(1),abs(whole))
            for k,value in [('soil',soil),('skin',skin),('leaf',leaf),('whole',whole),('root_mass',mass)]:maxima[k]=max(maxima[k],abs(value))
            count+=1;active+=E>0
        assert next(rows,None) is None and count and active and wet_active
    return dict(frames=count,actual_positive_root_frames=active,actual_wet_frames=wet_active,actual_below_original_small_frames=tiny_wet,actual_at_or_above_original_small_frames=large_wet,maximum_absolute_residuals={k:str(v) for k,v in maxima.items()},precision_digits=100,whole_external_inventory_reassembled=True)

def prepare(output,opt,energy12=False,*,fresh_provider=False):
    output.mkdir(exist_ok=False);reference=output/'provider';recovered={}
    if fresh_provider:
        # Current compiler, literal original sources, no old model execution.
        from app.hybrid_water import user_prepare
        prepared=user_prepare.prepare(reference)
        provenance=dict(role='Fresh coherent original source provider, zero original model executions',prepared=prepared)
    else:
        z,manifest,prefix,parent_metadata,provenance=provider.provider_archive(opt,energy12)
        compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==parent_metadata['identity']['compiler_sha256']
        for name in z.namelist():
            if name.startswith(prefix):
                b=z.read(name);assert H(b)==manifest[name]['sha256'];p=reference/name.removeprefix(prefix);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);recovered[name]=H(b)
    original=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook';case=output/'case';shutil.copytree(original,case)
    before={p.name:H(p.read_bytes()) for p in original.iterdir() if p.is_file()}
    p=case/'swap.swp';text=p.read_text(encoding='cp1252')
    for key,date in [('TSTART','2002-05-01'),('TEND','2002-05-04')]:
        text,n=re.subn(r'(?mi)^([ \t]*'+key+r'[ \t]*=[ \t]*)\d{4}-\d{2}-\d{2}',lambda m:m[1]+date,text);assert n==1
    # Original fixed irrigation is only January5, outside the new May window.
    # Explicitly disable that unused schedule for this manufactured dry control.
    text,n=re.subn(r'(?mi)^([ \t]*SWIRFIX[ \t]*=[ \t]*)1(?=[ \t!\r\n])',r'\g<1>0',text);assert n==1
    p.write_text(text,encoding='cp1252')
    # Keep original supported SWGERM2. Explicit zero germination heat sum is a
    # manufactured endpoint control, not an estimated crop/field coefficient.
    p=case/'maize.crp';s=p.read_text(encoding='cp1252')
    s,n=re.subn(r'(?mi)^([ \t]*TSUMEMEOPT[ \t]*=[ \t]*)110\.0(?=[ \t!\r\n])',r'\g<1>0.0',s);assert n==1
    p.write_text(s,encoding='cp1252');p=case/'283.met';lines=p.read_text(encoding='cp1252').splitlines();changed=0
    for i,line in enumerate(lines):
        row=line.split(',')
        if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in ('01','02','03'):
            row[4:12]=['18000.0','10.0','22.0','1.4','2.0',{'01':'0.000','02':'0.000001','03':'0.200'}[row[1]],'2.0','0.000'];lines[i]=','.join(row);changed+=1
    assert changed==3;p.write_text('\n'.join(lines)+'\n',encoding='cp1252')
    forcing=output/'energy22.dat';forcing.write_text('ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n',encoding='ascii')
    model.preflight(case,forcing)
    after={p.name:H(p.read_bytes()) for p in case.iterdir() if p.is_file()};assert {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met','maize.crp'}
    roles=dict(role='New explicit warm May simple-crop emergence then actual tiny/moderate wet interception control, not measured field/historical equivalence',original=before,controlled=after,changes='TSTART May1/TEND May4; SWIRFIX0 disables unused January5 schedule; original SWGERM2 retained with explicit manufactured TSUMEMEOPT0 endpoint; only May1/2/3 meteorology controlled warm; May1 dry, May2 daily rainfall0.000001mm, May3 daily rainfall0.200mm; original Braden law and coefficient retained; original calendar/soil and other numerical crop coefficients retained; caloric range0..80 explicitly manufactured',forcing_sha256=H(forcing.read_bytes()),provider_provenance=provenance,recovered_members=recovered,excluded_pair_actual_selections=0)
    (output/'INPUT_ROLES.json').write_text(json.dumps(roles,indent=2)+'\n',encoding='utf8')
    cmd=[sys.executable,'-B',str(ROOT/'tools/solute/run_original_project.py'),'--project',str(case),'--reference-work',str(reference),'--build-only','--kernel-opt',opt,'--donor-opt',opt,'--output',str(output/'parent')]
    q=subprocess.run(cmd,cwd=ROOT,capture_output=True,timeout=240);(output/'parent-build.stdout').write_bytes(q.stdout);(output/'parent-build.stderr').write_bytes(q.stderr);(output/'PARENT_COMMAND.json').write_text(json.dumps(cmd,indent=2)+'\n',encoding='utf8');assert q.returncode==0,(q.stdout[-2000:],q.stderr[-2000:])
    return reference,case,forcing

def finish(output,*,existing_cold=False):
    case=output/'case';forcing=output/'energy22.dat';full=output/'full';first=full/'accepted-column-1-day-1.zip'
    pin=H(first.read_bytes())
    if not existing_cold:model.run(output/'energy',case,forcing,output/'cold',3,restart=first,restart_day=1)
    build=json.loads((output/'energy/BUILD.json').read_bytes())
    assert H(model.host.executable(output/'energy','energy22-donor').read_bytes())==build['donor_sha256']
    def native(path):
        with zipfile.ZipFile(path) as a:return {n:a.read(n) for n in model.host.CHECKPOINT_FILES}
    assert native(full/'accepted-column-1-day-3.zip')==native(output/'cold/accepted-column-1-day-3.zip')
    assert H(first.read_bytes())==pin
    f=list(frames(full/'original/energy08-trace.txt'));c=list(frames(output/'cold/original/energy08-trace.txt'));cut=f[0][0]+1
    assert [row for row in f if row[0]>=cut-1e-8]==c and c
    def surface(path):
        rows=iter(path.read_text().splitlines())
        for line in rows:
            h=line.split();yield (list(map(float,h[1:3])),int(h[3]),list(map(float,next(rows).split())),list(map(float,next(rows).split())),list(map(float,next(rows).split())))
    assert [row for row in surface(full/'original/energy22-surface.txt') if row[0][0]>=cut-1e-8]==list(surface(output/'cold/original/energy22-surface.txt'))
    binding=json.loads((full/'BINDING.json').read_bytes());wrong=copy.deepcopy(binding);wrong['energy_model']['contract']='original-daily-unvegetated-finite-pond-energy17-v1'
    try:model.host.verify_checkpoint(first,1,wrong,output/'wrong-model-origin')
    except ValueError as ex:wrong_model_refusal=str(ex)
    else:raise AssertionError('Foreign physical-model binding accepted')
    reports={kind:observe(output/kind/'original') for kind in ('full','cold')}
    for kind,report in reports.items():(output/(kind+'-INDEPENDENT.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    result=dict(status='ACTUAL_ORIGINAL_INSTANTANEOUS_INTERCEPTION_ALL_STEP_COMPLETE_EXTERNAL_AND_FULL_NATIVE_COLD_LOCAL_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_build_source=build['actual_source'],observations=reports,complete_native_files=list(model.host.CHECKPOINT_FILES),exact_surface_leaf_root_cold_suffix=True,wrong_model_only_refusal=wrong_model_refusal,unique_new_primary_days=3,cold_continuation_days=2,reader_only_no_model_reexecution=existing_cold,old_model_periods_repeated=0,whole_SWAP_energy_qualified=False,whole_historical_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    (output/('FINISH_READER_V2.json' if existing_cold else 'RESULT.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result

def run(output,opt,energy12=False,components=None,*,fresh_provider=False):
    reference,case,forcing=prepare(output,opt,energy12,fresh_provider=fresh_provider)
    model.build(output/'parent',reference/'build',output/'energy',opt,case,forcing,components=components)
    model.run(output/'energy',case,forcing,output/'full',3)
    result=finish(output);print(json.dumps(result));return result

def run_reused(output,prepared,opt):
    # Actual retained input/provider/parent identities; no original model replay.
    output.mkdir(exist_ok=False)
    shutil.copytree(prepared/'case',output/'case');shutil.copyfile(prepared/'energy22.dat',output/'energy22.dat')
    (output/'REUSED_PREPARATION.json').write_text(json.dumps(dict(path=str(prepared),input_roles_sha256=H((prepared/'INPUT_ROLES.json').read_bytes()),parent_BUILD_sha256=H((prepared/'parent/BUILD.json').read_bytes()),original_failure_role='Initial un-emerged SWINTER0 domain refusal; zero accepted frames',provider_recompiles=0),indent=2)+'\n')
    model.build(prepared/'parent',prepared/'provider/build',output/'energy',opt,output/'case',output/'energy22.dat')
    model.run(output/'energy',output/'case',output/'energy22.dat',output/'full',3)
    return finish(output)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-energy12',action='store_true');p.add_argument('--components',type=Path);p.add_argument('--finish-only',action='store_true');a=p.parse_args()
    if a.finish_only:print(json.dumps(finish(a.output.resolve())))
    else:run(a.output.resolve(),a.opt,a.provider_energy12,a.components)
