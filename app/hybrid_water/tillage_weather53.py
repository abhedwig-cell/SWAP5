"""Original hourly root-stress carry composed before the unchanged tillage envelope.

This owner preserves two original saved factors. It computes no uptake law,
root growth, tillage event or new physical store.
"""
import hashlib,math,struct
from pathlib import Path
MODULE='hybrid_tillage_weather_root53'
MAGIC=b'S5TLP053'
SIZE=108
POLICY='original-tillage-detailed-weather-root-stress-carry-v1'

def selection(directory,selectors=None):
 from experimental_project import switches
 text=(Path(directory)/'swap.swp').read_text(encoding='cp1252')
 s=switches(text) if selectors is None else selectors
 if s.get('SWTILL',0)!=1 or s.get('SWMETDETAIL',0)!=1:return None
 for key,value in dict(SWMACRO=0,SWSOLU=0,SWETR=0,SWRAIN=0,SWDIVIDE=1,SWBBCFILE=0,SWBOTB=6).items():
  if s.get(key)!=value:raise ValueError('Unqualified hourly tillage composition: '+key)
 return dict(weather=1,rain=0,heat=s['SWHEA'],temperature=s['SWCALT'],bottom=6)

def enabled(project):
 return bool(project.input_directory and not project.macro and project.original_output and selection(project.input_directory) is not None)

def domain(project):
 q=selection(project.input_directory)
 if q is None:raise ValueError('Foreign hourly tillage root domain')
 return [53,project.nodes,q['weather'],q['rain'],q['heat'],q['temperature'],0,q['bottom']]

def metadata(project):
 if not enabled(project):return None
 return dict(policy=POLICY,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),domain=domain(project),bytes=SIZE,native_codec=MAGIC.decode(),placement='before unchanged active tillage envelope',fields=['MOD_re_global.alpwetnoddrz','MOD_re_global.alpdrynodrtz'],ownership='Original saved root stress; no new physical store')

def validate_candidate(raw,receipt,project):
 if not enabled(project):return
 from active_tillage43 import envelope
 total=envelope(raw,project)['bytes'];prefix=raw[:-total]
 if len(prefix)<SIZE+48 or prefix[:8]!=MAGIC:raise ValueError('Foreign hourly tillage native prefix')
 first,second=struct.unpack_from('<8i',prefix,len(prefix)-SIZE),struct.unpack_from('<8i',prefix,len(prefix)-SIZE+32)
 if list(first)!=domain(project) or first!=second:raise ValueError('Foreign hourly tillage root domain')
 clock,wet,dry,wet_copy,dry_copy,size=struct.unpack_from('<5di',prefix,len(prefix)-44)
 if (size!=SIZE or not all(map(math.isfinite,(clock,wet,dry))) or clock!=project.start_clock+receipt.get('day',-1) or not 0<=wet<=1 or not 0<=dry<=1 or (wet,dry)!=(wet_copy,dry_copy) or [wet,dry]!=receipt.get('weather_root_memory')):
  raise ValueError('Hourly tillage root carry differs from accepted receipt')

def source(project):
    values = ','.join(map(str, domain(project)))
    return f'''module {MODULE}
use ieee_arithmetic,only:ieee_is_finite
implicit none
private
public::weather_root_checkpoint,weather_root_apply,weather_root_witness
logical,save::pending=.false.
real(8),save::saved(2)=0d0,saved_clock=0d0
contains
subroutine weather_root_checkpoint(unit,restoring)
use variables,only:t1900
use MOD_re_global,only:alpwetnoddrz,alpdrynodrtz
integer,intent(in)::unit
logical,intent(in)::restoring
integer::header(8),copy(8),trailer,ios
real(8)::clock,values(2),witness(2)
if(restoring)then
 read(unit,iostat=ios)header,copy,clock,values,witness,trailer
 if(ios/=0)error stop 'Incomplete hourly root stress carry'
else
 header=[{values}];copy=header;clock=t1900
 values=[alpwetnoddrz,alpdrynodrtz];witness=values;trailer={SIZE}
end if
if(any(header/=[{values}]).or.any(header/=copy).or.trailer/={SIZE}) &
 error stop 'Foreign hourly root stress domain'
if(.not.ieee_is_finite(clock).or.clock/=t1900)error stop 'Foreign hourly root stress clock'
if(.not.all(ieee_is_finite(values)).or.any(values<0d0).or.any(values>1d0).or.any(values/=witness)) &
 error stop 'Invalid hourly root stress values'
if(restoring)then
 saved=values;saved_clock=clock;pending=.true.
else
 write(unit)header,copy,clock,values,witness,trailer
end if
end subroutine
subroutine weather_root_apply()
use variables,only:t1900
use MOD_re_global,only:alpwetnoddrz,alpdrynodrtz
if(.not.pending)return
if(t1900/=saved_clock)error stop 'Stale hourly root stress restoration'
alpwetnoddrz=saved(1);alpdrynodrtz=saved(2);pending=.false.
end subroutine
subroutine weather_root_witness()
use variables,only:t1900
use MOD_re_global,only:alpwetnoddrz,alpdrynodrtz
write(*,'(a,3(1x,es25.17e3))') 'HYBRID_WEATHER_ROOT_MEMORY',t1900,alpwetnoddrz,alpdrynodrtz
end subroutine
end module
'''

def apply_build(output,project,patched):
 if not enabled(project):return patched
 (output/(MODULE+'.f90')).write_text(source(project),encoding='cp1252')
 path=output/'macropore.f90';text=path.read_text(encoding='cp1252');begin=text.index('    subroutine hybrid_macro_checkpoint(');end=text.index('    end subroutine hybrid_macro_checkpoint',begin);body=text[begin:end]
 old='      use MOD_grid, only: numnod';assert body.count(old)==1;body=body.replace(old,'      use '+MODULE+',only:weather_root_checkpoint\n'+old,1)
 for token in ['.true.','.false.']:
  old='        call tillage_checkpoint(unit,'+token+')';assert body.count(old)==1;body=body.replace(old,'        call weather_root_checkpoint(unit,'+token+')\n'+old,1)
 path.write_text(text[:begin]+body+text[end:],encoding='cp1252')
 path=output/'swap.f90';text=path.read_text(encoding='cp1252');old='use hybrid_day_window, only:';assert text.count(old)==1;text=text.replace(old,'use '+MODULE+',only:weather_root_apply\n'+old,1)
 old='         call hybrid_apply_wofost(fl_cropemergence)';assert text.count(old)==1;text=text.replace(old,old+'\n         call weather_root_apply()',1);path.write_text(text,encoding='cp1252')
 path=output/'swap_main.f90';text=path.read_text(encoding='cp1252');old='use MOD_grid, only: numnod';assert text.count(old)==1;text=text.replace(old,'use '+MODULE+',only:weather_root_apply,weather_root_witness\n'+old,1)
 old='   call hybrid_original_output_initial_emit()';assert text.count(old)==1;text=text.replace(old,'   call weather_root_apply()\n'+old,1)
 lines=text.splitlines(keepends=True);assert sum("'HYBRID_HYDRAULIC'" in v for v in lines)==2
 path.write_text(''.join(v+('   call weather_root_witness()\n' if "'HYBRID_HYDRAULIC'" in v else '') for v in lines),encoding='cp1252')
 return [MODULE,*patched]
