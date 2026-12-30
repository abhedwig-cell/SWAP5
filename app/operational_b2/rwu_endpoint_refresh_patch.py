"""ON-only native selected-endpoint/X consistency repair on owned copies."""
from pathlib import Path


GETTER = '''logical function operational_rwu_endpoint_refresh_enabled()result(enabled)
 logical,save::checked=.false.,launch_enabled=.false.
 character(32)::value
 integer::status
 if(.not.checked)then
  call get_environment_variable('SWAP_OPERATIONAL_B2',value,status=status)
  launch_enabled=status==0.and.trim(value)=='1'
  checked=.true.
 endif
 enabled=launch_enabled
end function

'''


def patch_rwu(path):
    p = Path(path)
    if p.is_symlink() or p.stat().st_nlink != 1:
        raise ValueError('independent frozen source required')
    for parent in p.parents:
        if (parent / '.git').exists() or parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)():
            raise ValueError('repository/linked ancestor refused')
    s = p.read_text()
    if 'operational_rwu_endpoint_refresh_enabled' in s:
        raise ValueError('endpoint consistency repair already applied')
    for number in [1, 2]:
        anchor = f'      xp  = xp{number}\n      fxp = fxp{number}\n'
        if s.count(anchor) != 1:
            raise ValueError('native endpoint assignment changed')
        s = s.replace(anchor, anchor + '      if(operational_rwu_endpoint_refresh_enabled())fxp=myFun(xp)\n', 1)
    anchor = '\nsubroutine do_RWU_micro('
    if s.count(anchor) != 1:
        raise ValueError('native module procedure anchor changed')
    s = s.replace(anchor, '\n' + GETTER + 'subroutine do_RWU_micro(', 1)
    p.write_text(s)
