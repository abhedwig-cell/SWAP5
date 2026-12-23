"""Exact caller-local native transfer memoization on an owned Shared copy.

Apply after shared_probe/quasi-Newton and before profile. The native transfer
owner and cache provider are unchanged. No cache survives a recursive trial.
"""
from pathlib import Path
import re

def once(s,old,new):
 if s.count(old)!=1:raise ValueError(('transfer query integration',old[:100],s.count(old)))
 return s.replace(old,new,1)

def patch_shared(path):
 p=Path(path);s=p.read_text()
 s=once(s,'module mod_b2_shared_surface_energy\n',
  'module mod_b2_shared_surface_energy\n use mod_operational_b2_transfer_cache\n')
 s=once(s,' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE=590\n',
  ''' type::operational_transfer_query_t
  type(operational_transfer_cache_t)::cache
  logical::constructed=.false.
 end type
 integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE=590
''')
 # Optional private workspace: all other reduced/reference callers keep their
 # exact old direct-native path. Each recursive solver owns a fresh instance.
 for name in ['evaluate','evaluate_solver','evaluate_native_impl']:
  m=re.search(r'^ subroutine '+name+r'\(([^\n]*)\)\n',s,re.M)
  if not m:raise ValueError(name)
  header=m.group(0)
  s=once(s,header,header[:-2]+',transfer_query)\n  type(operational_transfer_query_t),optional,intent(inout)::transfer_query\n')
 # These three wrappers/implementations are the only callers forwarding the
 # optional workspace; an absent optional argument stays absent (Fortran).
 s=re.sub(r'(^  +call evaluate_native_impl\([^\n]*)(\)\n)',r'\1,transfer_query=transfer_query\2',s,flags=re.M)
 s=once(s,'  integer::root_status,saturation_status,j\n',
  '  integer::root_status,saturation_status,j\n  integer::transfer_constructor_status\n  logical::transfer_answered\n')
 start=s.index(' recursive subroutine trial_b2_shared_surface(')
 end=s.index('\n end subroutine',start)
 trial=s[start:end]
 trial=once(trial,'  type(b2_surface_request_t)::full_phase_request\n',
  '  type(b2_surface_request_t)::full_phase_request\n  type(operational_transfer_query_t)::transfer_query\n')
 # Match individual calls, including two FD calls on a semicolon line.
 trial=re.sub(r'(call evaluate(?:_solver)?\([^()\n]*)(\))',r'\1,transfer_query\2',trial)
 s=s[:start]+trial+s[end:]
 call='   call trial_b2_atmospheric_transfer(r%transfer_parameters,r%air_c,r%air_q,x(4),x(5)/1000,y%transfer,transfer_geometry)\n'
 s=once(s,call,'''   ! EXACT_TRANSFER_QUERY_STAGE_BEGIN
   transfer_answered=.false.
   if(present(transfer_query))then
    if(r%operational_constitutive_probes.and.allocated(r%operational_ground_context))then
     if(.not.transfer_query%constructed)then
      ! Lazy construction at the ORIGINAL native callsite preserves preceding
      ! gate ordering. Constructor status NEVER substitutes for this query.
      call construct_operational_transfer_cache(r%transfer_parameters,r%air_c,r%air_q, &
       transfer_query%cache,transfer_constructor_status,transfer_geometry)
      transfer_query%constructed=.true.
     endif
     call query_operational_transfer_cache(transfer_query%cache,x(4),x(5)/1000,y%transfer)
     transfer_answered=.true.
    endif
   endif
   if(.not.transfer_answered)then
'''+call+'''   endif
   ! EXACT_TRANSFER_QUERY_STAGE_END
''')
 p.write_text(s,newline='\n')
