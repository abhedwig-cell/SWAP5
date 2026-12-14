"""Original112 N34 caller plus original110 reader setup and extent refusal."""
from tests.nomacro_science112.driver_source import render as previous
from tests.nomacro_science110.driver_source import render as table_parent
from app.soil_energy24.render_original import transform

def render():
 body,parent=previous();_,old=table_parent(allocated_table=True);setup=next(r['new'] for r in old['changes'] if r['old']==' task=11\n');assert setup.count('energy22_try_temperature')==1;setup=setup.replace('energy22_try_temperature','energy24_try_temperature')
 pairs=[(' implicit none\n',' use mod_swap_base,only:swinco,fl_initialize,unit_swp,unit_err,swpfilnam\n implicit none\n',1),(' task=11\n',setup,1),(' use iso_c_binding,only:c_int8_t\n',' use iso_c_binding,only:c_int8_t,c_int64_t\n',1),(' integer::private_status\n',' integer::private_status,private_unit113\n integer(c_int64_t)::allocated_header113(13)\n',1),(' private_bad=private_now;private_bad(size(private_bad))='," open(newunit=private_unit113,file='INVALID_PRIVATE_IMPORT113.txt',status='new')\n private_bad=private_now;private_bad(size(private_bad))=",1),(" if(private_status/=3)error stop 'private107 corrupt payload accepted'\n"," if(private_status/=3)error stop 'private107 corrupt payload accepted'\n write(private_unit113,*)'payload',private_status\n",1),(" if(private_status/=2)error stop 'private107 foreign header accepted'\n",""" if(private_status/=2)error stop 'private107 foreign header accepted'
 write(private_unit113,*)'signature',private_status
 allocated_header113=transfer(private_now(:104),[0_c_int64_t],13)
 if(allocated_header113(4)/=34.or.allocated_header113(5)/=8.or.allocated_header113(6)/=34)error stop 'private113 actual allocated shape differs'
 private_bad=private_now;allocated_header113(5)=allocated_header113(5)+1
 private_bad(:104)=transfer(allocated_header113,[0_c_int8_t],104)
 call put_b1_private105(private_bad,private_status)
 if(private_status/=2)error stop 'private113 foreign allocated extent accepted'
 write(private_unit113,*)'allocated_extent',private_status
 close(private_unit113)
""",1)]
 out,inverse=transform(body,pairs,'Original real task1 SWINCO3 table setup before existing task11 and accepted N34 warm prefix, plus observable allocated-extent import refusal; all physical input and managed refusal/direct retry statements literal')
 inverse.update(parent_fixture=parent,original110_numeric_reader_setup_inverse=old,manufactured_shape_nodes=34,original_reader_case_unchanged=True,allocated_TSOILTB_expected_count=8,no_manual_private_allocation=True,invalid_private_import_controls_per_context=3,no_external_restore_between_managed_refusal_and_retry=True,old_compiled_caller_allocated_state_not_newly_claimed=True,not_a_field_period=True)
 return out,inverse
