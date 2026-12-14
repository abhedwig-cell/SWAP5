"""Opt-in typed abort for the existing day kernel; no default source edits."""
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
PROTOCOL='swap5-owned-day-proposal-or-abort116-v1'
H=lambda b:hashlib.sha256(b).hexdigest()
PARENTS={'donor_adapter.f90':'e420bee05ae1ff93e94226f4e1a7399fdc46fa24bbc9668cbbcb8aed55c419b2',
         'main.f90':'ba1026fe767b219aafe8bae46245fd31dd178a50f6962c745bbe864c6ef73a9d'}


def transform(name, edits):
    raw=(ROOT/'app/hybrid_water'/name).read_bytes().replace(b'\r\n',b'\n')
    if H(raw)!=PARENTS[name]:raise ValueError('Changed complete admitted day-kernel parent: '+name)
    body=raw;encoded=[]
    for before,after in edits:
        a,b=before.encode(),after.encode()
        if body.count(a)!=1:raise ValueError('Changed day-kernel abort seam: '+before)
        body=body.replace(a,b,1);encoded.append((a,b))
    inverse=body
    for a,b in reversed(encoded):
        if inverse.count(b)!=1:raise ValueError('Nonunique complete day-kernel inverse')
        inverse=inverse.replace(b,a,1)
    assert inverse==raw
    return body,dict(parent_sha256=H(raw),generated_sha256=H(body),complete_inverse_exact=True,
        edits=[dict(before=a.decode(),after=b.decode()) for a,b in encoded],protocol=PROTOCOL,
        physical_equations_or_acceptance_limits_changed=False,default_selected=False)


def adapter():
    return transform('donor_adapter.f90',[
      ('    logical :: daily_pipe = .false.','    logical :: daily_pipe = .false.\n    logical :: worker_aborted116 = .false.'),
      ('    integer :: unit, status, command_status, ticket','    integer :: unit, status, command_status, ticket\n    integer :: kind116, column116, day116\n    character(len=128) :: control116\n    character(len=1) :: extra116'),
      ('    outcome = trial_outcome_t()','    outcome = trial_outcome_t()\n    if(self%worker_aborted116)return'),
      ('        read(*,*,iostat=status) ticket, ending, water_in, water_out, bottom, terminal, pressure, components',
       '''        ! A control record is not a fabricated mass or hydraulic reply.
        read(*,'(a)',advance='no',iostat=status)control116
        if(.not.is_iostat_eor(status))error stop 'Oversized or failed owned control record'
        read(control116,*,iostat=status)kind116,column116,day116
        if(status/=0)return
        read(control116,*,iostat=status)kind116,column116,day116,extra116
        if(.not.is_iostat_end(status))return
        if(column116/=state%column.or.day116/=state%ticket+1)return
        select case(kind116)
        case(1)
          self%worker_aborted116=.true.
          return
        case(0)
          continue
        case default
          return
        end select
        read(*,*,iostat=status) ticket, ending, water_in, water_out, bottom, terminal, pressure, components''')])


def driver():
    return transform('main.f90',[
      ('  class(transaction_state_t), allocatable :: initial','  class(transaction_state_t), allocatable :: initial, inspect116'),
      ('    if (column == 0) exit', '''    if (column == 0) exit
    if(column==-1)then
      if(day<1.or.day>columns)error stop 'Invalid owned snapshot column'
      call committed(day)%current_time(accepted_time,ok)
      if(.not.ok)error stop 'Unavailable owned snapshot clock'
      call committed(day)%snapshot(inspect116,ok)
      if(.not.ok)error stop 'Unavailable owned physical snapshot'
      select type(inspect116)
      type is(state_t)
        if(inspect116%column/=day)error stop 'Foreign owned snapshot'
        write(*,'(a,3(1x,i0),*(1x,z16.16))')'DAILY_STATE116',day,inspect116%ticket, &
          committed(day)%current_revision(),transfer([accepted_time,inspect116%stock, &
          inspect116%component_stock,inspect116%pressure],[0_int64],8+size(inspect116%pressure))
      class default
        error stop 'Foreign owned snapshot state type'
      end select
      deallocate(inspect116)
      flush(output_unit)
      cycle
    endif'''),
      ('    call executor%sample_reference_floor_interval(parameters,committed(column),forcing,t0,t1,water_tolerance,',
       '    model%worker_aborted116=.false.\n    call executor%sample_reference_floor_interval(parameters,committed(column),forcing,t0,t1,water_tolerance,'),
      ('    if (.not. candidate%ready() .or. .not. result%mass%complete) then',
       "    if(model%worker_aborted116.and.candidate%ready())error stop 'Aborted worker produced a candidate'\n    if (.not. candidate%ready() .or. .not. result%mass%complete) then"),
      ("      if (.not. ok .or. accepted_time /= t0) error stop 'Refusal changed committed time'",'''      if (.not. ok .or. accepted_time /= t0) error stop 'Refusal changed committed time'
      if(model%worker_aborted116)then
        write(*,'(a,3(1x,i0),1x,es25.17e3)')'DAILY_ABORTED116',column,day, &
          committed(column)%current_revision(),accepted_time
        flush(output_unit)
        cycle
      endif''')])
