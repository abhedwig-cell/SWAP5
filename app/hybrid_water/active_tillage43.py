"""Explicit corrected tillage process owner; other input domains stay unchanged."""
from pathlib import Path
from datetime import date
import hashlib,json,math,re,struct
import original_tillage_texture_reference as physical
import original_tillage_saturated_reference48 as saturated

POLICY='tillage-density-hydraulic-reference38-v1'
SATURATED_POLICY=saturated.POLICY
POLICIES=(POLICY,SATURATED_POLICY)
MODULE='hybrid_tillage_process_state'
MAGIC=b'S5TLP043'
ENVELOPE=b'S5TC4301'
MAX_BYTES=67108864
SHA=lambda b:hashlib.sha256(b).hexdigest()

def reference_for(project):
    return saturated if project.tillage_reference==SATURATED_POLICY else physical

def magic_for(project):
    from tillage_weather54 import enabled as composed_enabled,MAGIC as COMPOSED_MAGIC
    if composed_enabled(project):return COMPOSED_MAGIC
    from tillage_weather53 import enabled as hourly_enabled,MAGIC as HOURLY_MAGIC
    if hourly_enabled(project):return HOURLY_MAGIC
    return b'S5TLP048' if project.tillage_reference==SATURATED_POLICY else MAGIC

def table(text,first):
    lines=text.splitlines()
    starts=[i for i,line in enumerate(lines) if line.split() and line.split()[0].upper()==first and '=' not in line]
    if len(starts)!=1:raise ValueError('Missing/ambiguous active tillage table: '+first)
    i=starts[0];header=lines[i].split();rows=[]
    for line in lines[i+1:]:
        value=line.split('!',1)[0].strip()
        if not value:continue
        if value.startswith('*'):
            if 'end of table' in value.lower():break
            continue
        fields=value.split()
        if len(fields)!=len(header):raise ValueError('Unqualified active tillage table layout: '+first)
        rows.append(dict(zip([v.upper() for v in header],fields)))
    if not rows:raise ValueError('Empty active tillage table: '+first)
    return rows

def describe(directory,selectors=None,original_output=True):
    from experimental_project import switches,one
    directory=Path(directory);text=(directory/'swap.swp').read_text(encoding='cp1252')
    s=switches(text) if selectors is None else selectors
    if s.get('SWTILL',0)==0:return None
    if s.get('SWTILL')!=1:raise ValueError('Unknown original tillage selector')
    if original_output is False:raise ValueError('Active tillage requires explicit original-output state')
    domain={'SWMACRO':{0},'SWSOLU':{0},'SWHYST':{0},'SWSNOW':{0},'SWFROST':{0},
            'SWSOPHY':{0},'SWHEA':{0,1},'SWCALT':{1,2},'SWMETDETAIL':{0,1},'SWKIMPL':{0},
            'SWCFBS':{0},'SWDRA':{0,1},'SWBBCFILE':{0,1},'SWDISCRVERT':{0},
            'SWRAIN':{0,1,2,3},'SWDIVIDE':{0,1}}
    for key,allowed in domain.items():
        if s.get(key) not in allowed:raise ValueError('Unqualified active tillage composition: '+key)
    if s.get('SWCROPSNM',0) or s.get('SWVAPOR',0):raise ValueError('Unqualified tillage crop/vapor composition')
    headers=re.findall(r'(?mi)^[ \t]*ORES[ \t]+OSAT[^\r\n]*',text)
    if len(headers)!=1 or 'KSATEXM' in headers[0].upper():raise ValueError('Original tillage forbids measured conductivity')
    models=re.findall(r'(?mi)^[ \t]*IHWCKMODEL[ \t]*=[ \t]*([^!\r\n]+)',text)
    if len(models)>1 or models and any(v!='1' for v in models[0].split()):raise ValueError('Active tillage requires analytical model1')
    for crop in directory.glob('*.crp'):
        if switches(crop.read_text(encoding='cp1252')).get('SWOXYGEN') not in (0,1):raise ValueError('Original tillage excludes physical oxygen stress')
    if s['SWBBCFILE']==1:
        bbc=one(text,'BBCFIL',r"'[^']+'").strip("'")
        boundary=switches((directory/(bbc if bbc.lower().endswith('.bbc') else bbc+'.bbc')).read_text(encoding='cp1252'))
    else:boundary=s
    if boundary.get('SWBOTB')==9:
        raise ValueError('SWTILL=1 with SWBOTB=9 is excluded by explicit user scope')
    elif boundary.get('SWBOTB') not in range(1,9):raise ValueError('Active tillage requires an admitted original bottom boundary1..8')
    if s['SWMETDETAIL']==1 or s['SWRAIN']==3:
        from tillage_weather54 import selection as composed_selection
        composed=composed_selection(directory,s)
        if composed is None and s['SWMETDETAIL']==1:
            from tillage_weather53 import selection as hourly_selection
            assert hourly_selection(directory,s) is not None
    model=int(one(text,'i_n_model',r'[+-]?\d+')) if re.search(r'(?mi)^\s*i_n_model\s*=',text) else 2
    redist=int(one(text,'iRedist',r'[+-]?\d+')) if re.search(r'(?mi)^\s*iRedist\s*=',text) else 2
    if model not in (1,2,3) or redist not in (1,2):raise ValueError('Unqualified tillage model/redistribution')
    events=table(text,'DATE_TILLAGE');dates=[date.fromisoformat(v['DATE_TILLAGE'].strip("'\"")) for v in events]
    types=table(text,'ITYPE_TILLAGE')
    from active_tillage49_depths import depths
    affected=depths(table(text,'ISUBLAY'),events)['maximum_horizon']
    row_types=[int(v['ITYPE_TILLAGE']) for v in types]
    type_ids=sorted(set(row_types))
    used={int(v['TYPE_TILLAGE']) for v in events}
    expected=[typ for typ in range(1,len(type_ids)+1) for _ in range(affected)]
    if row_types!=expected or used!=set(type_ids):
        raise ValueError('Active tillage requires contiguous used types with one coefficient row per affected horizon')
    start=date.fromisoformat(one(text,'TSTART',r'\d{4}-\d{2}-\d{2}'))
    if dates[0]<start or any(a>=b for a,b in zip(dates,dates[1:])):
        raise ValueError('Tillage requires ordered distinct events without unprovided pre-start process history')
    if model==3:
        for row in table(text,'ITYPE_TILLAGE'):
            cons=float(row['RHO_CONS'].replace('D','e').replace('d','e'));match=float(row['RHO_MATCH'].replace('D','e').replace('d','e'))
            if not math.isfinite(cons) or not math.isfinite(match) or cons==match:
                raise ValueError('Active matching tillage requires finite nonzero density denominator')
    return dict(policy=POLICY,n_model=model,redistribution=redist,physical_reference_sha256=physical.REFERENCE_SHA,
                original_source_sha256=physical.ORIGINAL_SHA,native_codec=MAGIC.decode(),forcing_memory='MOD_meteo.nraidt')

def enabled(project):
    return getattr(project,'tillage_reference','') in POLICIES and describe(project.input_directory,original_output=project.original_output) is not None

def require_project(project):
    if not getattr(project,'input_directory',''):
        if getattr(project,'tillage_reference',''):raise ValueError('Tillage reference requires explicit original inputs')
        return None
    value=describe(project.input_directory,original_output=project.original_output)
    policy=getattr(project,'tillage_reference','')
    if value is None:
        if policy:raise ValueError('Tillage reference requires active SWTILL1')
        return None
    if policy not in POLICIES:raise ValueError('Active tillage requires explicit physical reference')
    from active_tillage48_water_polish import POLICY as TIGHT_POLISH
    from active_tillage48_pond_polish import POLICY as POND_POLISH
    from active_tillage48_cauchy_polish import POLICY as CAUCHY_POLISH
    allowed_polish=('strict-water-always-polish-v1',TIGHT_POLISH,POND_POLISH,CAUCHY_POLISH) if policy==SATURATED_POLICY else ('strict-water-always-polish-v1',)
    if project.time_step_policy!='configured-dtmax-physical-growth-v2' or project.water_polish_policy not in allowed_polish:
        raise ValueError('Active tillage requires explicit physical-growth-v2 and unchanged strict water polishing')
    return dict(value,policy=policy,physical_reference_sha256=reference_for(project).REFERENCE_SHA,native_codec=magic_for(project).decode())

def binding(project):
    return SHA(json.dumps(dict(inputs=list(project.input_inventory),policy=project.tillage_reference,
        physical=reference_for(project).REFERENCE_SHA,time=project.time_step_policy,water=project.water_polish_policy,
        start=project.start_date,end=project.end_date,nodes=project.nodes),sort_keys=True,separators=(',',':')).encode())

def metadata(project):
    if not enabled(project):return None
    order='before initial physical receipt with original WatStor cache refresh; before day-begin and Meteo2'
    if project.tillage_reference==SATURATED_POLICY:order+='; refresh derived soil storage after each instantaneous daily tillage update before original flux reconstruction'
    return dict(**require_project(project),binding=binding(project),source_sha256=SHA(Path(__file__).read_bytes()),
                original_private_source_sha256=physical.ORIGINAL_SHA,apply_order=order,
                process_equations_or_nraidt_substitution_changed=False)

def crc64(raw):
    mask=(1<<64)-1;table=[]
    for value in range(256):
        crc=value<<56
        for _ in range(8):crc=((crc<<1)^ (0x42f0e1eba9ea3693 if crc>>63 else 0))&mask
        table.append(crc)
    crc=0
    for value in raw:crc=((crc<<8)&mask)^table[(crc>>56)^value]
    return crc

def envelope(raw,project):
    if raw[:8]!=magic_for(project) or len(raw)<200:raise ValueError('Foreign active tillage native codec')
    total,=struct.unpack_from('<q',raw,len(raw)-8)
    if not 328<=total<=MAX_BYTES+192 or total>len(raw)-8:raise ValueError('Invalid tillage native envelope length')
    part=raw[-total:]
    if part[:8]!=ENVELOPE or part[8:72]!=reference_for(project).REFERENCE_SHA.encode() or part[72:136]!=binding(project).encode():raise ValueError('Foreign tillage source/input/policy binding')
    clock,rain,length=struct.unpack_from('<ddq',part,136)
    if length+192!=total or not 136<=length<=MAX_BYTES or not math.isfinite(clock) or not math.isfinite(rain) or rain<0:raise ValueError('Invalid tillage clock/forcing/payload')
    copy_clock,copy_rain,crc,end=struct.unpack_from('<ddQq',part,total-32)
    if (clock,rain,total)!=(copy_clock,copy_rain,end) or crc64(part[:-16])!=crc:raise ValueError('Changed tillage native envelope checksum/witness')
    payload=part[160:-32]
    coupled_magic=b'S5TSJ048' if project.tillage_reference==SATURATED_POLICY else b'S5TXJ001'
    if payload[:8]!=coupled_magic or payload[8:136]!=part[8:136]:raise ValueError('Foreign coupled tillage native payload')
    schema,phase,layers,nodes,coefficients=struct.unpack_from('<5i',payload,136)
    if schema!=1 or phase not in (1,2) or not 1<=layers<=1000 or nodes!=project.nodes or not 12<=coefficients<=10000:raise ValueError('Foreign tillage dimensions/phase')
    at=164+4*nodes+4*layers+24*nodes
    density=list(struct.unpack_from('<'+str(layers)+'d',payload,at))
    if not all(math.isfinite(v) and v>0 for v in density):raise ValueError('Invalid tillage density')
    return dict(clock=clock,nraidt=rain,phase=phase,density=density,sha256=SHA(part),bytes=total)

def validate_candidate(raw,receipt,project):
    if not enabled(project):return
    value=envelope(raw,project)
    if value['clock']!=project.start_clock+receipt.get('day',-1) or value!=receipt.get('active_tillage_state'):
        raise ValueError('Active tillage native state differs from accepted receipt')

def immutable_reader_checks():
    lines=[]
    scalars=['Ntill','Ntypes','i_n_model','iRedist','MaxNumSoilHo','MaxNumSoilCP','Max_Z_tillage']
    arrays=['Type_Tillage','iType_Tillage','iTT1','iTT2','Z_tillage','I_tillage','TAB_Rho_tillage','TAB_Rho_cons','TAB_K_R_cons']
    for phase,field in [(1,'before_event'),(2,'after_event')]:
        left='state%'+field+'%';right='configured%before_event%'
        lines.append('if(state%phase=='+str(phase)+')then')
        for name in scalars:lines.append(" if("+left+name+"/="+right+name+")error stop 'Changed immutable tillage reader scalar'")
        for name in arrays:
            lines.append(" if(size("+left+name+")/=size("+right+name+"))error stop 'Changed immutable tillage reader shape'")
            lines.append(" if(any("+left+name+"/="+right+name+"))error stop 'Changed immutable tillage reader table'")
        lines.append(" if(any("+left+"Date_tillage(1:"+left+"Ntill+1)/="+right+"Date_tillage(1:"+right+"Ntill+1)))error stop 'Changed immutable tillage event dates'")
        lines.append(' if('+right+'i_n_model==3)then')
        for name in ['TAB_Rho_match','TAB_N_match']:
            lines.append("  if(size("+left+name+")/=size("+right+name+"))error stop 'Changed immutable matching table shape'")
            lines.append("  if(any("+left+name+"/="+right+name+"))error stop 'Changed immutable matching table'")
        lines.append(' end if')
        if phase==2:
            for name,table_name in [('Rho_tillage','TAB_Rho_tillage'),('Rho_cons','TAB_Rho_cons'),('K_R_cons','TAB_K_R_cons')]:
                lines.append(" if(any("+left+name+"/="+right+table_name+"))error stop 'Changed tillage working input parameters'")
            lines.append(' if('+right+'i_n_model==3)then')
            for name,table_name in [('Rho_match','TAB_Rho_match'),('N_match','TAB_N_match')]:lines.append("  if(any("+left+name+"/="+right+table_name+"))error stop 'Changed tillage working matching parameters'")
            lines.append(' end if')
        lines.append('end if')
    return '\n'.join(lines)

def multi_type_reader_checks():
    checks=immutable_reader_checks()
    prefix="""block
integer::expected_event,type_index,first_row,last_row
expected_event=1+count(configured%before_event%Date_tillage(1:configured%before_event%Ntill)<clock)
if(state%phase==1)then
 if(expected_event/=1.or.state%before_event%iTill/=1)error stop 'Changed pre-event tillage chronology'
else
 if(expected_event<=1.or.state%after_event%iTill/=expected_event)error stop 'Changed post-event tillage chronology'
 type_index=configured%before_event%Type_Tillage(expected_event-1)
 if(type_index<1.or.type_index>size(configured%before_event%iTT1))error stop 'Invalid selected tillage type'
 first_row=configured%before_event%iTT1(type_index);last_row=configured%before_event%iTT2(type_index)
 if(first_row<1.or.last_row<first_row.or.last_row>configured%before_event%Ntypes)error stop 'Invalid selected tillage table slice'
end if
"""
    for name,table_name in [('Rho_tillage','TAB_Rho_tillage'),('Rho_cons','TAB_Rho_cons'),('K_R_cons','TAB_K_R_cons'),('Rho_match','TAB_Rho_match'),('N_match','TAB_N_match')]:
        lines=[v for v in checks.splitlines() if 'state%after_event%'+name+'/=' in v]
        assert len(lines)==1
        line=lines[0]
        original='configured%before_event%'+table_name+'))'
        replacement='configured%before_event%'+table_name+'(first_row:last_row)))'
        assert line.count(original)==1
        selected=line.replace(original,replacement)
        shape=" if(size(state%after_event%"+name+")/=last_row-first_row+1)error stop 'Changed selected tillage working shape'"
        checks=checks.replace(line,shape+'\n'+selected)
    return prefix+checks+'\nend block'


def source(project):
    digest=binding(project)
    selected_reference=reference_for(project)
    from experimental_project import switches
    selectors=switches((Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252'))
    thermal=selectors['SWHEA']==0 or selectors['SWCALT']==1
    thermal_use=('use variables,only:daynr\nuse MOD_grid,only:numnod,z\n'
                 'use MOD_SoilTemperature,only:tsoil\n') if thermal else ''
    thermal_write=("write(*,'(a,*(1x,es25.17e3))')'HYBRID_TILLAGE_TEMPERATURE',t1900,dble(daynr), &\n"
                   ' z(1:numnod),tsoil(1:numnod)\n') if thermal else ''
    management_types=table((Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252'),'ITYPE_TILLAGE')
    reader_checks=immutable_reader_checks() if len(management_types)==1 else multi_type_reader_checks()
    return f'''module {MODULE}
use iso_fortran_env,only:int8,int64
use ieee_arithmetic,only:ieee_is_finite
use MOD_tillage,only:hybrid_tillage_coupled_state,hybrid_tillage_capture_coupled, &
 hybrid_tillage_restore_coupled,hybrid_tillage_write_coupled,hybrid_tillage_read_coupled
implicit none
private
public::tillage_checkpoint,tillage_apply,tillage_witness
character(len=64),parameter::binding='{digest}',reference='{selected_reference.REFERENCE_SHA}'
type(hybrid_tillage_coupled_state),save::pending_state
logical,save::pending=.false.
real(8),save::pending_clock=0d0,pending_rain=0d0
contains
function checksum(bytes) result(crc)
integer(int8),intent(in)::bytes(:)
integer(int64)::crc
integer::i,k
logical::carry
crc=0_int64
do i=1,size(bytes)
 do k=7,0,-1
  carry=btest(crc,63).neqv.btest(bytes(i),k)
  crc=ishft(crc,1)
  if(carry)crc=ieor(crc,int(z'42F0E1EBA9EA3693',int64))
 end do
end do
end function
subroutine tillage_checkpoint(unit,restoring)
use variables,only:t1900
use MOD_meteo,only:nraidt
integer,intent(in)::unit
logical,intent(in)::restoring
type(hybrid_tillage_coupled_state)::state,configured
integer::u,v,ios
integer(int64)::length,total,crc,observed
integer(int8),allocatable::blob(:),covered(:)
character(len=8)::magic
character(len=64)::source_id,input_id
real(8)::clock,rain,copy_clock,copy_rain
logical::ok
if(restoring)then
 read(unit,iostat=ios)magic,source_id,input_id,clock,rain,length
 if(ios/=0)error stop 'Incomplete tillage envelope'
 if(magic/='S5TC4301'.or.source_id/=reference.or.input_id/=binding)error stop 'Foreign tillage envelope binding'
 if(length<136.or.length>{MAX_BYTES})error stop 'Invalid tillage envelope payload length'
 allocate(blob(length));read(unit,iostat=ios)blob,copy_clock,copy_rain,observed,total
 if(ios/=0.or.total/=length+192)error stop 'Incomplete tillage envelope payload'
else
 call hybrid_tillage_capture_coupled(binding,state,ok)
 if(.not.ok)error stop 'Active tillage capture refused'
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call hybrid_tillage_write_coupled(u,binding,state,ok)
 if(.not.ok)error stop 'Active tillage state write refused'
 inquire(unit=u,size=length);rewind(u);allocate(blob(length));read(u)blob;close(u)
 magic='S5TC4301';source_id=reference;input_id=binding;clock=t1900;rain=nraidt
 copy_clock=clock;copy_rain=rain;total=length+192
end if
if(.not.ieee_is_finite(clock).or.clock/=t1900.or..not.ieee_is_finite(rain).or.rain<0d0)error stop 'Invalid tillage clock or forcing'
if(copy_clock/=clock.or.copy_rain/=rain)error stop 'Changed tillage clock or forcing witness'
open(newunit=v,status='scratch',access='stream',form='unformatted')
write(v)magic,source_id,input_id,clock,rain,length,blob,copy_clock,copy_rain
inquire(unit=v,size=length);rewind(v);allocate(covered(length));read(v)covered;close(v)
crc=checksum(covered)
if(restoring)then
 if(crc/=observed)error stop 'Changed tillage envelope checksum'
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 write(u)blob;rewind(u);call hybrid_tillage_read_coupled(u,binding,state,ok);close(u)
 if(.not.ok)error stop 'Active tillage native state refused'
 call hybrid_tillage_capture_coupled(binding,configured,ok)
 if(.not.ok.or.configured%phase/=1)error stop 'Missing original immutable tillage reader context'
{reader_checks}
 pending_state=state;pending_clock=clock;pending_rain=rain;pending=.true.
else
 write(unit)covered,crc,total
end if
end subroutine
subroutine tillage_apply()
use variables,only:t1900
use MOD_meteo,only:nraidt
logical::ok
if(.not.pending)return
if(t1900/=pending_clock)error stop 'Stale tillage restore clock'
call hybrid_tillage_restore_coupled(pending_state,binding,ok)
if(.not.ok)error stop 'Active tillage restore refused'
nraidt=pending_rain
! Refresh the original derived stock cache from the restored actual water.
call watstor()
pending=.false.
end subroutine
subroutine tillage_witness()
use variables,only:t1900
use MOD_meteo,only:nraidt
{thermal_use}type(hybrid_tillage_coupled_state)::state
logical::ok
real(8)::rain
if(pending)then
 state=pending_state;rain=pending_rain
else
 call hybrid_tillage_capture_coupled(binding,state,ok)
 if(.not.ok)error stop 'Active tillage witness refused'
 rain=nraidt
end if
write(*,'(a,*(1x,es25.17e3))')'HYBRID_TILLAGE_MEMORY',t1900,rain,dble(state%phase),state%density
{thermal_write}end subroutine
end module
'''

def apply_build(output,donor_build,project,patched):
    if not enabled(project):return patched
    require_project(project)
    original=(donor_build/'swap-selected/tillage.f90').read_bytes()
    (output/'tillage.f90').write_bytes(reference_for(project).source(original))
    (output/(MODULE+'.f90')).write_text(source(project),encoding='cp1252')
    path=output/'macropore.f90';text=path.read_text(encoding='cp1252')
    start=text.index('    subroutine hybrid_macro_checkpoint(');end=text.index('    end subroutine hybrid_macro_checkpoint',start);body=text[start:end]
    magics=re.findall(r"'(S5[A-Z0-9]{6})'",body)
    if len(magics)!=2 or len(set(magics))!=1:raise ValueError('Changed baseline tillage native anchor')
    body=body.replace("'"+magics[0]+"'","'"+magic_for(project).decode()+"'")
    old='      use MOD_grid, only: numnod';assert body.count(old)==1
    body=body.replace(old,'      use '+MODULE+',only:tillage_checkpoint\n'+old,1)
    old='        read(unit,iostat=ios) trailing';assert body.count(old)==1
    body=body.replace(old,'        call tillage_checkpoint(unit,.true.)\n'+old,1)
    old='      end if\n      close(unit)';assert body.count(old)==1
    body=body.replace(old,'        call tillage_checkpoint(unit,.false.)\n'+old,1)
    path.write_text(text[:start]+body+text[end:],encoding='cp1252')
    path=output/'swap.f90';text=path.read_text(encoding='cp1252')
    old='use hybrid_day_window, only:';assert text.count(old)==1
    text=text.replace(old,'use '+MODULE+',only:tillage_apply\n'+old,1)
    old='      if (flDayStart) then';assert text.count(old)==1
    text=text.replace(old,old+'\n         call tillage_apply()',1)
    if project.tillage_reference==SATURATED_POLICY:
        old='         if (swtill == 1) call DoTillage(2)';assert text.count(old)==1
        text=text.replace(old,old+'\n         if (swtill == 1) call watstor()',1)
    path.write_text(text,encoding='cp1252')
    path=output/'swap_main.f90';text=path.read_text(encoding='cp1252')
    old='use MOD_grid, only: numnod';assert text.count(old)==1
    text=text.replace(old,'use '+MODULE+',only:tillage_apply,tillage_witness\n'+old,1)
    old='   call hybrid_original_output_initial_emit()';assert text.count(old)==1
    text=text.replace(old,'   call tillage_apply()\n'+old,1)
    lines=text.splitlines(keepends=True);assert sum("'HYBRID_HYDRAULIC'" in v for v in lines)==2
    path.write_text(''.join(v+('   call tillage_witness()\n' if "'HYBRID_HYDRAULIC'" in v else '') for v in lines),encoding='cp1252')
    return ['tillage',MODULE,*patched]

# NEVER MERGE active tillage source ownership negative
