"""Reviewed native-controller observation points; DIRECT skips only the large try."""
from donor_sources import replace

def render_swap(s):
 s=s.replace('\r\n','\n')
 s=replace(s,'\n      fldtreduce = .TRUE.\n      do while(fldtreduce)','\n      call macro_replay_event(0)\n      fldtreduce = .TRUE.\n      do while(fldtreduce)')
 s=replace(s,'         if (.NOT.fldecdt) call SoilWater(2)','         call macro_replay_event(1)\n         if (.NOT.fldecdt) call SoilWater(2)\n         call macro_replay_event(2)')
 s=replace(s,'            if (swmacro == 1) call MacroStateVar(2)','            if (swmacro == 1) call MacroStateVar(2)\n            call macro_replay_event(3)')
 return replace(s,'      call SoilWater(3)','      call SoilWater(3)\n      call macro_replay_event(4)')
