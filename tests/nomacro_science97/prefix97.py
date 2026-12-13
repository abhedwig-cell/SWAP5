"""Bounded original Newton prefix, exact local provider reuse and independent mass."""
import argparse,io,json,math,os,re,shutil,struct,subprocess,sys,time
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science95.read_actual95 import NAMES,capacities,inventory
CONTRACT='tests/nomacro_science97/PROSPECTIVE_STRICT_WATER_PREFIX97_V1.json'
def strict_source(raw):
 s=raw.decode('cp1252').replace('\r\n','\n');old=s
 match=re.search(r'(?im)^subroutine headcalc[^\n]*\n',s);assert match and len(re.findall(r'(?im)^subroutine headcalc[^\n]*\n',s))==1
 added='   use, intrinsic :: ieee_arithmetic, only: ieee_is_finite\n';s=s[:match.end()]+added+s[match.end():]
 anchor='      if (dabs(sum1) > CritDevBalTot) flnonconv = .TRUE.'
 guard="""      ! Explicit SCIENCE97 additional numerical acceptance policy, kg/m2.
      ! F is cm/day. Never adjust a stock, physical port or original budget.
      if (swmacro /= 0 .or. swbotb /= 6 .or. NN /= 34) error stop 9701
      if (.not.all(ieee_is_finite(F(1:NN)))) error stop 9703
      if (10d0*dt*maxval(abs(F(1:NN))) > 1d-13) flnonconv=.true.
      if (10d0*dt*abs(sum(F(1:NN))) > 1d-13) flnonconv=.true.
"""
 assert s.count(anchor)==1;s=s.replace(anchor,anchor+'\n'+guard,1)
 anchor2='   if (.NOT.fldtmin) then';fatal='   if (fldtmin) error stop 9704 ! Never continue an unconverged strict97 trial\n';assert s.count(anchor2)==1;s=s.replace(anchor2,fatal+anchor2,1)
 inverse=s.replace(fatal,'',1).replace(anchor+'\n'+guard,anchor,1).replace(added,'',1);assert inverse==old
 return s.encode('cp1252')
def observer_source(raw):
 s=raw.decode().replace('95','97');assert s.count('if(steps>100000)')==1;s=s.replace('if(steps>100000)','if(steps>10)')
 end=""" open(newunit=u,file='PREFIX97_END.txt',status='replace',action='write')
 write(u,'(a)')'TEN_ACCEPTED_CALLBACK_PREFIX_ONLY_FULL_CLI_CENSORED'
 close(u)
 stop 97
"""
 assert s.count(' if(.not.enabled)return')==1;s=s.replace(' if(.not.enabled)return',' if(.not.enabled)then\n  if(steps==10)then\n'+end+'  end if\n  return\n end if',1)
 assert s.endswith('end subroutine\n');s=s[:-len('end subroutine\n')]+' if(steps==10)then\n'+end+' end if\nend subroutine\n';return s.encode()
def decode(raw):
 rows=[];offset=0
 while offset<len(raw):
  assert len(raw)-offset>=128;h=struct.unpack_from('<9q7d',raw,offset);assert h[:2]==(9701,34) and h[2]==len(rows)+1 and h[3:9]==(0,0,6,0,3,1)
  n=h[1];assert len(raw)-offset>=144+136*n;pos=offset+128;v={}
  for k in NAMES:
   count=n+int(k in ['distance','q']);values=struct.unpack_from('<'+str(count)+'d',raw,pos);assert all(math.isfinite(x) for x in values);v[k]=list(map(F,values));pos+=8*count
  assert pos==offset+144+136*n;rows.append((h,v));offset=pos
 assert offset==len(raw) and len(rows)==10;return rows
def audit(raw):
 rows=decode(raw);origin=rows[0][1];reports=[];previous=None;ML=F(1,10**12);EL=F(1,10**9)
 depth=F(0)
 for dz,temp,cap in zip(origin['dz'],origin['T0'],origin['capacity']):
  assert abs(temp-(5+15*(depth+dz/2)/200))*dz*cap<=EL,'ORIGINAL_GRADIENT_INITIAL_PROFILE';depth+=dz
 assert depth==200,'ORIGINAL_PROFILE_DEPTH'
 for header,v in rows:
  clock,dt,pond,qtop,qbot,tetop,tebot=map(F,header[-7:]);assert dt>0 and pond==qtop==qbot==0 and tetop==v['T1'][0]
  assert all(x==0 for x in v['root']+v['immobile']+v['irrigation']);n=len(v['dz']);faces=[F(0)]+v['q'][1:n]+[F(0)]
  assert all(x>0 for x in v['dz']+v['distance']+v['capacity']+v['conductivity']),'POSITIVE_ORIGINAL_MATERIAL_GEOMETRY'
  assert all(0<=w<=p<=1 for name in ['water0','water1'] for w,p in zip(v[name],v['porosity'])),'ORIGINAL_WATER_DOMAIN'
  for k in ['dz','distance','porosity','quartz','clay','organic']:assert v[k]==origin[k],'ORIGINAL_CONSTANT_MATERIAL_GEOMETRY'
  c0,c1=capacities(v,'water0'),capacities(v,'water1');temperature_bound=max(map(abs,v['T0']+v['T1']))
  assert max(abs(v['capacity'][i]-(c0[i]+c1[i])/2)*v['dz'][i]*temperature_bound for i in range(n))<=EL,'ORIGINAL_MIDPOINT_CONSTITUTIVE_CAPACITY'
  mass=[10*(v['dz'][i]*(v['water1'][i]-v['water0'][i])-dt*(faces[i+1]-faces[i])) for i in range(n)]
  prefix=10*sum(dz*(b-a) for dz,a,b in zip(v['dz'],origin['water0'],v['water1']));assert max(map(abs,mass))<=ML,'STRICT_LOCAL_WATER';assert abs(prefix)<=ML,'STRICT_FIXED_ORIGIN_WATER'
  heat=[F(0)]+[dt*v['conductivity'][i]*(v['T1'][i-1]-v['T1'][i])/v['distance'][i] for i in range(1,n)]+[F(0)]
  conduction=[v['dz'][i]*v['capacity'][i]*(v['T1'][i]-v['T0'][i])-(heat[i]-heat[i+1]) for i in range(n)];assert max(map(abs,conduction))<=EL and abs(sum(conduction))<=EL
  stock=inventory(v,'water1','T1')-inventory(v,'water0','T0');bound=(F(418,100)-F(1212,10**6))*max(map(abs,v['T0']+v['T1']))*sum(map(abs,mass))/10
  assert abs(stock)>EL+bound,'ORIGINAL_GRADIENT_HEAT_NEGATIVE_ROLE_CHANGED'
  if previous is not None:assert v['water0']==previous['water1'] and v['T0']==previous['T1']
  previous=v;reports.append(dict(step=header[2],clock=float(clock),dt=float(dt),maximum_prescribed_boundary_cell_mass_residual_kg_m2=float(max(map(abs,mass))),fixed_origin_mass_residual_kg_m2=float(prefix),maximum_original_conduction_residual_J_cm2=float(max(map(abs,conduction))),original_sensible_inventory_change_J_cm2=float(stock),measured_water_error_enthalpy_bound_J_cm2=float(bound),original_full_sensible_energy_qualified=False))
 return dict(status='BOUNDED97_TEN_ACCEPTED_STRICT_WATER_PREFIX_WITH_ORIGINAL_HEAT_NEGATIVES_PRESERVED',accepted_callbacks=10,rows=reports,maximum_cell_mass_residual_kg_m2=max(r['maximum_prescribed_boundary_cell_mass_residual_kg_m2'] for r in reports),maximum_fixed_origin_mass_residual_kg_m2=max(abs(r['fixed_origin_mass_residual_kg_m2']) for r in reports),original_heat_inventory_negatives_preserved=10,original_full_period_qualified=False,whole_SWAP_energy_qualified=False)
def run(provider,out,opt):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');c=json.loads((R/CONTRACT).read_bytes());ar=RetainedArchive(c['original95_custody']);assert out.is_dir() and not any(out.iterdir());bm=json.loads((provider/'BUILD95.json').read_bytes());assert (provider/'BUILD95.json').read_bytes()==ar.read('builds/local-'+opt+'/BUILD95.json') and bm['effective_optimization']==opt
 fc=Path(shutil.which('gfortran')).resolve();assert H(fc.read_bytes())==bm['compiler_sha256'];version=subprocess.check_output([str(fc),'--version'],text=True);assert version==bm['compiler_version']
 reused={}
 for k,sha in {**bm['compiled_objects'],**bm['modules']}.items():
  p=provider/k;body=p.read_bytes();assert H(body)==sha and body==ar.read('builds/local-'+opt+'/'+k);reused[k]=sha
 lib=provider/'build/ttutil-obj/libttutil.a';assert lib.read_bytes()==ar.read('builds/local-'+opt+'/build/ttutil-obj/libttutil.a')
 old=provider/'build/swap-selected/headcalc.f90';assert old.read_bytes()==ar.read('builds/local-'+opt+'/build/swap-selected/headcalc.f90');head=out/'headcalc97.f90';head.write_bytes(strict_source(old.read_bytes()));observer=out/'observer97.f90';observer.write_bytes(observer_source(git('show',actor+':tests/nomacro_science95/original_heat_observer95.f90')))
 events=[];record=dict(status='BEFORE97_COMPILATION',actual_source=actor,optimization=opt,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version,accepted_original_provider_source=bm['actual_source'],accepted_original_build_manifest_sha256=H((provider/'BUILD95.json').read_bytes()),all_reused_products_exact_actual_Git_bytes=True,retained_provider_products_verified=reused,current_compiler_hash_and_version_exact_to_original_provider=True,cross_host_archival_ABI_reuse=False,generated_headcalc_sha256=H(head.read_bytes()),generated_observer_sha256=H(observer.read_bytes()),original_headcalc_selected_sha256=H(old.read_bytes()),actual_compiles=0,actual_links=0,actual_model_processes=0,events=events,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(out/'BUILD_EXECUTION97.json').write_text(json.dumps(record,indent=2)+'\n')
 def command(cmd,cwd,timeout=60,env=None):
  start=time.monotonic();q=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=timeout,env=env);label='command'+str(len(events));(out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr);events.append(dict(argv=list(map(str,cmd)),cwd=str(cwd),returncode=q.returncode,seconds=time.monotonic()-start,stdout=label+'.stdout',stderr=label+'.stderr'));persist();return q
 persist();sourcecmd=[e['argv'] for e in bm['events'] if '-c' in e['argv'] and any(Path(str(x)).name.lower()=='headcalc.f90' for x in e['argv'])];assert len(sourcecmd)==1
 cmd=sourcecmd[0];original_source=next(x for x in cmd if Path(str(x)).name.lower()=='headcalc.f90');oldobj=next((x for x in cmd if Path(str(x)).name.lower()=='headcalc.o'),None);newobj=out/'headcalc97.o';cmd=[str(fc) if i==0 else str(head) if x==original_source else str(newobj) if x==oldobj else '-J'+str(out) if str(x).startswith('-J') else x for i,x in enumerate(cmd)]
 if '-o' not in cmd:cmd+=['-o',str(newobj)]
 record['actual_compiles']+=1;assert command(cmd,out).returncode==0,'HEAD97_COMPILE_REFUSAL'
 flags=['-'+opt,'-ffp-contract=off','-fcheck=all','-ffree-line-length-none'];obj=out/'observer97.o';record['actual_compiles']+=1;assert command([fc,*flags,'-I',provider/'build/swap-obj','-I',provider/'build/ttutil-obj','-c',observer,'-o',obj],out).returncode==0,'OBSERVER97_COMPILE_REFUSAL'
 exe=out/'original97-prefix.exe';objects=[p for p in sorted((provider/'build/swap-obj').glob('*.o')) if p.name!='headcalc.o'];assert len(objects)==62;record['actual_linked_reused_swap_objects']={p.name:H(p.read_bytes()) for p in objects};record['actual_linked_reused_TTUTIL_library_sha256']=H(lib.read_bytes());record['unused_original_headcalc_and_observer_objects_not_linked']=True;record['actual_links']+=1;assert command([fc,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects,newobj,obj,lib],out).returncode==0,'ORIGINAL97_LINK_REFUSAL'
 results=out/'results';results.mkdir();inputs=[n for n in ar.manifest['files'] if n.startswith('prepared/cases-v5/case1/')];assert len(inputs)==10
 for name in inputs:(results/Path(name).name).write_bytes(ar.read(name))
 text=(results/'swap.swp').read_text(encoding='cp1252');sys.path.insert(0,str(R/'app/hybrid_water'));from experimental_project import switches
 selectors=switches(text);assert all(selectors[k]==v for k,v in dict(SWTILL=0,SWMACRO=0,SWBOTB=6,SWDRA=0,SWFROST=0,SWSNOW=0,SWSOLU=0,SWHEA=1,SWCALT=2).items())
 record.update(status='BEFORE97_BOUNDED_ORIGINAL_PROCESS',executable_sha256=H(exe.read_bytes()),input_inventory={p.name:H(p.read_bytes()) for p in results.iterdir()},actual_model_processes=1);persist()
 try:q=command([exe,'./swap.swp'],results,timeout=c['runtime_timeout_seconds_per_process'],env={**os.environ,'SWAP5_SCIENCE97_TRACE':'1'})
 except subprocess.TimeoutExpired:record.update(status='ORIGINAL97_TIMEOUT_CENSORED_NOT_QUALIFIED');persist();raise
 if q.returncode!=97 or not (results/'PREFIX97_END.txt').is_file():record.update(status='ORIGINAL97_PREFIX_REFUSAL_PRESERVED_NOT_QUALIFIED');persist();raise AssertionError(('Original97 prefix refused',q.returncode,q.stderr.decode(errors='replace')[-1000:]))
 report=audit((results/'accepted-water-heat97.bin').read_bytes());(out/'INDEPENDENT_BALANCE_READ97_V1.json').write_text(json.dumps(report,indent=2)+'\n')
 for k,sha in reused.items():assert H((provider/k).read_bytes())==sha
 assert H(lib.read_bytes())==H(ar.read('builds/local-'+opt+'/build/ttutil-obj/libttutil.a')) and actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 record.update(status='BOUNDED97_STRICT_WATER_PREFIX_PASS_ORIGINAL_HEAT_NEGATIVES_PRESERVED_FULL_CLI_CENSORED',accepted_callbacks=10,original_full_CLI_period_censored=True,new_calendar_days_completed=0,original_unchanged95_periods_reexecuted=0,maximum_cell_mass_residual_kg_m2=report['maximum_cell_mass_residual_kg_m2'],maximum_fixed_origin_mass_residual_kg_m2=report['maximum_fixed_origin_mass_residual_kg_m2'],original_heat_inventory_negatives_preserved=10,all_reused_provider_bytes_unchanged_after_use=True);persist();print(json.dumps({k:record[k] for k in ['status','actual_source','optimization','actual_compiles','actual_links','actual_model_processes','maximum_cell_mass_residual_kg_m2','maximum_fixed_origin_mass_residual_kg_m2']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.provider,a.output,a.opt)
