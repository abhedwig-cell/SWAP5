"""Bounded external coefficient input/witness implementation; not yet dispatched.

Static input witnesses are compared, never restored into physical state.
The original external reader still owns scalar ranges and initialization.
"""
from pathlib import Path
import hashlib,json,math,re,struct

POLICY='original-external-affine-coefficients-exact-derivative-input-witness55-v1'
MAGIC=b'S5CF0055';TAG=b'S5CFX055';MODULE='hybrid_external_coefficient_inputs55'
FOOTER=struct.Struct('<8s20i64s64sddi')
ORIGINAL_MVG_SHA256='a27252d216da65ce20ed3a173ade5404a0f31241ac87349edadb3b3ff9d63390'
FIELDS=('wc_intercept','wc_slope','cap_intercept','cap_slope','con_intercept','con_slope')
H=lambda raw:hashlib.sha256(raw).hexdigest()

def number(token):
 if re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[dDeE][+-]?\d+)?',token) is None:raise ValueError('Nonliteral coefficient value')
 value=float(token.replace('d','e').replace('D','e'))
 if not math.isfinite(value):raise ValueError('Nonfinite external coefficient value')
 return value

def read_table(path):
 lines=[line.split('!',1)[0].strip() for line in path.read_text(encoding='cp1252').splitlines()]
 active=[line for line in lines if line and not line.startswith('*')]
 header='I '+' '.join(key.upper() for key in FIELDS)
 starts=[i for i,line in enumerate(active) if ' '.join(line.upper().split())==header]
 if len(starts)!=1:raise ValueError('External coefficient input requires one unambiguous six-array table')
 at=starts[0];scalars={}
 for line in active[:at]:
  match=re.fullmatch(r'([A-Za-z_]+)\s*=\s*(\S+)',line)
  if match is None or match[1].lower() in scalars:raise ValueError('Ambiguous external scalar input')
  scalars[match[1].lower()]=number(match[2])
 required={'ores','osat','alfa','npar','lexp','ksatfit','h_enpr'}
 if set(scalars)!=required:raise ValueError('External coefficient scalar schema differs from original bounded reader')
 rows=[]
 for line in active[at+1:]:
  values=line.split()
  if len(values)!=7 or re.fullmatch(r'\+?\d+',values[0]) is None or int(values[0])!=len(rows)+1:raise ValueError('Noncontiguous external coefficient table')
  rows.append([number(token) for token in values[1:]])
 if not rows:raise ValueError('Empty external coefficient table')
 return dict(scalars=scalars,rows=rows,bytes_sha256=H(path.read_bytes()))

def selection(directory,selectors=None,original_output=True):
 from experimental_project import switches,one,check_paths
 directory=Path(directory);text=(directory/'swap.swp').read_text(encoding='cp1252');s=switches(text) if selectors is None else selectors
 if s.get('SWSOPHY')!=-1:return None
 if original_output is False:raise ValueError('External coefficient composition requires original output')
 domain=dict(SWMACRO={0},SWTILL={0},SWSOLU={0},SWHYST={0},SWSNOW={0},SWFROST={0},SWHEA={0,1},SWCALT={1,2},SWKIMPL={0,1},SWKMEAN=set(range(1,7)),SWDRA={1},SWBBCFILE={1},SWMETDETAIL={0},SWRAIN={0,1,2},SWETR={0,1},SWDIVIDE={0,1},SWDISCRVERT={0},SWCFBS={0})
 if s.get('SWSOLU') in (1,2):domain['SWSOLU']={s['SWSOLU']}
 for key,allowed in domain.items():
  if s.get(key,0 if key=='SWTILL' else None) not in allowed:raise ValueError('Unqualified external coefficient composition: '+key)
 if s.get('SWBR',0)!=0 or s.get('SWCROPSNM',0)!=0:raise ValueError('Unqualified external coefficient aquifer/nutrient composition')
 name=one(text,'BBCFIL',r"'[^']+'").strip("'");boundary=switches((directory/(name if name.lower().endswith('.bbc') else name+'.bbc')).read_text(encoding='cp1252'))
 if boundary.get('SWBOTB') not in (1,6):raise ValueError('External coefficient first batch requires original bottom1/6')
 if s.get('SWSOLU') in (1,2):
  from coefficient57_process import descriptor
  process=descriptor(s,boundary,text)
  if process is None:
   from coefficient56_chemical import require_selection
   require_selection(s,boundary,text)
 if boundary['SWBOTB']==1 and (s['SWHEA'],s['SWCALT'])!=(1,2):raise ValueError('External coefficient groundwater requires existing numerical-temperature native owner')
 matches=re.findall(r'(?mi)^\s*TABNAMES\s*=\s*([^!\r\n]+)',text)
 if len(matches)!=1:raise ValueError('Missing/ambiguous external coefficient filenames')
 check_paths('TABNAMES = '+matches[0],'TABNAMES')
 tokens=re.findall(r"'([^']+)'",matches[0]);residue=re.sub(r"'[^']+'",'',matches[0])
 if not tokens or residue.strip(' ,\t'):raise ValueError('Invalid external coefficient filename array')
 tables=[read_table(directory/name) for name in tokens]
 if len({len(v['rows']) for v in tables})!=1:raise ValueError('Original external coefficient layers require the same row count')
 return dict(selectors=s,bottom=boundary['SWBOTB'],names=tokens,tables=tables,n_entries=len(tables[0]['rows']),layers=len(tables),policy=POLICY)

def binding(project):
 details=dict(inputs=list(project.input_inventory),policy=getattr(project,'soil_table_policy',POLICY),nodes=project.nodes)
 numerical=getattr(project,'water_polish_policy','strict-water-always-polish-v1')
 if numerical!='strict-water-always-polish-v1':details['water_polish_policy']=numerical
 return H(json.dumps(details,sort_keys=True,separators=(',',':')).encode())

def process_code(project):
 from coefficient57_process import selection as process_selection
 process=process_selection(project)
 if process is not None:return process['input_domain']
 return 56 if selection(project.input_directory)['selectors']['SWSOLU']==1 else 55


def domain(project):
 q=selection(project.input_directory);s=q['selectors']
 return [process_code(project),project.nodes,q['layers'],q['n_entries'],s['SWKIMPL'],s['SWKMEAN'],s['SWHEA'],s['SWCALT'],s['SWETR'],s['SWDIVIDE']]


def magic_for(project):
 from coefficient57_process import selection as process_selection
 process=process_selection(project)
 if process is not None:return process['native_codec'].encode()
 if selection(project.input_directory)['selectors']['SWSOLU']==1:
  from coefficient56_chemical import MAGIC as chemical_magic
  return chemical_magic
 return MAGIC


def tag_for(project):
 from coefficient57_process import selection as process_selection
 process=process_selection(project)
 if process is not None:return process['input_tag'].encode()
 if selection(project.input_directory)['selectors']['SWSOLU']==1:
  from coefficient56_chemical import TAG as chemical_tag
  return chemical_tag
 return TAG

def derivative_source(raw):
 assert H(raw)==ORIGINAL_MVG_SHA256
 start=raw.index(b'      real(8) function dhconduc ');end=raw.index(b'      end function dhconduc',start)
 old=raw[start:end];eol=b'\r\n' if b'\r\n' in old else b'\n';text=old.decode('cp1252').replace('\r\n','\n')
 decl='      integer              :: imod\n';newdecl='      integer              :: imod, i_entry\n';before='      if (swsophy == 0) then\n'
 after=before+'''         ! Exact derivative of the original external coefficient K(h).
         ! Keep its early return, including the original no-frost-multiplier branch.
         if (fl_use_tables) then
            relsat = (theta - wcr(node)) / wcsMINwcr(node)
            if (head < -1.0d14 .or. relsat > (1.0d0-1.0d-6)) then
               dhconduc = 0.0d0
            else
               if (head > -1.0d0) then
                  i_entry = min(n_entries, 1 + int(fact_100*dabs(head)))
               else
                  i_entry = min(n_entries, 101 + int(fact_100*log10(dabs(head))))
               end if
               if (head < 0.0d0) then
                  dhconduc = -con_slope(i_entry, layer(node))
               else
                  dhconduc = con_slope(i_entry, layer(node))
               end if
            end if
            return
         end if
'''
 assert text.count(decl)==text.count(before)==1
 new=text.replace(decl,newdecl,1).replace(before,after,1)
 assert new.replace(after,before,1).replace(newdecl,decl,1)==text
 updated=new.encode('cp1252').replace(b'\n',eol);result=raw[:start]+updated+raw[end:]
 assert result.replace(updated,old,1)==raw
 return result

def literal(value):return format(value,'.17e').replace('e','d')

def native_source(project):
 q=selection(project.input_directory);dims=domain(project);digest=binding(project)
 assignments='\n'.join(f'values({i}*table_words+1:{i+1}*table_words)=reshape({name},[table_words])' for i,name in enumerate(FIELDS))
 return f'''module {MODULE}
use iso_fortran_env,only:int64
use ieee_arithmetic,only:ieee_is_finite
use MOD_grid,only:numnod,numlay,layer
use MOD_MvG,only:swsophy,fl_use_tables,n_entries,cofgen,{','.join(FIELDS)}
use MOD_swap_base,only:swmacro,swsolu,swtill
implicit none
private
public::coefficient_capture_inputs,coefficient_checkpoint
integer,parameter::expected(10)=[{','.join(map(str,dims))}]
character(64),parameter::input_binding='{digest}'
integer(int64),allocatable,save::input_bits(:)
contains
subroutine coefficient_capture_inputs()
integer::table_words,words
real(8),allocatable::values(:)
integer(int64),allocatable::bits(:)
if(swmacro/=0.or.swsolu/={q['selectors']['SWSOLU']}.or.swtill/=0.or.swsophy/=0.or..not.fl_use_tables) &
 error stop 'Foreign external coefficient runtime domain'
if(numnod/={project.nodes}.or.numlay/={q['layers']}.or.n_entries/={q['n_entries']}) &
 error stop 'Foreign original external coefficient dimensions'
if(.not.allocated(wc_intercept).or..not.allocated(wc_slope).or. &
 .not.allocated(cap_intercept).or..not.allocated(cap_slope).or. &
 .not.allocated(con_intercept).or..not.allocated(con_slope)) &
 error stop 'Uninitialized original external coefficient arrays'
table_words=n_entries*numlay;words=6*table_words+12*numnod
allocate(values(words),bits(words))
{assignments}
values(6*table_words+1:words)=reshape(cofgen(1:12,1:numnod),[12*numnod])
if(.not.all(ieee_is_finite(values)))error stop 'Nonfinite original external coefficient inputs'
bits=transfer(values,bits,words)
if(allocated(input_bits))then
 if(size(input_bits)/=words)error stop 'Changed original external coefficient input shape'
 if(any(input_bits(1:6*table_words)/=bits(1:6*table_words))) &
  error stop 'Changed original external coefficient input'
 if(any(input_bits(6*table_words+1:)/=bits(6*table_words+1:))) &
  error stop 'Changed external coefficient scalar parameters'
else
 ! Capture the actual TTUTIL-initialized binary values before ANY restore.
 ! Decimal round-trip through another parser is deliberately not substituted.
 call move_alloc(bits,input_bits)
end if
end subroutine
subroutine coefficient_checkpoint(unit,restoring,clock)
integer,intent(in)::unit
logical,intent(in)::restoring
real(8),intent(in)::clock
character(8)::tag
character(64)::binding,mirror_binding
integer::header(10),mirror(10),bytes,ios
real(8)::stored_clock,mirror_clock
integer(int64),allocatable::bits(:),mirror_bits(:)
if(.not.allocated(input_bits))error stop 'External coefficient inputs not captured before native read'
call coefficient_capture_inputs()
if(restoring)then
 allocate(bits(size(input_bits)),mirror_bits(size(input_bits)))
 read(unit,iostat=ios)bits,mirror_bits
 if(ios/=0)error stop 'Incomplete external coefficient array witness'
 if(any(bits/=input_bits).or.any(mirror_bits/=input_bits)) &
  error stop 'Foreign original external coefficient array witness'
 read(unit,iostat=ios)tag,header,mirror,binding,mirror_binding,stored_clock,mirror_clock,bytes
 if(ios/=0)error stop 'Incomplete external coefficient input witness'
else
 tag='{tag_for(project).decode()}';header=expected;mirror=expected
 binding=input_binding;mirror_binding=input_binding
 stored_clock=clock;mirror_clock=clock;bytes={FOOTER.size}
end if
if(tag/='{tag_for(project).decode()}'.or.any(header/=expected).or.any(mirror/=expected).or. &
 binding/=input_binding.or.mirror_binding/=input_binding.or.bytes/={FOOTER.size}) &
 error stop 'Foreign external coefficient native input binding'
if(.not.ieee_is_finite(stored_clock).or..not.ieee_is_finite(mirror_clock).or. &
 stored_clock/=clock.or.mirror_clock/=clock)error stop 'Foreign external coefficient native clock'
if(.not.restoring)then
 write(unit)input_bits,input_bits
 write(unit)tag,header,mirror,binding,mirror_binding,stored_clock,mirror_clock,bytes
end if
end subroutine
end module
'''

def validate_candidate(raw,receipt,project):
 if not enabled(project):return
 if len(raw)<108+FOOTER.size+48 or raw[:8]!=magic_for(project):raise ValueError('Foreign external coefficient native codec')
 root=raw[-108:]
 first,second=struct.unpack_from('<8i',root,0),struct.unpack_from('<8i',root,32)
 clock,wet,dry,wet_copy,dry_copy,size=struct.unpack_from('<5di',root,64)
 if list(first)!=root_domain(project) or first!=second or size!=108 or not all(map(math.isfinite,(clock,wet,dry))) or clock!=project.start_clock+receipt['day'] or not 0<=wet<=1 or not 0<=dry<=1 or (wet,dry)!=(wet_copy,dry_copy) or [wet,dry]!=receipt.get('weather_root_memory'):raise ValueError('Foreign external coefficient saved root-stress carry')
 raw=raw[:-108]
 if len(raw)<FOOTER.size+48 or raw[:8]!=magic_for(project):raise ValueError('Foreign external coefficient native codec')
 values=FOOTER.unpack(raw[-FOOTER.size:]);tag,*rest=values
 if tag!=tag_for(project) or list(rest[:10])!=domain(project) or rest[:10]!=rest[10:20] or rest[20]!=binding(project).encode() or rest[21]!=rest[20] or rest[-1]!=FOOTER.size:raise ValueError('Foreign external coefficient native input binding')
 clock=project.start_clock+receipt['day']
 if rest[22]!=clock or rest[23]!=clock:raise ValueError('Foreign external coefficient native clock')
 q=selection(project.input_directory);words=6*q['n_entries']*q['layers']+12*project.nodes
 if len(raw)<48+FOOTER.size+16*words:raise ValueError('Incomplete external coefficient native arrays')
 arrays=raw[-FOOTER.size-16*words:-FOOTER.size]
 if arrays[:8*words]!=arrays[8*words:]:raise ValueError('Inconsistent external coefficient native array witness')
 if not all(map(math.isfinite,struct.unpack('<'+str(words)+'d',arrays[:8*words]))):raise ValueError('Nonfinite external coefficient native arrays')

def enabled(project):
 if not project.input_directory or project.macro:return False
 q=selection(project.input_directory,original_output=project.original_output)
 if q is None:return False
 from coefficient56_sorption_polish import POLICY as SORPTION_POLICY,require_project as require_sorption
 from coefficient57_stagnation_polish import POLICY as STAGNATION_POLICY,require_project as require_stagnation
 from coefficient58_cde_source import POLICY as CALENDAR_POLICY,selected as calendar_selected
 if project.soil_table_policy not in (POLICY,SORPTION_POLICY,STAGNATION_POLICY,CALENDAR_POLICY):raise ValueError('External coefficient input requires explicit corrected coefficient policy')
 if project.soil_table_policy==SORPTION_POLICY:require_sorption(project)
 if project.soil_table_policy==STAGNATION_POLICY:require_stagnation(project)
 if project.soil_table_policy==CALENDAR_POLICY:calendar_selected(project)
 if project.time_step_policy!='original-adaptive-day-seed-v1':raise ValueError('External coefficient composition requires original adaptive time policy')
 return True

def root_domain(project):
 q=selection(project.input_directory);s=q['selectors']
 return [process_code(project),project.nodes,q['layers'],q['n_entries'],s['SWKIMPL'],s['SWKMEAN'],s['SWHEA'],s['SWCALT']]

ROOT_MODULE='hybrid_external_coefficient_root55'

def root_source(project):
 # Reuse the actual unchanged original saved-factor emitter. Only the module
 # namespace and two literal domain headers change; no uptake law is replaced.
 import weather_root_state as root
 text=root.source(project);old='['+','.join(map(str,root.domain(project)))+']';new='['+','.join(map(str,root_domain(project)))+']'
 assert text.count(old)==2 and text.count(root.MODULE)==1
 return text.replace(old,new).replace(root.MODULE,ROOT_MODULE)

def metadata(project):
 if not enabled(project):return None
 q=selection(project.input_directory)
 result=dict(policy=project.soil_table_policy,native_codec=magic_for(project).decode(),input_binding=binding(project),input_domain=domain(project),root_domain=root_domain(project),backend_sha256=H(Path(__file__).read_bytes()),native_provider_sha256=H(native_source(project).encode('cp1252')),root_provider_sha256=H(root_source(project).encode('cp1252')),original_derivative_preimage_sha256=ORIGINAL_MVG_SHA256,actual_input_bit_words=6*q['n_entries']*q['layers']+12*project.nodes,static_inputs_compared_never_restored=True,original_root_stress_carry=True,new_physical_store=False)
 from coefficient57_process import selection as process_selection
 process=process_selection(project)
 if process is not None:
  from coefficient57_process import __file__ as process_file
  if process.get('calendar59') is True:
   from coefficient59_calendar import __file__ as calendar_file
   from coefficient58_calendar import __file__ as calendar_dispatcher
   result['process59']=dict(process,dispatcher_sha256=H(Path(process_file).read_bytes()),calendar_dispatcher_sha256=H(Path(calendar_dispatcher).read_bytes()),backend_sha256=H(Path(calendar_file).read_bytes()))
  elif process['input_domain']>=5800:
   from coefficient58_calendar import __file__ as calendar_file
   result['process58']=dict(process,dispatcher_sha256=H(Path(process_file).read_bytes()),backend_sha256=H(Path(calendar_file).read_bytes()))
  else:result['process57']=dict(process,backend_sha256=H(Path(process_file).read_bytes()))
 return result


def implicit_selection(selectors,boundary):
 if selectors['SWKIMPL']==0:return None
 return dict(policy='original-headcalc-implicit-external-coefficients55-v1',SWKIMPL=1,SWKMEAN=selectors['SWKMEAN'],implicit_external_coefficients=True,hydraulic_family='original-external-affine',physical_state_owner='existing-selected-owner',newton_failure_policy='original-implicit-nonconverged-trial-retry-v1',dtmin_retry_policy='below-input-minimum-only-after-actual-nonconvergence',clock_ulp_floor=8,boundary_jacobian_policy='original-implicit-exact-boundary-jacobian-v1',pond_event_policy='original-implicit-pond-depletion-event-v1',root_finalization_policy='original-implicit-complete-dry-end-final-root-evaluation-v2',pond_availability_policy='original-implicit-pond-evaporation-availability-v1',interception_partition_policy='original-implicit-exact-interception-partition-v1',saturation_derivative_policy='original-implicit-saturated-conductivity-derivative-v1',finite_newton_policy='original-implicit-finite-newton-rate-rollback-v1',physical_equations_changed=False,tolerance_changed=False)

def constitutive_source(original,project):
 text=derivative_source(original).decode('cp1252').replace('\r\n','\n')
 if selection(project.input_directory)['selectors']['SWKIMPL']:
  from implicit_saturation_derivative import source
  text=source(text)
 return text

def render_macro(text,project):
 first=text.index('    subroutine hybrid_macro_checkpoint(');last=text.index('    end subroutine hybrid_macro_checkpoint',first);body=text[first:last]
 magics=re.findall(r"'(S5[A-Z0-9]{6})'",body)
 assert len(magics)==2 and len(set(magics))==1
 body=body.replace("'"+magics[0]+"'","'"+magic_for(project).decode()+"'")
 anchor='      use MOD_grid, only: numnod';assert body.count(anchor)==1
 body=body.replace(anchor,'      use '+MODULE+',only:coefficient_capture_inputs,coefficient_checkpoint\n      use '+ROOT_MODULE+',only:weather_root_checkpoint\n'+anchor,1)
 anchor='      if (restoring) then';assert body.count(anchor)==1;body=body.replace(anchor,'      call coefficient_capture_inputs()\n'+anchor,1)
 for token,anchor in [('.true.','        read(unit,iostat=ios) trailing'),('.false.','      end if\n      close(unit)')]:
  assert body.count(anchor)==1
  body=body.replace(anchor,'        call coefficient_checkpoint(unit,'+token+',clock)\n        call weather_root_checkpoint(unit,'+token+')\n'+anchor,1)
 return text[:first]+body+text[last:]

def apply_build(output,donor_build,project,patched):
 if not enabled(project):return patched
 original=(donor_build/'swap-selected/MOD_MvG_functions.f90').read_bytes();path=output/'MOD_MvG_functions.f90'
 if path.exists():
  from implicit_saturation_derivative import source
  assert selection(project.input_directory)['selectors']['SWKIMPL']==1 and path.read_text(encoding='cp1252')==source(original.decode('cp1252').replace('\r\n','\n'))
 path.write_text(constitutive_source(original,project),encoding='cp1252')
 (output/(MODULE+'.f90')).write_text(native_source(project),encoding='cp1252');(output/(ROOT_MODULE+'.f90')).write_text(root_source(project),encoding='cp1252')
 path=output/'macropore.f90';path.write_text(render_macro(path.read_text(encoding='cp1252'),project),encoding='cp1252')
 path=output/'swap.f90';text=path.read_text(encoding='cp1252');anchor='use hybrid_day_window, only:';assert text.count(anchor)==1;text=text.replace(anchor,'use '+ROOT_MODULE+',only:weather_root_apply\n'+anchor,1);anchor='         call hybrid_apply_wofost(fl_cropemergence)';assert text.count(anchor)==1;path.write_text(text.replace(anchor,anchor+'\n         call weather_root_apply()',1),encoding='cp1252')
 path=output/'swap_main.f90';text=path.read_text(encoding='cp1252');anchor='use MOD_grid, only: numnod';assert text.count(anchor)==1;text=text.replace(anchor,'use '+ROOT_MODULE+',only:weather_root_apply,weather_root_witness\n'+anchor,1);anchor='   call hybrid_original_output_initial_emit()';assert text.count(anchor)==1;text=text.replace(anchor,'   call weather_root_apply()\n'+anchor,1);lines=text.splitlines(keepends=True);assert sum("'HYBRID_HYDRAULIC'" in v for v in lines)==2;path.write_text(''.join(v+('   call weather_root_witness()\n' if "'HYBRID_HYDRAULIC'" in v else '') for v in lines),encoding='cp1252')
 return ['MOD_MvG_functions',MODULE,ROOT_MODULE,*(name for name in patched if name!='MOD_MvG_functions')]

def validate_bundle(bundle,reference,project,identity):
 expected=metadata(project)
 if identity.get('external_coefficient55')!=expected:
  from coefficient55_polish_source_bridge import unchanged_metadata
  if not unchanged_metadata(identity.get('external_coefficient55'),expected,project):raise ValueError('Foreign external coefficient55 policy/provider')
 if expected is None:return
 for name,source in [(MODULE,native_source(project)),(ROOT_MODULE,root_source(project)),('MOD_MvG_functions',constitutive_source((reference/'build/swap-selected/MOD_MvG_functions.f90').read_bytes(),project))]:
  if (bundle/(name+'.f90')).read_text(encoding='cp1252')!=source:raise ValueError('Foreign actual external coefficient55 provider: '+name)
