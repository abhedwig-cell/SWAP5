"""Original detailed-weather/pulsed root-stress carry composed before the unchanged tillage envelope.

This owner preserves two original saved factors. It computes no uptake law,
root growth, tillage event or new physical store.
"""
import hashlib,math,struct
from pathlib import Path
MODULE='hybrid_tillage_weather_root54'
MAGIC=b'S5TLP054'
SIZE=108
POLICY='original-tillage-weather-boundary-root-stress-carry54-v1'

def selection(directory,selectors=None):
 from experimental_project import switches,one
 directory=Path(directory);text=(directory/'swap.swp').read_text(encoding='cp1252')
 s=switches(text) if selectors is None else selectors
 if s.get('SWTILL',0)!=1:return None
 weather,rain=s.get('SWMETDETAIL',0),s.get('SWRAIN',0)
 if weather==0 and rain!=3:return None
 if weather not in (0,1) or weather==1 and rain!=0:raise ValueError('Unqualified detailed-weather/pulsed tillage forcing')
 for key,allowed in dict(SWMACRO={0},SWSOLU={0},SWETR={0,1},SWDIVIDE={0,1},SWDRA={0,1},SWBBCFILE={0,1},SWHEA={0,1},SWCALT={1,2}).items():
  if s.get(key) not in allowed:raise ValueError('Unqualified weather/boundary tillage composition: '+key)
 boundary=s
 if s['SWBBCFILE']==1:
  name=one(text,'BBCFIL',r"'[^']+'").strip("'")
  boundary=switches((directory/(name if name.lower().endswith('.bbc') else name+'.bbc')).read_text(encoding='cp1252'))
 bottom=boundary.get('SWBOTB')
 if bottom not in range(1,9):raise ValueError('Weather/boundary tillage requires original bottom1..8')
 if weather==1 and rain==0 and s['SWETR']==0 and s['SWDIVIDE']==1 and s['SWBBCFILE']==0 and bottom==6:return None
 return dict(weather=weather,rain=rain,heat=s['SWHEA'],temperature=s['SWCALT'],bbc=s['SWBBCFILE'],drainage=s['SWDRA'],evapotranspiration=s['SWETR'],division=s['SWDIVIDE'],bottom=bottom)

def enabled(project):
 return bool(project.input_directory and not project.macro and project.original_output and selection(project.input_directory) is not None)

def domain(project):
 q=selection(project.input_directory)
 if q is None:raise ValueError('Foreign weather/boundary tillage root domain')
 flags=q['bbc']+2*q['drainage']+4*q['evapotranspiration']+8*q['division']
 return [54,project.nodes,q['weather'],q['rain'],q['heat'],q['temperature'],flags,q['bottom']]


def metadata(project):
 if not enabled(project):return None
 return dict(policy=POLICY,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),domain=domain(project),bytes=SIZE,native_codec=MAGIC.decode(),context_selectors=selection(project.input_directory),context_flag_bits=dict(boundary_file=0,drainage=1,evapotranspiration=2,division=3),placement='before unchanged active tillage envelope',fields=['MOD_re_global.alpwetnoddrz','MOD_re_global.alpdrynodrtz'],ownership='Original saved root stress; no new physical store')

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
