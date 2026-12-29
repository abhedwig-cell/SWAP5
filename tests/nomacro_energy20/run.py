"""100-digit independent complete soil/skin/leaf inventories and external fluxes."""
import argparse,hashlib,json,shutil,subprocess,time
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_dry_canopy_energy19.f90','src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_soil_canopy_energy20.f90']
def observe(body):
 rows=iter(body.decode().splitlines());reports=[]
 with localcontext() as ctx:
  ctx.prec=100;ex=D.from_float;eps=D(2)**-52;limit=D('1e-9');cl=ex(4.18);cv=ex(1.819);latent=D(2501)
  def values(n):
   row=list(map(float,next(rows).split()));assert len(row)==n,(len(row),n);return row
  def close(a,b):assert abs(ex(a)-b)<=D(128)*eps*max(D(1),abs(b)),(a,str(b))
  for k in range(1,21):
   h=next(rows).split();assert h[:2]==['COUPLED',str(k)],h
   produced=h[3]=='T';assert produced==(k<=8)
   if not produced:
    assert int(h[2])!=0
    if k in (13,14,20):assert h[4:6]==['T','T'] and int(h[6])==0 and int(h[7])!=0
    reports.append(dict(case=k,produced=False,status=int(h[2]),actual_soil_trial_produced=h[4]=='T',leaf_trial_attempted=h[5]=='T',soil_status=int(h[6]),leaf_status=int(h[7])));continue
   mat=values(10);nodal=values(9);flows=values(18);boundary=values(10);forcing=values(11);atmosphere=values(10);temperature=values(4);whole=values(8);leaf=values(5);soil=values(15)
   sat=list(map(ex,mat[:2]));solid=list(map(ex,mat[2:4]));cw=list(map(ex,mat[4:6]));cg=list(map(ex,mat[6:8]));assert cw==[cl,cl] and mat[8:]==[0.,0.]
   dz=list(map(ex,nodal[:2]));w0=list(map(ex,nodal[2:4]));w1=list(map(ex,nodal[4:6]));t0=list(map(ex,nodal[6:8]));conductance=ex(nodal[8])
   wf=list(map(ex,flows[:3]));gf=list(map(ex,flows[3:6]));wi=list(map(ex,flows[6:8]));wo=list(map(ex,flows[8:10]));gi=list(map(ex,flows[10:12]));go=list(map(ex,flows[12:14]));wt=list(map(ex,flows[14:16]));gt=list(map(ex,flows[16:18]))
   wb=list(map(ex,boundary[:2]));gb=list(map(ex,boundary[2:4]));heat=list(map(ex,boundary[4:6]));contact=list(map(ex,boundary[6:8]));tb=list(map(ex,boundary[8:10]))
   dt,e,x1,x2,lo,hi,ks,rain,tr,evap,runoff=forcing;roots=[ex(x1),ex(x2)]
   raw=atmosphere[:3];net=atmosphere[3:6];hc=atmosphere[6:9];ta=ex(atmosphere[9]);ts=ex(temperature[0]);tl=ex(temperature[1]);t=list(map(ex,temperature[2:]))
   # These are typed binary64 integrated source amounts, not residual heat.
   qs=ex(net[0]*dt/1e4);ql=ex(net[1]*dt/1e4);hs=ex(hc[0]*dt*86400./1e4);hl=ex(hc[1]*dt*86400./1e4)
   du=[];mass=[];gas_mass=[]
   for i in range(2):
    delta=dz[i]*(w1[i]-w0[i]);m=delta-wf[i]+wf[i+1]-wi[i]+wo[i];g=-delta-gf[i]+gf[i+1]-gi[i]+go[i]
    scale=max(dz[i]*(w0[i]+w1[i]),abs(wf[i])+abs(wf[i+1])+wi[i]+wo[i],abs(gf[i])+abs(gf[i+1])+gi[i]+go[i])
    assert abs(m)<=min(D('1e-10'),D(128)*eps*scale) and abs(g)<=min(D('1e-10'),D(128)*eps*scale)
    mass.append(m);gas_mass.append(g)
    du.append(dz[i]*((solid[i]+cw[i]*w1[i]+cg[i]*(sat[i]-w1[i]))*t[i]-(solid[i]+cw[i]*w0[i]+cg[i]*(sat[i]-w0[i]))*t0[i]))
   qc=[ex(ks)*(ts-t[0]),conductance*(t[0]-t[1]),-heat[1]+contact[1]*(t[1]-tb[1])]
   qw=[cl*wf[0]*(ts if wf[0]>0 else t[0]),cl*wf[1]*(t[0] if wf[1]>0 else t[1]),cl*wf[2]*(t[1] if wf[2]>0 else wb[1])]
   qg=[cg[0]*gf[0]*(gb[0] if gf[0]>0 else t[0]),cg[0]*gf[1]*(t[0] if gf[1]>0 else t[1]),cg[0]*gf[2]*(t[1] if gf[2]>0 else gb[1])]
   for a,b in zip(soil[:9],qc+qw+qg):close(a,b)
   residuals=[]
   for i in range(2):
    incoming=qc[i]-qc[i+1]+qw[i]-qw[i+1]+qg[i]-qg[i+1]+cl*wi[i]*wt[i]+cg[i]*gi[i]*gt[i]-(cl*wo[i]+cg[i]*go[i])*t[i]
    residuals.append(du[i]-incoming);assert abs(residuals[-1])<=limit
    close(soil[9+i],du[i]);close(soil[11+i],incoming);close(soil[13+i],residuals[-1])
   root=cl*sum(roots[i]*t[i] for i in range(2));old_root=cl*sum(roots[i]*t0[i] for i in range(2))
   root_mass=sum(roots)-ex(e);assert abs(root_mass)<=min(D('1e-10'),D(128)*eps*(sum(roots)+ex(e)))
   soil_air=hs*(ta-ts);leaf_air=hl*(ta-tl);rain_energy=cl*ex(rain)*ex(tr);soil_vapor=ex(evap)*(latent+cv*ts);leaf_vapor=ex(e)*(latent+cv*tl);runoff_energy=cl*ex(runoff)*ts
   skin_residual=qs+soil_air+rain_energy-soil_vapor-runoff_energy-qc[0]-qw[0]
   leaf_residual=ql+leaf_air+root-leaf_vapor
   # Complete external inventory reassembled from INPUT transports, excluding
   # only actual owned internal root amounts. No closing residual is summed.
   external=sum(cl*wi[i]*wt[i]+cg[i]*gi[i]*gt[i]-(cl*(wo[i]-roots[i])+cg[i]*go[i])*t[i] for i in range(2))
   external+=heat[1]+contact[1]*(tb[1]-t[1])-qw[2]-qg[2]
   combined=sum(du)-external-qs-ql-soil_air-leaf_air-rain_energy+soil_vapor+leaf_vapor+runoff_energy
   for v in [skin_residual,leaf_residual,combined]:assert abs(v)<=limit,(k,str(v))
   for a,b in zip(whole,[sum(du),external,root,soil_air,soil_vapor,rain_energy,runoff_energy,combined]):close(a,b)
   for a,b in zip(leaf,[root,leaf_air,leaf_vapor,root_mass,leaf_residual]):close(a,b)
   assert all(lo<=float(v)<=hi for v in t+[tl]);assert roots[0]<=wo[0] and roots[1]<=wo[1]
   if k==1:assert abs(root-old_root)>limit,'initial donor substitution must be discriminated'
   reports.append(dict(case=k,produced=True,cell_residuals=list(map(str,residuals)),water_mass_residuals=list(map(str,mass)),gas_mass_residuals=list(map(str,gas_mass)),skin_residual=str(skin_residual),leaf_residual=str(leaf_residual),complete_external_residual=str(combined),actual_root_energy=str(root),incorrect_initial_root_energy=str(old_root),soil_temperature=temperature[2:],skin_temperature=temperature[0],leaf_temperature=temperature[1]))
  assert next(rows,None) is None
 assert reports[1]['leaf_temperature']>reports[0]['leaf_temperature']
 return reports
def run(output,opt):
 output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();(output/'PRODUCER.json').write_text(json.dumps(dict(actual_source=source,compiler_sha256=H(compiler.read_bytes()),optimization=opt),indent=2)+'\n',encoding='utf8')
 for path in [*[ROOT/p for p in SOURCES],ROOT/'tests/nomacro_energy20/fixture.f90',ROOT/'tests/nomacro_energy20/driver.f90']:
  options=flags if path.name not in ('fixture.f90','driver.f90') else ['-O0',*flags[1:]]
  cmd=[str(compiler),*options,'-I',str(output),'-J',str(output),'-c',str(path)];commands.append(cmd);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf8')
  q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=40);(output/(path.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(path,q.stderr)
 binary=output/'driver.exe';cmd=[str(compiler),*flags,*map(str,sorted(output.glob('*.o'))),'-o',str(binary)];commands.append(cmd)
 q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=30);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf8');q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=15);(output/'run.stdout').write_bytes(q.stdout);(output/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,(q.stdout,q.stderr)
 reports=observe(q.stdout);result=dict(status='ACTUAL_ONE_SOIL_SOLVE_SKIN_LEAF_COMPLETE_EXTERNAL_COMPONENT_PASS_PORTABLE_AND_ADMISSION_PENDING',actual_source=source,optimization=opt,compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],sources={p:H((ROOT/p).read_bytes()) for p in SOURCES},commands=commands,observations=reports,positive_controls=8,refusal_controls=12,full_input_result_retry_controls=20,late_refusals_after_actual_soil=3,compiled_production_units=7,historical_model_periods_executed=0,whole_crop_application_energy_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('commands','observations','sources')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
