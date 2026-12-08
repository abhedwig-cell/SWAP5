"""New actual original pond trajectory, all-step inventories and complete native cold."""
import argparse,copy,hashlib,importlib.util,io,json,os,re,shutil,struct,subprocess,sys,time,zipfile,zlib
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy17 import original_project as model
from app.soil_energy08.protocol import read_request,read_result
spec=importlib.util.spec_from_file_location('energy16_provider',ROOT/'tests/nomacro_energy16/build.py');provider=importlib.util.module_from_spec(spec);spec.loader.exec_module(provider)
spec=importlib.util.spec_from_file_location('energy17_soil_reference',ROOT/'reference/soil-energy08/oracle.py');reference_oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference_oracle)
H=lambda b:hashlib.sha256(b).hexdigest()

def frames(path):
    # Keep the original framing/packet checks, without retaining a storm's full
    # text and every node dictionary in memory at once.
    with path.open(encoding='ascii') as lines:
        for line in lines:
            h=line.split();assert len(h)==3 and h[0]=='ENERGY08_STEP';t,dt=map(float,h[1:]);assert dt>0
            c=read_request(lines);r=read_result(lines,len(c['dz']));yield t,dt,c,r

def observe(directory):
    soil=frames(directory/'energy08-trace.txt')
    result=[]
    with (directory/'energy17-surface.txt').open(encoding='ascii') as rows, (directory/'energy17-water.txt').open(encoding='ascii') as numerical:
      for frame in soil:
        row=next(rows)
        parts=row.split();assert parts[0]=='ENERGY17_SURFACE';v=list(map(float,parts[1:]));assert len(v)==24
        # Protocol actual packet binds every independently evaluated soil cell.
        time_,dt,c,r=frame
        assert time_==v[0] and dt==v[1]
        with localcontext() as ctx:
            ctx.prec=100;ex=D.from_float
            Q,Hc,K,R,Tr,E,O,Ts,air,rain,vapor,runoff,mass,pond_report,combined_report=v[5:20]
            v0,v1,tp0,storage_report=v[20:24];cl=ex(4.18);cv=ex(1.819);l0=ex(2501.)
            f=ex(c['water_face'][0]);down=max(f,D(0));up=max(-f,D(0))
            pond_delta=cl*(ex(v1)*ex(Ts)-ex(v0)*ex(tp0))
            atmosphere=ex(Q)+ex(Hc)*(ex(v[4])-ex(Ts))+cl*ex(R)*ex(Tr)-ex(E)*(l0+cv*ex(Ts))-cl*ex(O)*ex(Ts)
            ground=ex(K)*(ex(Ts)-ex(r['temperature'][0]))+cl*(down*ex(Ts)-up*ex(r['temperature'][0]))
            pond_res=pond_delta-atmosphere+ground
            soil_obs=reference_oracle.solve(c,r['temperature'])
            assert max(abs(D(x)) for x in soil_obs['cell_residual']+[soil_obs['column_residual']])<D('1e-9')
            soil_res=D(soil_obs['column_residual'])
            combined=soil_res+pond_res
            water=ex(v1)-ex(v0)-ex(R)-up+down+ex(E)+ex(O)
            scale=max(D.from_float(sys.float_info.min),ex(v0)+ex(v1)+ex(R)+up+down+ex(E)+ex(O))
            assert abs(water)<=min(D('1e-10'),128*ex(2**-52)*scale)
            assert c['contact'][0]==K and c['contact_t'][0]==c['water_boundary_t'][0]==Ts
            assert abs(pond_res)<=D('1e-9') and abs(combined)<=D('1e-9')
            nh=next(numerical).split();assert nh[0]=='ENERGY17_WATER' and list(map(float,nh[1:3]))==[time_,dt];n=int(nh[3])
            nr=list(map(D,next(numerical).split()));nl=list(map(D,next(numerical).split()));nc=list(map(D,next(numerical).split()));assert len(nr)==len(nl)==n and len(nc)==4
            assert all(abs(a)<=b for a,b in zip(nr,nl)) and abs(nc[0])<=nc[1] and abs(nc[2])<=nc[3]
            assert abs(sum(nr,D(0))-nc[0])<D('1e-40')
            for i,limit in enumerate(nl):
                expected=D('.25')*min(D('1e-10'),128*ex(2**-52)*ex(c['dz'][i])*(ex(c['water0'][i])+ex(c['water1'][i])))
                assert abs(expected-limit)<D('1e-40')
            assert abs(nc[1]-nl[0])<D('1e-40')
            result.append(dict(time=time_,dt=dt,pond0_cm=v0,pond1_cm=v1,initial_pond_temperature_C=tp0,surface_temperature_C=Ts,independent_pond_storage_J_cm2=str(pond_delta),independent_pond_residual_J_cm2=str(pond_res),independent_combined_J_cm2=str(combined),surface_water_residual_cm=str(water),maximum_independent_soil_residual_J_cm2=str(max(abs(D(x)) for x in soil_obs['cell_residual'])),maximum_recorded_local_Newton_residual_cm=str(max(map(abs,nr))),recorded_Newton_column_residual_cm=str(nc[0]),recorded_Newton_pond_residual_cm=str(nc[2])))
      assert next(rows,None) is None and next(numerical,None) is None and result
    return result

def run(output,opt,energy12=False):
    output.mkdir(exist_ok=False);start=time.monotonic()
    z,manifest,prefix,parent_metadata,provenance=provider.provider_archive(opt,energy12);recovered={}
    reference=output/'provider'
    for name in z.namelist():
        if name.startswith(prefix):
            b=z.read(name);assert H(b)==manifest[name]['sha256'];p=reference/name.removeprefix(prefix);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);recovered[name]=H(b)
    original=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook';case=output/'case';shutil.copytree(original,case)
    before={p.name:H(p.read_bytes()) for p in original.iterdir() if p.is_file()}
    p=case/'swap.swp';text=p.read_text(encoding='cp1252');text,n=re.subn(r'(?mi)^([ \t]*SWCROP[ \t]*=[ \t]*)1(?=[ \t!\r\n])',r'\g<1>0',text);assert n==1;p.write_text(text,encoding='cp1252')
    p=case/'283.met';lines=p.read_text(encoding='cp1252').splitlines();changed=0
    for i,line in enumerate(lines):
        row=line.split(',')
        if len(row)==12 and row[3]=='2002' and row[2]=='01' and row[1] in ('01','02'):
            row[4:12]=['18000.0','10.0','22.0','1.4','2.0','1000.000','2.0','0.000'];lines[i]=','.join(row);changed+=1
    assert changed==2;p.write_text('\n'.join(lines)+'\n',encoding='cp1252')
    forcing=output/'energy17.dat';forcing.write_text('ENERGY17_POND_SURFACE_V1\n0\n15 12 10 8 7 9\n15 8\n14 0.0001\n',encoding='ascii')
    roles=dict(role='Explicit severe warm rainfall pond-storage/native control; not measured meteorology or general field/historical equivalence',original=before,controlled={p.name:H(p.read_bytes()) for p in case.iterdir() if p.is_file()},changes='SWCROP0; first two original meteorological rows warm with1000mm/day labelled rain; soil/hydraulic/numerical parameters unchanged; initial pond temperature14C and film resistance0.0001day*cm2*K/J explicitly supplied',forcing_sha256=H(forcing.read_bytes()),provider_provenance=provenance,recovered_members=recovered,excluded_pair_actual_selections=0)
    (output/'INPUT_ROLES.json').write_text(json.dumps(roles,indent=2)+'\n',encoding='utf8')
    cmd=[sys.executable,'-B',str(ROOT/'tools/solute/run_original_project.py'),'--project',str(case),'--reference-work',str(reference),'--build-only','--kernel-opt',opt,'--donor-opt',opt,'--output',str(output/'parent')]
    q=subprocess.run(cmd,cwd=ROOT,capture_output=True,timeout=240);(output/'parent-build.stdout').write_bytes(q.stdout);(output/'parent-build.stderr').write_bytes(q.stderr);assert q.returncode==0,(q.stdout[-2000:],q.stderr[-2000:])
    model.build(output/'parent',reference/'build',output/'energy',opt,case,forcing)
    model.run(output/'energy',case,forcing,output/'full',2)
    first=output/'full/accepted-column-1-day-1.zip';first_hash=H(first.read_bytes())
    model.run(output/'energy',case,forcing,output/'cold',2,restart=first,restart_day=1)
    full=list(frames(output/'full/original/energy08-trace.txt'));cold=list(frames(output/'cold/original/energy08-trace.txt'));cut=full[0][0]+1
    assert [f for f in full if f[0]>=cut-1e-8]==cold and len(cold)>0
    full_rows=(output/'full/original/energy17-surface.txt').read_text().splitlines();cold_rows=(output/'cold/original/energy17-surface.txt').read_text().splitlines();assert [r for r in full_rows if float(r.split()[1])>=cut-1e-8]==cold_rows
    def native(path):
        with zipfile.ZipFile(path) as a:return {n:a.read(n) for n in model.host.CHECKPOINT_FILES}
    assert native(output/'full/accepted-column-1-day-2.zip')==native(output/'cold/accepted-column-1-day-2.zip') and H(first.read_bytes())==first_hash
    observations={kind:observe(output/kind/'original') for kind in ('full','cold')}
    assert any(q['pond1_cm']>0 for q in observations['full']) and any(q['pond0_cm']>0 for q in observations['cold'])
    result=dict(status='ACTUAL_ORIGINAL_POND_FULL_ENERGY_AND_COMPLETE_NATIVE_COLD_LOCAL_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,unique_new_primary_days=2,full_thermal_frames=len(full),cold_thermal_frames=len(cold),complete_native_exact=True,all_step_observations=observations,wall_seconds=time.monotonic()-start,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='all_step_observations'}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-energy12',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.provider_energy12)
