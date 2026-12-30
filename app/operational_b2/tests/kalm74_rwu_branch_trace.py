"""One frozen05 Wet output-only FD diagnostic. No production/source edits."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,time
R=Path(__file__).parent;W=R.parent;old=W/'operational-b2-native-grouped-pond-sat-r2-O2';new=W/'kalm74-rwu-branch-trace-O2'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def once(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b,1)
def add_rwu_observer(shared,b):
 s=shared.read_text()
 s=once(s,' integer,save::kalm74_operand_role=0 ! OUTPUT ONLY\n','')
 s=once(s,'module mod_b2_shared_surface_energy\n','module mod_b2_shared_surface_energy\n use mod_operational_rwu_io,only:kalm74_operand_role=>operational_rwu_io_role\n')
 shared.write_text(s,newline='\n')
 name=next(Path(c[c.index('-c')+1]).name for c in b['commands'] if '-c'in c and Path(c[c.index('-c')+1]).name.lower()=='rwu_micro.f90')
 p=new/'gnu/source'/name;s=p.read_text()
 prefix='module mod_operational_rwu_io\n implicit none\n integer,save::operational_rwu_io_role=0,fun_calls=0\n logical,save::fun_seen=.false.\n real(8),save::last_fun_arg=0\nend module\n'
 s=once(s,'\nmodule mod_RWU_micro\n','\nmodule mod_RWU_micro\nuse mod_operational_rwu_io\n')
 s=once(s,'real(8)                                   :: TotL, M\n','real(8)                                   :: TotL, M\ninteger :: observed_branch\n')
 s=once(s,'case (Rate)\n','case (Rate)\n   if(operational_rwu_io_role==1.or.operational_rwu_io_role==21)then\n    fun_calls=0;fun_seen=.false.;last_fun_arg=0\n   endif\n')
 s=once(s,'   if (dabs(fxp1) < Tol_2) then\n','   observed_branch=0\n   if (dabs(fxp1) < Tol_2) then\n      observed_branch=1\n')
 s=once(s,'   else if (dabs(fxp2) < Tol_2) then\n','   else if (dabs(fxp2) < Tol_2) then\n      observed_branch=2\n')
 s=once(s,'      xp  = zbrend2(myFun, xp1, xp2, fxp1, fxp2, Tol_2)\n','      observed_branch=3\n      xp  = zbrend2(myFun, xp1, xp2, fxp1, fxp2, Tol_2)\n')
 log="""   if(operational_rwu_io_role==1.or.operational_rwu_io_role==21)then
    write(*,*)'RWU74_BRANCH role branch micro calls seen xp1 xp2 fxp1 fxp2 selectedxp lastmyFun', &
     operational_rwu_io_role,observed_branch,iMicro,fun_calls,fun_seen,xp1,xp2,fxp1,fxp2,xp,last_fun_arg
    write(*,*)'RWU74_INPUT Tpot xTpot DPL LP Tol2 myTolX TolConv Neq NL',Tpot,xTpot,DPL,LP,Tol_2,myTolX,TolConv,Neq,NL
    write(*,*)'RWU74_X',X(1:Neq1)
    write(*,*)'RWU74_Q',Q(1:Neq1)
    write(*,*)'RWU74_PAV',PAV(1:Neq1)
    write(*,*)'RWU74_LAYER',jLayer(1:Neq1)
    write(*,*)'RWU74_NATIVE_H',H(1:NL)
    write(*,*)'RWU74_ALPTOT',alptot(1:NL)
    write(*,*)'RWU74_LRV',Lrv(1:NL)
   endif
"""
 s=once(s,'   ! Final calculations: set return variables \n',log+'   ! Final calculations: set return variables \n')
 s=once(s,'      Alpha_micro_tot = Tact1/Tpot\n','      Alpha_micro_tot = Tact1/Tpot\n      if(operational_rwu_io_role==1.or.operational_rwu_io_role==21)then\n       write(*,*)\'RWU74_BEFORE_NORMALIZE role Tpot Tact1 Tact2 Alpha\',operational_rwu_io_role,Tpot,Tact1,Tact2,Alpha_micro_tot\n       write(*,*)\'RWU74_UPW_BEFORE\',Upw(1:NL)\n      endif\n')
 a='if (iMicro == 1) then\n   ! initial guess\n'
 s=once(s,a,'if(operational_rwu_io_role==1.or.operational_rwu_io_role==21)then\n last_fun_arg=xp;fun_seen=.true.;fun_calls=fun_calls+1\nendif\n'+a)
 p.write_text(prefix+s,newline='\n')
 return name,p

def main():
 assert new.is_dir()
 b=json.loads((old/'BUILD_OPERATIONAL.json').read_text());assert b['status']=='BUILT' and b['source_ref']=='74a8e24b184749cfc612d2742fbb96e895d75eb4'
 for f in ['gnu','ttutil','operational_sources','b2_sources']:shutil.copytree(old/f,new/f,ignore=shutil.ignore_patterns('*.exe'),dirs_exist_ok=True)
 callback=new/'gnu/source/mod_operational_b2_ground_callback.f90';s=callback.read_text()
 s=once(s,' implicit none\n private\n',' implicit none\n private\n logical,public,save::kalm74_fd_trace=.false. ! OUTPUT ONLY scope, never used by an operator.\n')
 a='   canopy%ice_throughfall,canopy%snow_ice_throughfall,canopy%phase%candidate%water%temperature,potential_vapor_mm,node_c,out)\n'
 extra="""  if(kalm74_fd_trace)then
   write(*,*)'KALM74_GROUND_FULL coordinate potential node status available mismatch observed requestedEsEp pair', &
    coordinate,potential_vapor_mm,node_c,out%status,out%available,out%observed_vapor_mismatch, &
    context%observed_vapor_available,out%requested_soil_vapor_mm,out%requested_surface_liquid_vapor_mm,context%observed_vapor_mm
   write(*,*)'KALM74_GROUND_FULL_NATIVE phaseStatus produced E13 actualPorts mode targetTchi',out%phase%status, &
    out%phase%produced,out%phase%ledger%admissible,context%actual_water_ports,context%mode,out%target_c,out%target_ice_fraction
   write(*,*)'KALM74_GROUND_FULL_PORTS inf exf rawRain rawSnow throughL throughI throughSnow Pond', &
    context%incoming%infiltration,context%incoming%exfiltration,context%incoming%rain,context%incoming%snow, &
    canopy%liquid_throughfall,canopy%ice_throughfall,canopy%snow_ice_throughfall,context%pond_cm
  endif
"""
 s=once(s,a,a+extra)
 a='  if(.not.out%numerical_available)out%status=stage%status\n'
 extra="""  if(kalm74_fd_trace)then
   write(*,*)'KALM74_GROUND_PROBE coordinate potential node status numerical mismatch observed requestedEsEp pair', &
    coordinate,potential_vapor_mm,node_c,out%status,out%numerical_available,stage%observed_vapor_mismatch, &
    context%observed_vapor_available,stage%requested_soil_vapor_mm,stage%requested_surface_liquid_vapor_mm,context%observed_vapor_mm
   write(*,*)'KALM74_GROUND_PROBE_NATIVE phaseStatus numerical actualPorts mode targetTchi',out%phase%status, &
    out%phase%numerical_available,context%actual_water_ports,context%mode,stage%target_c,stage%target_ice_fraction
   write(*,*)'KALM74_GROUND_PROBE_PORTS inf exf rawRain rawSnow throughL throughI throughSnow Pond', &
    context%incoming%infiltration,context%incoming%exfiltration,context%incoming%rain,context%incoming%snow, &
    canopy%liquid_throughfall,canopy%ice_throughfall,canopy%snow_ice_throughfall,context%pond_cm
  endif
"""
 s=once(s,a,a+extra);callback.write_text(s,newline='\n')
 shared=new/'gnu/source/mod_b2_shared_surface_energy.f90';s=shared.read_text()
 s=once(s,' implicit none\n private\n',' implicit none\n private\n integer,save::kalm74_operand_role=0 ! OUTPUT ONLY\n')
 a='    if(use_frozen)then\n     call evaluate_solver(linearized_request,xp,plus,plus_probe,root_environment,topology,dry_branch,air_branch,transfer_geometry,transfer_query)'
 extra="""    kalm74_fd_trace=air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context)
    if(kalm74_fd_trace)write(*,*)'KALM74_FD_BEGIN it column dry air modes actual base x plus minus',it,j,dry_branch,air_branch, &
     operational_wet_mode(r%operational_wet_context),operational_ground_mode(r%operational_ground_context), &
     r%operational_actual_ground_ports,x,xp,xm
"""
 s=once(s,a,extra+a)
 a='    base_dew=base%dew_mm>0\n'
 s=once(s,a,"    if(kalm74_fd_trace)write(*,*)'KALM74_FD_STATUS plus minus numerical',plus%status,minus%status,plus_probe%numerical_available,minus_probe%numerical_available\n    kalm74_fd_trace=.false.\n"+a)
 a='    if(.not.plus_same.and..not.minus_same)then\n     y%status=B2_ENERGY_SOLVE;call failed(2);return\n'
 extra="""     if(air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context))then
      write(*,*)'KALM74_CLEAR_FD_REFUSAL it column dry air statuses sameFlags',it,j,dry_branch,air_branch,plus%status,minus%status,plus_same,minus_same
      write(*,*)'KALM74_CLEAR_FD_BASE x residual f dryphase airphase',x,base%residual,base%mean_wet_fraction,base%dry_phase_class,base%air_phase_class
      write(*,*)'KALM74_CLEAR_FD_PLUS x residual f dryphase airphase',xp,plus%residual,plus%mean_wet_fraction,plus%dry_phase_class,plus%air_phase_class
      write(*,*)'KALM74_CLEAR_FD_MINUS x residual f dryphase airphase',xm,minus%residual,minus%mean_wet_fraction,minus%dry_phase_class,minus%air_phase_class
     endif
"""
 s=once(s,a,'    if(.not.plus_same.and..not.minus_same)then\n'+extra+'     y%status=B2_ENERGY_SOLVE;call failed(2);return\n');
 a='   if(it==1.and.present(diagnostics_unit))then\n'
 text="""   if(air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context))then
    write(*,*)'KALM74_CLEAR_BASE it dry air modes status numerical x physical residual',it,dry_branch,air_branch, &
     operational_wet_mode(r%operational_wet_context),operational_ground_mode(r%operational_ground_context), &
     base%status,base_probe%numerical_available,x,base%temperature,base%residual
    write(*,*)'KALM74_CURRENT_FLAG',r%operational_actual_ground_ports
    write(*,*)'KALM74_CLEAR_BASE_CLASSES f dry air wet ground bare empty canonical',base%mean_wet_fraction, &
     base%dry_phase_class,base%air_phase_class,wet_solver_class(base,base_probe),ground_solver_class(base,base_probe), &
     ground_solver_bare(base,base_probe),base%operational_ground%empty_gauge,base%operational_ground%canonical_vapor_heat
    write(*,*)'KALM74_CLEAR_BASE_RSL status produced ra rb rf invL',base%transfer%status,base%transfer%produced, &
     base%transfer%ra,base%transfer%rb,base%transfer%rf,base%transfer%inv_obukhov_m
   endif
"""
 s=once(s,a,text+a)
 a='     call evaluate_solver(r,xp,candidate,candidate_probe,root_environment,topology,dry_branch,air_branch,transfer_geometry,transfer_query)\n'
 text="""     kalm74_fd_trace=air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context).and.(back<=2.or.back==20)
     if(kalm74_fd_trace)write(*,*)'KALM74_CLEAR_LINE_BEGIN it back scale x candidate step',it,back,scale,x,xp,delta
"""
 s=once(s,a,text+a+'     kalm74_fd_trace=.false.\n')
 a="     if(present(diagnostics_unit))then\n      if(back<=2.or.back==20)write(diagnostics_unit,*)'SURFACE_NEWTON_LINE_RESIDUAL'"
 text="""     if(air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context).and.(back<=2.or.back==20))then
      write(*,*)'KALM74_CLEAR_LINE_RESULT it back status numerical physical residual',it,back,candidate%status, &
       candidate_probe%numerical_available,candidate%temperature,candidate%residual
      write(*,*)'KALM74_CLEAR_LINE_CLASSES f dry air wet ground bare',candidate%mean_wet_fraction, &
       candidate%dry_phase_class,candidate%air_phase_class,wet_solver_class(candidate,candidate_probe), &
       ground_solver_class(candidate,candidate_probe),ground_solver_bare(candidate,candidate_probe)
      write(*,*)'KALM74_CLEAR_LINE_RSL status produced ra rb rf invL',candidate%transfer%status,candidate%transfer%produced, &
       candidate%transfer%ra,candidate%transfer%rb,candidate%transfer%rf,candidate%transfer%inv_obukhov_m
     endif
"""
 s=once(s,a,text+a)
 a='   if(back>20)then\n'
 text="""    if(air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context))then
     write(*,*)'KALM74_CLEAR_FINAL_LINE_FAILURE it dry modes range hull x lastcandidate residual',it,dry_branch, &
      operational_wet_mode(r%operational_wet_context),operational_ground_mode(r%operational_ground_context), &
      candidate_range,in_hull,x,xp,candidate%residual
    endif
"""
 s=once(s,a,a+text)

 a='   if(point_only)then\n    base_probe=operational_surface_probe_t()'
 hook="   kalm74_operand_role=0\n   if(air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context))kalm74_operand_role=1\n"
 s=once(s,a,hook+a)
 a="   if(air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context))then\n    write(*,*)'KALM74_CLEAR_BASE"
 s=once(s,a,"   kalm74_operand_role=0\n"+a)
 a='     call evaluate_solver(r,xp,candidate,candidate_probe,root_environment,topology,dry_branch,air_branch,transfer_geometry,transfer_query)\n'
 hook="     kalm74_operand_role=0\n     if(air_branch==1.and.r%seconds==1583.3826366637375d0.and.allocated(r%operational_wet_context).and.allocated(r%operational_ground_context))then\n      if(back==1.or.back==20)kalm74_operand_role=back+1\n     endif\n"
 s=once(s,a,hook+a+'     kalm74_operand_role=0\n')
 a='  y%status=B2_ENERGY_OK\n  if(present(numerical_probe))then\n'
 hook="""  if(kalm74_operand_role/=0.and.r%caloric_mode.and..not.bare)then
   write(*,*)'KALM74_OPERANDS_FRAME role numerical actual dry air raw decoded',kalm74_operand_role, &
    present(numerical_probe),r%operational_actual_ground_ports,dry_branch,air_branch,coordinate,x
   write(*,*)'KALM74_OPERANDS_RWU potential_cm_day actual_cm_day potential_mm actual_mm ed rootheat', &
    rr%potential_transpiration,root%actual_uptake_total,y%potential_transpiration_mm,y%transpiration_mm,ed,rootheat
   write(*,*)'KALM74_OPERANDS_ROOT_SINK',root%root_extraction_sink
   write(*,*)'KALM74_OPERANDS_ROOT_DONOR',r%root_donor_c
   write(*,*)'KALM74_OPERANDS_DRY f rd hd dryagg vd ec ec0 hc drygrad tdwet',f,rd,hd,dryagg,vd,ec,ec0,hc,dry_gradient,tdwet
   write(*,*)'KALM74_OPERANDS_NODE f hw hd hs ha vw vd vs va c_air airhc ea ew es',f,hw,hd,hs,ha,vw,vd,vs,va,c_air,air_hc,ea,ew,es
   write(*,*)'KALM74_OPERANDS_RESIDUAL',y%residual
   write(*,*)'KALM74_OPERANDS_ROOT_FLAGS callback config rooted',associated(r%operational_root_query), &
    allocated(r%root_configuration),r%root_request%rooted_nodes
  endif
"""
 s=once(s,a,hook+a)
 shared.write_text(s,newline='\n')
 rwu_name,rwu=add_rwu_observer(shared,b)

 def relocate(v):return str(v).replace(str(old),str(new)).replace(old.as_posix(),new.as_posix())
 commands=[]
 for name in [rwu_name,'mod_operational_b2_ground_callback.f90','mod_b2_shared_surface_energy.f90']:
  commands.append(next([relocate(v) for v in c] for c in b['commands'] if '-c'in c and Path(c[c.index('-c')+1]).name==name))
 response=new/'link_objects.rsp';response.write_text(relocate((old/'link_objects.rsp').read_text()))
 assert all(Path(l.strip('"')).parent.resolve()==(new/'gnu').resolve() for l in response.read_text().splitlines())
 exe=new/'gnu/trace.exe';commands.append([b['compiler'],'@'+str(response),'-o',str(exe)])
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 for cmd in commands:
  cp=subprocess.run(cmd,cwd=new/'gnu',env=env,capture_output=True,timeout=300)
  with(new/'compile.txt').open('ab') as log:log.write(cp.stdout+cp.stderr)
  if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
 objects={p.name:sha(p) for p in (new/'gnu').glob('*.o')};changed={'mod_operational_b2_ground_callback.o','mod_b2_shared_surface_energy.o',next(Path(c[c.index('-o')+1]).name for c in b['commands'] if '-c'in c and Path(c[c.index('-c')+1]).name==rwu_name)}
 assert len(objects)==273
 assert all(sha(old/'gnu'/n)==v for n,v in objects.items() if n not in changed)
 case=W/'operational-b2-native-grouped-pond-sat-six-controls/kalmthout_3912_3140/ON';out=R/'ON';out.mkdir()
 m=json.loads((case/'input_manifest.json').read_text());master=json.loads((case/'MASTER_CASE_MANIFEST.json').read_text());inputs=dict(m['input_sha256']);inputs.update({'operational_b2_'+n:master['files'][n] for n in ['case.in','forcing.in','phase.in']})
 for n,h in inputs.items():assert sha(case/n)==h;shutil.copyfile(case/n,out/n)
 env['SWAP_OPERATIONAL_B2']='1';env['SWAP_OPERATIONAL_FAILURE_TRACE']='0';start=time.monotonic()
 with(out/'stdout.txt').open('wb') as stdout,(out/'stderr.txt').open('wb') as stderr:
  cp=subprocess.run([str(exe)],cwd=out,env=env,stdout=stdout,stderr=stderr,timeout=240)
 r={'scope':'FROZEN74A8_EXISTING_RWU_BRANCH_NO_EXTRA_QUERY_NO_PHYSICS_CHANGE','base_source_ref':b['source_ref'],'base_exe_sha256':b['executable_sha256'],'exe_sha256':sha(exe),'base_build_sha256':sha(old/'BUILD_OPERATIONAL.json'),'script_sha256':sha(__file__),'compiled_overrides':{p.name:sha(p) for p in [callback,shared,rwu]},'only_changed_objects':sorted(changed),'all_other_objects_byteexact':len(objects)-3,'returncode':cp.returncode,'seconds':time.monotonic()-start,'inputs_sha256':inputs,'inputs_unchanged':all(sha(out/n)==h for n,h in inputs.items()),'accepted_prefix_byteexact':{n:sha(case/n)==sha(out/n) for n in ['operational_b2_boundary.csv','operational_b2_daily.csv']}}
 (R/'RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');assert all(r['accepted_prefix_byteexact'].values());print(json.dumps(r,indent=2))
if __name__=='__main__':main()
