"""Explicit full workspace restore for the two bounded private tillage owners.

This factory leaves the original physics and both defined-state native codecs
unchanged. Undefined working tails/inactive tables are allocated, never read or
serialized by these checkpoint routines. Physical BDENS/MvG/water state and immutable input remain caller-owned.
No active SWTILL input admission or physical trajectory is established here.
"""
import original_tillage_initial_checkpoint as initial
import original_tillage_checkpoint as post

WORKING=initial.WORKING
INACTIVE_TABLES=('TAB_Rho_match','TAB_N_match')


def routine(raw,name):
    start=b'   subroutine '+name+b'(s, ok)\r\n'
    end=b'   end subroutine '+name+b'\r\n'
    lo=raw.index(start);hi=raw.index(end,lo)+len(end)
    return raw[lo:hi]


def initial_restore(old):
    text=old.decode('cp1252').replace('\r\n','\n')
    needle='      integer :: io\n';assert text.count(needle)==1
    declarations=''.join('      real(8), allocatable :: pending_'+name+'(:)\n' for name in INACTIVE_TABLES)
    text=text.replace(needle,declarations+needle)
    stage='      staged = s ! Allocate all incoming storage before modifying module state.\n';assert text.count(stage)==1
    check=['      if (s%i_n_model /= 3) then']
    for name in initial.MATCH_ARRAYS:check.append('         if (allocated(s%'+name+')) return')
    check.append('      end if')
    text=text.replace(stage,'\n'.join(check)+'\n'+stage)
    needle='      pending_Slope_match = 0d0\n';assert text.count(needle)==1
    lines=['      if (s%i_n_model /= 3) then']
    for name in INACTIVE_TABLES:
        lines += ['         allocate(pending_'+name+'(s%Ntypes),stat=io)','         if (io /= 0) return']
    lines += ['      end if']
    text=text.replace(needle,needle+'\n'.join(lines)+'\n')
    needle='      ok = .true.\n';assert text.count(needle)==1
    lines=['      if (s%i_n_model /= 3) then']
    for name in INACTIVE_TABLES:lines.append('         call move_alloc(pending_'+name+', '+name+')')
    lines += ['      end if']
    text=text.replace(needle,'\n'.join(lines)+'\n'+needle)
    return text.replace('\n','\r\n').encode('cp1252')


def post_restore(old):
    text=old.decode('cp1252').replace('\r\n','\n')
    needle='      logical, intent(out) :: ok\n';assert text.count(needle)==1
    decl=''.join('      real(8), allocatable :: pending_'+name+'(:)\n' for name in (*WORKING,*INACTIVE_TABLES))
    text=text.replace(needle,decl+'      integer :: io\n'+needle)
    needle='      staged = s ! Allocate all incoming storage before modifying module state.\n';assert text.count(needle)==1
    lines=[]
    for name in WORKING:lines += ['      allocate(pending_'+name+'(NumLay),stat=io)','      if (io /= 0) return']
    for name in ('Rho_tillage','Rho_cons','K_R_cons'):lines.append('      pending_'+name+'(1:s%MaxNumSoilHo) = s%'+name)
    lines.append('      if (s%i_n_model == 3) then')
    for name in ('Rho_match','N_match','Slope_match'):lines.append('         pending_'+name+'(1:s%MaxNumSoilHo) = s%'+name)
    lines.append('      else')
    for name in INACTIVE_TABLES:lines += ['         allocate(pending_'+name+'(s%Ntypes),stat=io)','         if (io /= 0) return']
    lines.append('      end if')
    checks=['      if (s%i_n_model /= 3) then']
    for name in post.MATCH_ARRAYS:checks.append('         if (allocated(s%'+name+')) return')
    checks.append('      end if')
    text=text.replace(needle,'\n'.join(checks)+'\n'+needle+'\n'.join(lines)+'\n')
    for name in WORKING:
        needle='call move_alloc(staged%'+name+', '+name+')'
        if name=='Rho_last':assert needle not in text
        else:
            assert text.count(needle)==1
            text=text.replace(needle,'! Defined prefix staged in full pending_'+name)
    needle='      ok = .true.\n';assert text.count(needle)==1
    lines=['      call move_alloc(pending_'+name+', '+name+')' for name in WORKING]
    lines.append('      if (s%i_n_model /= 3) then')
    for name in INACTIVE_TABLES:lines.append('         call move_alloc(pending_'+name+', '+name+')')
    lines.append('      end if')
    text=text.replace(needle,'\n'.join(lines)+'\n'+needle)
    return text.replace('\n','\r\n').encode('cp1252')


def shape_contract():
    lines=['   logical function hybrid_tillage_workspace_allocated() result(ok)',
           '      ok = .false.','      if (swtill /= 1 .or. NumLay < 1 .or. Ntypes < 1) return']
    for name in WORKING:
        lines += ['      if (.not.allocated('+name+')) return','      if (size('+name+') /= NumLay) return']
    for name in INACTIVE_TABLES:
        lines += ['      if (.not.allocated('+name+')) return','      if (size('+name+') /= Ntypes) return']
    lines += ['      ok = .true.','   end function hybrid_tillage_workspace_allocated','']
    return ('\r\n'.join(lines)+'\r\n').encode('cp1252')


def source(original):
    base=initial.combined_source(original);result=base;changes=[]
    for name,transform in [(b'hybrid_tillage_restore_initial',initial_restore),(b'hybrid_tillage_restore_post_event',post_restore)]:
        old=routine(base,name);new=transform(old);assert result.count(old)==1
        result=result.replace(old,new,1);changes.append((old,new))
    decl=b'   public :: DoTillage\r\n';body=b'   contains\r\n'
    public=b'   public :: hybrid_tillage_workspace_allocated\r\n';getter=shape_contract()
    assert result.count(decl)==result.count(body)==1
    result=result.replace(decl,decl+public,1).replace(body,body+getter,1)
    inverse=result.replace(decl+public,decl,1).replace(body+getter,body,1)
    for old,new in changes:assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
    assert inverse==base
    return result

# NEVER MERGE original workspace source ownership negative
