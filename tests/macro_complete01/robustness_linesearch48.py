"""D3: one explicit numerical research choice; original physics/criteria unchanged.

STRICT_DESCENT never takes a trial that exhausted all original backtracking
slots without decreasing the complete actual merit. It returns through the
original failed-step controller. No additional trial or iteration is allowed.
NATIVE keeps the literal V44 globalisation. Neither choice is a fallback.
"""
from donor_sources import replace
def render_head(source):
 s=source.replace('\r\n','\n')
 # The local declarations are inserted before executable statements.
 s=replace(s,'   use, intrinsic :: iso_fortran_env, only: error_unit',
   '   use, intrinsic :: iso_fortran_env, only: error_unit')
 anchor='   implicit none'
 pos=s.lower().index(anchor)
 # Declarations immediately after implicit none, in this existing HeadCalc scope.
 s=s[:pos]+s[pos:].replace(anchor,anchor+'''
   character(32)::research_globalization48
   integer::research_env_status48
   logical::research_strict48
''',1)
 # Initialization before the first ordinary solver use; retain original ordering.
 anchor='   if(swmacro==1 .and. IDecMpRat/=0)then'
 s=replace(s,anchor,'''   research_globalization48='NATIVE'
   call get_environment_variable('SWAP_MACRO_GLOBALIZATION',research_globalization48,status=research_env_status48)
   if(research_env_status48==1)research_globalization48='NATIVE'
   if(trim(research_globalization48)/='NATIVE'.and.trim(research_globalization48)/='STRICT_DESCENT') &
      error stop 'Unknown explicit macro globalization research option'
   research_strict48=trim(research_globalization48)=='STRICT_DESCENT'
'''+anchor)
 s=replace(s,'      end do\n 1    continue', '''      end do
      if(swmacro==1.and.research_strict48.and.itry>MaxBackTr)exit
 1    continue''')
 return s
