"""Capture the first original residual request, then stop before Newton/commit."""
import argparse,json,shutil,struct
from pathlib import Path
from run import FC,command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--initialization',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args();d=json.loads(a.initialization.read_text());assert d['complete'];assert sha(FC)==d['compiler_sha256']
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
"""
 helper=build/'request_export.f90';helper.write_text(header);headbody=(original/'headcalc.f90').read_text(encoding='cp1252');assert headbody.count('   call vector_F(1, hgrad)')==1;headbody=headbody.replace('   call vector_F(1, hgrad)','   call vector_F(1, hgrad)\n   call dump_original_request(numnod,source(1:numnod),sink(1:numnod),F(1:numnod))',1);head=build/'headcalc.f90';head.write_text(headbody,encoding='cp1252')
 meteo=build/'MOD_meteo.f90';body=(original/'MOD_meteo.f90').read_text(encoding='cp1252')
 marker='      ! store daily rainfall';assert body.count(marker)==1
 body=body.replace(marker,'      call dump_original_rain_context(rain_rec,tstart,tend,raintim(1:rain_rec),rainflx(1:rain_rec))\n'+marker,1)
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
 for name in ('initial-context.bin','first-request.bin','root-context.bin','rain-context.bin'):shutil.copyfile(case/name,out/name)
 b=(out/'first-request.bin').read_bytes();h=struct.unpack_from('<8q',b);v=struct.unpack_from('<18d',b,64);assert len(b)==64+144+8*h[0]*(h[1]+5)
 root=(out/'root-context.bin').read_bytes();rh=struct.unpack_from('<12q',root);rv=struct.unpack_from('<12d',root,96)
 assert len(root)==192+8*(rh[1]+1)
 rain=(out/'rain-context.bin').read_bytes();rn,rs,re=struct.unpack_from('<qdd',rain)
 assert len(rain)==24+16*rn
 result.update(complete=True,header=list(h),scalars=list(v),payload_sha256=sha(out/'first-request.bin'),initial_state_exact=True,executable_sha256=sha(exe),
   root_context=dict(sha256=sha(out/'root-context.bin'),header=list(rh),scalars=list(rv),
     header_fields=['nodes','rooted_nodes','upper_layer_bottom','drought_method','oxygen_method','oxygen_type','salinity','compensation','stressor','frost','crop_emerged','format'],
     scalar_fields=['potential_transpiration','root_depth','hlim3l','hlim3h','hlim4','adcrl','adcrh','hlim1','hlim2u','hlim2l','alphacrit','dcritrtz'],
     cumulative_root_fraction_offset=192,cumulative_root_fraction_count=rh[1]+1),
   rain_context=dict(sha256=sha(out/'rain-context.bin'),events=rn,start=rs,end=re,endpoint_offset=24,rate_offset=24+8*rn))
 persist();print(json.dumps(dict(header=h,scalars=v,sha256=result['payload_sha256'],root=result['root_context'])),flush=True)
if __name__=='__main__':main()
