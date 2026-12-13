"""Manufactured34-node shape extension of the unchanged admitted107 caller."""
from tests.nomacro_science107.driver_source import render as old
from app.soil_energy24.render_original import transform

def render():
 body,parent=old();out,inverse=transform(body,[('swcalt=2;swmacro=0;numnod=3;numlay=1;layer=1','swcalt=2;swmacro=0;numnod=34;numlay=1;layer=1',1),(' z(1:3)=[-.5d0,-1.5d0,-2.5d0]',' do i=1,numnod\n  z(i)=.5d0-real(i,real64)\n enddo',1)],'Only manufactured active node count34 and uniform node centers; existing forcing, refusal, private observations and retry statements literal')
 inverse.update(parent_fixture=parent,manufactured_shape_nodes=34,not_an_original_field_period=True,full_static_private_arrays_preserved=True,dynamic_fAir_shape_selected=34,no_external_restore_between_managed_refusal_and_retry=True)
 return out,inverse
