"""Evaluate the existing SATFLOW laws on attached saturated contact, without changing CALCGWL."""
from donor_sources import replace

def render_rate(source):
 a=source.index('      subroutine ABSORPTION');body=source[:a];tail=source[a:]
 body=replace(body,'      implicit NONE','''      implicit NONE
      integer::flow_top,flow_bottom,flow_kind
      real(8)::flow_level,flow_valid''')
 body=replace(body,'      call MPVOLUME (1)','''      call MPVOLUME (1)
      call macro_effective_flow_zone(1,flow_top,flow_bottom,flow_level,flow_kind,flow_valid)
      if(flow_valid/=1d0)error stop 'Inconsistent saturated contact selection' ''')
 assert body.count('ICpBtPerZon,ICpTpPerZon,PeGWL,')==2
 body=body.replace('ICpBtPerZon,ICpTpPerZon,PeGWL,','flow_bottom,flow_top,flow_level,')
 body=replace(body,'call SATFLOW(2,id,NumNod,ICpTpPerZon,GWlFlCpZo,','call SATFLOW(2,id,NumNod,flow_top,GWlFlCpZo,')
 end=tail.index('      subroutine RAPIDDRAIN');absorb=tail[:end]
 absorb=replace(absorb,'      implicit none','''      implicit none
      integer::flow_top,flow_bottom,flow_kind
      real(8)::flow_level,flow_valid''')
 absorb=replace(absorb,'      select case (itask)','''      call macro_effective_flow_zone(2,flow_top,flow_bottom,flow_level,flow_kind,flow_valid)
      if(flow_valid/=1d0)error stop 'Stale absorption contact selection'
      select case (itask)''')
 assert absorb.count('ic > ICpBtPerZon .OR. ic < ICpTpPerZon')==2
 absorb=absorb.replace('ic > ICpBtPerZon .OR. ic < ICpTpPerZon','ic > flow_bottom .OR. ic < flow_top')
 return body+absorb+tail[end:]

def render_top(source):
 source=replace(source,'public :: macro_top_lateral_gradient','''public :: macro_top_lateral_gradient,macro_top_pond_gradient''')
 source=replace(source,'   logical,save::macro_lat_ready=.false.','''   logical,save::macro_lat_ready=.false.
   real(8),save::macro_pond_dh=0d0,macro_pond_value=0d0''')
 needle='         macro_lat_q=QMpLatSs;macro_lat_h=h(1);macro_lat_t=t1900;macro_lat_dt=dt'
 source=replace(source,needle,'''         macro_pond_dh=p1*((2d0*h0max+lat_a-PndmxMp)*lat_den &
            -(1d0+p1)*(h0max-PndmxMp)*(h0max+lat_a))/lat_den**2
         macro_pond_value=pond
'''+needle)
 getter='''
      subroutine macro_top_pond_gradient(dp,pvalue,valid)
      use variables,only:h,t1900,dt
      implicit none
      real(8),intent(out)::dp,pvalue,valid
      dp=0d0;pvalue=macro_pond_value;valid=0d0
      if(.not.macro_lat_ready)return
      if(h(1)/=macro_lat_h.or.t1900/=macro_lat_t.or.dt/=macro_lat_dt)return
      dp=macro_pond_dh;valid=1d0
      end subroutine
'''
 return replace(source,'      end subroutine boundtop','      end subroutine boundtop\n'+getter)
