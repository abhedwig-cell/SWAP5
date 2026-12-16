"""Capture the first original residual request, then stop before Newton/commit."""
import argparse,json,shutil,struct
from pathlib import Path
from run import FC,command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--initialization',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);p.add_argument('--fixed-crop-proposal',action='store_true');p.add_argument('--fixed-crop-history',action='store_true');p.add_argument('--thermal-water-probe',action='store_true');a=p.parse_args();assert not a.fixed_crop_history or a.fixed_crop_proposal;d=json.loads(a.initialization.read_text());assert d['complete'];assert sha(FC)==d['compiler_sha256']
 build=a.build_dir.resolve();out=a.result_dir.resolve();build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 args=d['compile'][-1]['argv'];original=Path(next(x['fresh_original_source'] for x in d['objects'] if 'fresh_original_source' in x)).parent;objects=original.parent/'swap-obj';tt=original.parent/'ttutil-obj';flags=args[1:args.index('-c')];flags=[f for f in flags if not f.startswith('-J')]+['-J'+str(build)]
 result=dict(scope='Original first prepared soil-water residual request, not an accepted model step or FMR state. IO-only hooks stop before first Newton direction.',initialization_authority_sha256=sha(a.initialization),compile=[],dynamic_newton_solves=0,accepted_steps=0,complete=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 original_main=Path(d['compile'][-1]['argv'][d['compile'][-1]['argv'].index('-c')+1]);assert sha(original_main)==d['source_sha256'];body=original_main.read_text(encoding='cp1252');assert body.count('   call dump_initialization()\n   stop 0')==1;body=body.replace('   call dump_initialization()\n   stop 0','   call dump_initialization()',1);main=build/'swap_main.f90';main.write_text(body,encoding='cp1252')
 header="""subroutine dump_original_request(n,source,sink,F)
 use,intrinsic::iso_fortran_env,only:int64
 use MOD_top,only:ftoph,hsurf
 use MOD_drain,only:qdra,nrlevs
 use MOD_irrigation,only:qssdi,nird
 use MOD_meteo,only:nraidt
 use MOD_snow,only:melt
 use Variables,only:t1900,dt,qtop,qbot,hbot,deepgw,rimlay,swbotb,swbotb3impl,swbotb3resvert, &
   swkimpl,swkmean,qrot,runon,epd,reva,pond,pondm1,shape_3,hdrain
 implicit none
 integer,intent(in)::n
 real(8),intent(in)::source(n),sink(n),F(n)
 integer::u
 open(newunit=u,file='first-request.bin',access='stream',form='unformatted',status='new',action='write')
 write(u)[int(n,int64),int(nrlevs,int64),int(swbotb,int64),int(swbotb3impl,int64), &
   int(swbotb3resvert,int64),merge(1_int64,0_int64,ftoph),int(swkimpl,int64),int(swkmean,int64)]
 write(u)[t1900,dt,qtop,hsurf,qbot,hbot,deepgw,rimlay,nraidt,nird,melt,runon,epd,reva,pond,pondm1,shape_3,hdrain]
 write(u)qrot(1:n),qdra(1:nrlevs,1:n),qssdi(1:n),source,sink,F
 close(u)
 call dump_original_root_context(n)
 call dump_original_surface_result()
 write(*,*)'ORIGINAL_FIRST_REQUEST_NO_NEWTON_OR_COMMIT ',t1900,dt,n,nrlevs
 stop 0
end subroutine

subroutine dump_original_root_context(n)
 use,intrinsic::iso_fortran_env,only:int64
 use MOD_grid,only:botcom
 use MOD_swap_base,only:swfrost
 use MOD_meteo,only:ptra
 use plant_interface,only:sw_drought,sw_oxygen,noddrz,hlim3l,hlim3h,hlim4,rd,fl_cropemergence
 use MOD_cropdevelopment,only:adcrh,adcrl,hlim1,hlim2u,hlim2l,sw_oxygentype,sw_salinity, &
   sw_compensate,sw_stressor,alphacrit,dcritrtz,cumdens_top
 implicit none
 integer,intent(in)::n
 integer::u
 open(newunit=u,file='root-context.bin',access='stream',form='unformatted',status='new',action='write')
 write(u)[int(n,int64),int(noddrz,int64),int(botcom(1),int64),int(sw_drought,int64),int(sw_oxygen,int64), &
   int(sw_oxygentype,int64),int(sw_salinity,int64),int(sw_compensate,int64),int(sw_stressor,int64), &
   int(swfrost,int64),merge(1_int64,0_int64,fl_cropemergence),1_int64]
 write(u)[ptra,rd,hlim3l,hlim3h,hlim4,adcrl,adcrh,hlim1,hlim2u,hlim2l,alphacrit,dcritrtz]
 write(u)cumdens_top(1:noddrz+1)
 close(u)
end subroutine

subroutine dump_original_rain_context(n,begin,finish,ends,rates)
 use,intrinsic::iso_fortran_env,only:int64
 implicit none
 integer,intent(in)::n
 real(8),intent(in)::begin,finish,ends(n),rates(n)
 integer::u
 open(newunit=u,file='rain-context.bin',access='stream',form='unformatted',status='new',action='write')
 write(u)int(n,int64),begin,finish,ends,rates
 close(u)
end subroutine

subroutine dump_original_demand_context(header,values)
 use,intrinsic::iso_fortran_env,only:int64
 implicit none
 integer,intent(in)::header(8)
 real(8),intent(in)::values(21)
 integer::u
 open(newunit=u,file='demand-context.bin',access='stream',form='unformatted',status='replace',action='write')
 write(u)int(header,int64),values
 close(u)
end subroutine

subroutine dump_original_surface_result()
 use Variables,only:spev,saev,ldwet
 use MOD_meteo,only:empreva,aintcdt,nraidt,ptra,wfrac
 use plant_interface,only:crsflx_in,crsflx_out,sicact,dt_interc_event
 implicit none
 integer::u
 open(newunit=u,file='surface-result.bin',access='stream',form='unformatted',status='new',action='write')
 write(u)[spev,saev,ldwet,empreva,aintcdt,nraidt,ptra,wfrac,crsflx_in,crsflx_out,sicact,dt_interc_event]
 close(u)
end subroutine
"""
 # One independent fixed-crop proposal after all original first-request
 # observations. No soil solve or accepted model day is advanced.
 if a.fixed_crop_proposal:
  result['scope']='Original first prepared soil-water request plus opt-in original fixed-crop day proposal from the first prepared weather; no soil Newton or accepted model day.'
  header=header.replace(' call dump_original_surface_result()\n',' call dump_original_surface_result()\n call dump_original_fixed_crop_proposal()\n',1)
 header+='''
subroutine dump_original_fixed_crop_proposal()
 use,intrinsic::iso_fortran_env,only:int64
 use MOD_cropdevelopment,only:cropdevelopment,cumdens_top,rdm
 use MOD_fixed,only:idev,lcc,tbase
 use atmosphere_interface,only:tav
 use plant_interface,only:dvs,lai,cf,siccap,rd,noddrz,tsum
 implicit none
 integer::u,j,v
 call cropdevelopment(3)
 open(newunit=u,file='fixed-crop-proposal.bin',access='stream',form='unformatted',status='new',action='write')
 write(u)[int(noddrz,int64),int(idev,int64),int(lcc,int64)]
 write(u)[dvs,lai,cf,siccap,rd,rdm,tbase,tav,tsum]
 write(u)cumdens_top(1:noddrz+1)
 close(u)
 ! IDEV1 physical day recurrence only. First prepared air temperature remains
 ! held; no weather/soil trajectory or diagnostic TSUM equivalence is claimed.
 open(newunit=v,file='fixed-crop-history.bin',access='stream',form='unformatted',status='new',action='write')
 do j=2,232
  call cropdevelopment(3)
  if(j==65.or.j==66.or.j==232)then
   write(v)[int(j,int64),int(noddrz,int64)]
   write(v)[dvs,lai,cf,siccap,rd],cumdens_top(1:noddrz+1)
  endif
 enddo
 close(v)
end subroutine
'''
 if not a.fixed_crop_history:
  begin=header.index(' ! IDEV1 physical day recurrence only.');end=header.index(' close(v)\n',begin)+len(' close(v)\n');header=header[:begin]+header[end:]
 else:result['scope']='Original first prepared soil-water request plus isolated IDEV1 physical recurrence at held first weather through completed days65/66/232; no accepted soil/day or weather-period claim.'
 result['fixed_crop_proposal_role']='One original cropdevelopment(3) component proposal from prepared initial fixed-crop state and first weather; no soil Newton, accepted hydrological step or accepted model day.'
 if a.thermal_water_probe:
  assert not a.fixed_crop_proposal,'Keep independent component roles separate'
  result['scope']='Original first prepared soil-water request plus opt-in isolated temperature dependency component probe; no soil Newton, heat integration or accepted model day.'
  header=header.replace(' call dump_original_surface_result()\n',' call dump_original_surface_result()\n call dump_thermal_water_dependency(n)\n',1)
  header+='''
subroutine dump_thermal_water_dependency(n)
 use,intrinsic::iso_fortran_env,only:int64
 use MOD_MvG,only:watcon,moiscap,hconduc,iHWCKmodel,swsophy
 use MOD_SoilTemperature,only:tsoil
 use MOD_rootextraction,only:RootExtraction
 use MOD_grid,only:layer
 use MOD_swap_base,only:swfrost,swcalt
 use plant_interface,only:sw_oxygen,sw_drought
 use Variables,only:h,qrot
 implicit none
 integer,intent(in)::n
 integer::i,j,u
 real(8)::saved_t(size(tsoil)),saved_q(size(qrot)),values(n,4,3),theta
 real(8),parameter::temperatures(3)=[0.0d0,10.0d0,30.0d0]
 saved_t=tsoil;saved_q=qrot
 if(swfrost/=0.or.sw_oxygen/=0.or.sw_drought/=1.or.swcalt/=2)stop 81
 if(any(iHWCKmodel(layer(1:n))/=1).or.swsophy/=0)stop 82
 do j=1,3
  tsoil=temperatures(j)
  call RootExtraction(2)
  do i=1,n
   theta=watcon(i,h(i))
   values(i,:,j)=[theta,moiscap(i,h(i)),hconduc(i,h(i),theta,1.0d0),qrot(i)]
  end do
 end do
 tsoil=saved_t;qrot=saved_q
 if(any(transfer(values(:,:,1),[0_int64],n*4)/=transfer(values(:,:,2),[0_int64],n*4)))stop 83
 if(any(transfer(values(:,:,1),[0_int64],n*4)/=transfer(values(:,:,3),[0_int64],n*4)))stop 84
 open(newunit=u,file='thermal-water-probe.bin',access='stream',form='unformatted',status='new',action='write')
 write(u)[int(n,int64),int(swfrost,int64),int(sw_oxygen,int64),int(sw_drought,int64),int(swcalt,int64),int(swsophy,int64)]
 write(u)int(iHWCKmodel(layer(1:n)),int64),temperatures,values
 close(u)
 write(*,*)'ORIGINAL_THERMAL_WATER_COMPONENT_EXACT ',n
end subroutine
'''
 helper=build/'request_export.f90';helper.write_text(header);headbody=(original/'headcalc.f90').read_text(encoding='cp1252');assert headbody.count('   call vector_F(1, hgrad)')==1;headbody=headbody.replace('   call vector_F(1, hgrad)','   call vector_F(1, hgrad)\n   call dump_original_request(numnod,source(1:numnod),sink(1:numnod),F(1:numnod))',1);head=build/'headcalc.f90';head.write_text(headbody,encoding='cp1252')
 meteo=build/'MOD_meteo.f90';body=(original/'MOD_meteo.f90').read_text(encoding='cp1252')
 marker='      ! store daily rainfall';assert body.count(marker)==1
 body=body.replace(marker,'      call dump_original_rain_context(rain_rec,tstart,tend,raintim(1:rain_rec),rainflx(1:rain_rec))\n'+marker,1)
 old='use plant_interface, only: fl_cropemergence, fco2tra, swcf, cf, vcover, dt_interc_event, crsflx_in, crsflx_out'
 assert body.count(old)==1
 body=body.replace(old,old+', siccap, sicact, lai, dvs, kdir, kdif, sw_inter',1)
 old='use variables,       only: swcfbs, cfbs';assert body.count(old)==1
 body=body.replace(old,old+', swredu, cofred, spev, saev, ldwet',1)
 marker='   end subroutine ETpot';assert body.count(marker)==1
 pos=body.index(marker);ret=body.rfind('      return',0,pos)
 hook='''      call dump_original_demand_context([swmetdetail,swetr,swdivide,swcfbs,swcf, &
        merge(1,0,fl_cropemergence),sw_inter,swredu], &
        [etr,cfbs,cfevappond,vcover,cf,fco2tra,peva,epond,ptra_dry,ptra_wet,eintc, &
         siccap,sicact,lai,dvs,kdir,kdif,cofred,spev,saev,ldwet])
'''
 body=body[:ret]+hook+body[ret:]
 meteo.write_text(body,encoding='cp1252')
 new=[]
 for src in (main,head,meteo,helper):
  obj=build/(src.stem+'.o');c=command([FC,*flags,'-c',src,'-o',obj],build);result['compile'].append(c);persist();assert c['returncode']==0,c;new.append(obj)
 linked=[]
 for x in d['objects']:
  assert sha(x['path'])==x['sha256'];p=Path(x['path'])
  if p.name.lower() not in ('headcalc.o','mod_meteo.o'):linked.append(p)
 assert sha(build/'mod_meteo.mod')==sha(objects/'mod_meteo.mod'),'IO-only rainfall hook must preserve public module bytes'
 exe=build/'capture.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*linked,*new,tt/'libttutil.a','-o',exe]));c=command([FC,'@'+str(rsp)],build);result['link']=c;persist();assert c['returncode']==0,c
 case=build/'case';shutil.copytree(original.parents[1]/'distribution/SWAP_4.3.1/cases/3.macroporeflow',case);c=command([exe,'./swap.swp'],case);result['request_preparation']=c;persist();assert c['returncode']==0 and 'ORIGINAL_FIRST_REQUEST_NO_NEWTON_OR_COMMIT' in c['stdout'],c
 assert sha(case/'initial-context.bin')==d['payload_sha256']
 for name in ('initial-context.bin','first-request.bin','root-context.bin','rain-context.bin','demand-context.bin','surface-result.bin')+ (('fixed-crop-proposal.bin',) if a.fixed_crop_proposal else ())+ (('fixed-crop-history.bin',) if a.fixed_crop_history else ())+ (('thermal-water-probe.bin',) if a.thermal_water_probe else ()):shutil.copyfile(case/name,out/name)
 if a.thermal_water_probe:
  data=(out/'thermal-water-probe.bin').read_bytes();ph=struct.unpack_from('<6q',data);n=ph[0];assert ph[1:]==(0,0,1,2,0)
  assert len(data)==48+8*n+24+3*4*n*8
  offset=48+8*n+24;block=4*n*8;assert data[offset:offset+block]==data[offset+block:offset+2*block]==data[offset+2*block:]
  result['thermal_water_probe']=dict(sha256=sha(out/'thermal-water-probe.bin'),nodes=n,temperatures_C=[0,10,30],
   quantities=['theta','moisture_capacity','hydraulic_conductivity','root_extraction'],all_nodes_all_temperatures_bit_exact=True,
   role='Component evaluation at identical initial prepared heads and selected source options, not a heat PDE solution or complete trajectory equivalence.')
 if a.fixed_crop_proposal:
  if a.fixed_crop_history:result['fixed_crop_history']=dict(sha256=sha(out/'fixed-crop-history.bin'),completed_days=[65,66,232],
    role='Isolated source IDEV1 physical recurrence from the original prepared state at held first weather. No accepted soil/day or thermal-sum/weather-period claim.')
  proposal=(out/'fixed-crop-proposal.bin').read_bytes();ph=struct.unpack_from('<3q',proposal);pv=struct.unpack_from('<9d',proposal,24)
  assert len(proposal)==96+8*(ph[0]+1)
  result['fixed_crop_proposal']=dict(sha256=sha(out/'fixed-crop-proposal.bin'),header=list(ph),values=list(pv),
    header_fields=['rooted_nodes','IDEV','LCC'],value_fields=['DVS','LAI','crop_factor','canopy_capacity_cm','root_depth_cm','maximum_root_depth_cm','temperature_base_diagnostic','first_weather_mean_temperature','temperature_sum_diagnostic'],
    source_temperature_base_role='IDEV1does not read TBASE from input or consume thermal sums for development; actual executable diagnostic retained, not a normative mode1physical input.')
 b=(out/'first-request.bin').read_bytes();h=struct.unpack_from('<8q',b);v=struct.unpack_from('<18d',b,64);assert len(b)==64+144+8*h[0]*(h[1]+5)
 root=(out/'root-context.bin').read_bytes();rh=struct.unpack_from('<12q',root);rv=struct.unpack_from('<12d',root,96)
 assert len(root)==192+8*(rh[1]+1)
 rain=(out/'rain-context.bin').read_bytes();rn,rs,re=struct.unpack_from('<qdd',rain)
 assert len(rain)==24+16*rn
 demand=(out/'demand-context.bin').read_bytes();dh=struct.unpack_from('<8q',demand);dv=struct.unpack_from('<21d',demand,64)
 assert len(demand)==232
 result.update(complete=True,header=list(h),scalars=list(v),payload_sha256=sha(out/'first-request.bin'),initial_state_exact=True,executable_sha256=sha(exe),
   root_context=dict(sha256=sha(out/'root-context.bin'),header=list(rh),scalars=list(rv),
     header_fields=['nodes','rooted_nodes','upper_layer_bottom','drought_method','oxygen_method','oxygen_type','salinity','compensation','stressor','frost','crop_emerged','format'],
     scalar_fields=['potential_transpiration','root_depth','hlim3l','hlim3h','hlim4','adcrl','adcrh','hlim1','hlim2u','hlim2l','alphacrit','dcritrtz'],
     cumulative_root_fraction_offset=192,cumulative_root_fraction_count=rh[1]+1),
   rain_context=dict(sha256=sha(out/'rain-context.bin'),events=rn,start=rs,end=re,endpoint_offset=24,rate_offset=24+8*rn),
   demand_context=dict(sha256=sha(out/'demand-context.bin'),header=list(dh),values=list(dv),
     header_fields=['met_detail','ET_reference','divide','soil_factor_enabled','crop_factor_mode','emerged','interception','evaporation_reduction'],
     value_fields=['ETref_mm_day','soil_factor','pond_factor','cover','crop_factor','CO2_factor','potential_soil_evap_cm_day','potential_pond_evap_cm_day','transpiration_dry_cm_day','transpiration_wet_cm_day','interception_evap_capacity_cm_day','canopy_capacity_cm','canopy_storage_cm','LAI','DVS','KDIR','KDIF','Boesten_coefficient','SPEV','SAEV','LDWET']),
   surface_result=dict(sha256=sha(out/'surface-result.bin'),value_fields=['SPEV','SAEV','LDWET','empirical_evaporation','interception_rate','net_rain','potential_transpiration','wet_fraction','canopy_in','canopy_out','canopy_storage','canopy_event_dt']))
 persist();print(json.dumps(dict(header=h,scalars=v,sha256=result['payload_sha256'],root=result['root_context'])),flush=True)
if __name__=='__main__':main()
