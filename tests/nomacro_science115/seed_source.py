"""Conservative residual predictor as an uncommitted initial Newton guess only."""
from tests.nomacro_science71.git_bytes import H
from tests.nomacro_science115.finite_source import render as finite

def render(raw):
 body,parent=finite(raw);nl=b'\r\n' if b'\r\n' in raw else b'\n'
 def lines(s):return s.encode().replace(b'\n',nl)
 edits=[]
 def add(a,b):
  a,b=lines(a),lines(b);assert body.count(a)==1;edits.append((a,b))
 add('   use MOD_swap_base,      only: swmacro, i_instance\n','   use MOD_swap_base,      only: swmacro, i_instance, swhyst\n')
 add('   use MOD_grid,           only: numnod, z, dz, disnod\n','   use MOD_grid,           only: numnod, z, dz, disnod, layer\n')
 add('   use MOD_MvG,            only: watcon, hconduc, moiscap, dhconduc, cofgen\n','   use MOD_MvG,            only: watcon, hconduc, moiscap, dhconduc, cofgen, prhead, iHWCKmodel\n')
 add('   do numbit = 1, MaxIt1\n','   do numbit = 1, MaxIt1\n      if(numbit==1.and.swmacro==0.and.swkimpl==0.and.swhyst==0)call gardner_residual_seed115()\n')
 routine='''   subroutine gardner_residual_seed115()
      real(8)::predicted_water,predicted_head
      integer::node,changed
      changed=0
      do node=1,NN
         if(iHWCKmodel(layer(node))/=2)cycle
         if(theta(node)/=1.0000001*cofgen(1,node))cycle
         if(F(node)>=-CritDevBalCp)cycle
         predicted_water=theta(node)-dt*F(node)/(FrArMtrx(node)*dz(node))
         if(.not.ieee_is_finite(predicted_water))cycle
         if(predicted_water<=theta(node))cycle
         predicted_head=prhead(node,disnod(node),predicted_water,cofgen,h)
         if(.not.ieee_is_finite(predicted_head))cycle
         h(node)=predicted_head
         theta(node)=watcon(node,h(node))
         changed=changed+1
      enddo
      if(changed==0)return
      do node=2,NN
         hgrad(node)=(h(node-1)-h(node))/disnod(node)+1d0
      enddo
      call vector_F(2,hgrad)
      sumold=0.5d0*dot_product(F(1:NN),F(1:NN))
      write(*,'(a,i0,2(1x,es25.16e3))')'SCIENCE115_GARDNER_RESIDUAL_SEED ',changed,t1900,dt
   end subroutine gardner_residual_seed115

'''
 add('   subroutine alternative_solver()\n',routine+'   subroutine alternative_solver()\n')
 result=body
 for a,b in edits:assert result.count(a)==1;result=result.replace(a,b,1)
 inverse=result
 for a,b in reversed(edits):assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
 assert inverse==body
 return result,dict(original_sha256=H(raw),generated_sha256=H(result),parent_finite_inverse=parent,complete_two_layer_inverse_exact=True,seed_edits=[dict(before=a.decode('cp1252'),after=b.decode('cp1252')) for a,b in edits],numerical_policy='Original explicit nonmacro nonhysteretic Gardner floor with actual wetting residual beyond original cell criterion; explicit conservative residual predictor inverted by original prhead; original Newton and full convergence/mass acceptance still required',predicted_water_formula='theta-dt*F/(FrArMtrx*dz)',accepted_state_assigned=False,original_physical_equations_changed=False,budgets_or_limits_changed=False,production_default_selected=False)
