"""Read-only literal original28 grown-prefix rejection input/cache diagnostics."""
import sys
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_diagnostic as d
LABEL='src/process/macropore/mod_macropore_arrival_source.f90'
LOCATION='src/runtime/mod_macropore_arrival_location.f90'
def location():
    text=(REPO/LOCATION).read_text(encoding='utf-8')
    for marker,name in [('      used=used+s%work_used;report%work_used=used','SOURCE'),
        ('        used=used+context_report%work_used;report%work_used=used','PREPARE'),
        ('          used=used+context_report%work_used;report%work_used=used','COMPLETE')]:
        assert marker in text
        # Match complete lines, so preparation and completion indentation
        # identify different calls without a substring replacement collision.
        lines=[]
        for line in text.splitlines():
            lines.append(line)
            if line==marker or (name=='SOURCE' and line.strip()==marker.strip()):
                if name=='SOURCE':lines.append("      write(0,*)'ARRIVAL28_LOCATION_SOURCE ',day,used,limit,s%work_used,s%valid,s%status,s%stage")
                else:lines.append("      write(0,*)'ARRIVAL28_LOCATION_"+name+" ',day,used,limit,context_report%work_used,context_report%valid,context_report%status")
        text='\n'.join(lines)+'\n'
    return text
def shadow():
    text=(REPO/LABEL).read_text(encoding='utf-8')
    a=text.index('  subroutine evaluate_grown_arrival_front_source(')
    z=text.index('  subroutine ',a+15)
    head,body,tail=text[:a],text[a:z],text[z:]
    marker="      result%stage='grown-prefix-contract'";assert body.count(marker)==1
    body=body.replace(marker,marker+"\n      write(0,*)'ARRIVAL28_PREFIX ',node,begin,end_day,result%work_used,limit,count,first,last,present(context)")
    marker='      if(h%frames(last)%theta_end>=config%theta_s(node).or.new_wet<oldwet.or.new_wet>height)return';assert body.count(marker)==1
    body=body.replace(marker,"      write(0,*)'ARRIVAL28_INPUT ',h%frames(last)%theta_end,config%theta_s(node),new_wet,oldwet,height, &\n        accepted%water_domain_cp(1,node),C*oldwet/height\n"+marker)
    marker='      if(.not.ok.or.clock_min<=0)return';assert body.count(marker)==1
    body=body.replace(marker,"      write(0,*)'ARRIVAL28_CLOCK ',ok,clock_min,deriv_lower,deriv_upper,curvature,result%work_used\n"+marker)
    marker='      result%work_used=result%work_used+prefix_value%work_used';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n      write(0,*)'ARRIVAL28_CACHE ',prefix_value%valid,prefix_value%work_used,result%work_used, &\n        prefix_value%value,prefix_value%error_allowance")
    body=body.replace('prefix_value%value,prefix_value%error_allowance','prefix_value%value,prefix_value%error_allowance,prefix_value%status')
    text=head+body+tail
    for call,label in [('prepare_birth_reference_plan','BIRTH'),('prepare_birth_derivative_plan','SLOPE')]:
        marker='    call '+call+'(local,report,limit)';assert text.count(marker)==2
        text=text.replace(marker,marker+"\n    write(0,*)'ARRIVAL28_PLAN_"+label+" ',report%work_used,report%valid,report%status,limit")
    return text
if __name__=='__main__':
    root=PREVIOUS.parent;d.CACHE=root/'clock-prefix-runtime';d.ORIGINAL=root/'clock-prefix-runtime-trajectory'
    d.RAW=root/'arrival28-diagnostic';d.RAW.mkdir(exist_ok=True);d.STEP=28;d.TRACE_PROVIDER=True
    d.GROW=LABEL;d.growing=shadow;d.EXTRA_SHADOWS={LOCATION:location};d.run(sys.argv[1])
