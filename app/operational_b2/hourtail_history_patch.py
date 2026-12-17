"""Frozen-copy additive hour-boundary step-history repair; opt-in false."""
from pathlib import Path


def owned(path):
    p = Path(path)
    if p.is_symlink() or p.stat().st_nlink != 1:
        raise ValueError('independent frozen copy required')
    for parent in p.parents:
        if (parent / '.git').exists() or parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)():
            raise ValueError('repository/linked ancestor refused')
    return p


def once(text, anchor, replacement):
    if text.count(anchor) != 1:
        raise ValueError('hourtail anchor changed: ' + anchor[:70])
    return text.replace(anchor, replacement, 1)


def patch_dispatch(path, enabled=False):
    p = owned(path)
    t = p.read_text()
    if 'observe_hourtail_clip' in t:
        raise ValueError('hourtail already patched')
    anchor = 'subroutine operational_b2_apply_trial()\n'
    t = once(t, anchor, anchor + ' use mod_operational_b2_hourtail_history,only:observe_hourtail_clip\n')
    anchor = ' real(real64)::unused_ground(4)\n'
    t = once(t, anchor, anchor + ' real(real64)::hourtail_proposal_dt\n')
    anchor = ' dt=min(dt,(sum(met(1:2,index))-clock)/86400d0)\n'
    flag = '.true.' if enabled else '.false.'
    t = once(t, anchor, ' hourtail_proposal_dt=dt\n' + anchor +
             f' call observe_hourtail_clip({flag},t1900,hourtail_proposal_dt,dt)\n')
    anchor = '  write(u,\'(a)\')\'"whole_caloric_qualified":false}\'\n'
    mode = 'RESTORE_ACCEPTED_HOURTAIL_NATIVE_PROPOSAL' if enabled else 'ORIGINAL_CLIPPED_STEP_HISTORY'
    t = once(t, anchor, f'  write(u,\'(a)\')\'"time_step_history":"{mode}",\'\n' + anchor)
    p.write_text(t)


def patch_timecontrol(path):
    p = owned(path)
    t = p.read_text()
    if 'recover_hourtail_history' in t:
        raise ValueError('hourtail already patched')
    anchor = '   use MOD_timer\n'
    t = once(t, anchor, anchor + '   use mod_operational_b2_hourtail_history,only:reset_hourtail_history,block_hourtail_history,recover_hourtail_history\n')
    anchor = '   real(8)              :: dtEvent\n'
    t = once(t, anchor, anchor + '   real(8)              :: hourtail_accepted_dt,hourtail_start\n')
    anchor = '   case (1)\n\n! === initialization'
    t = once(t, anchor, '   case (1)\n      call reset_hourtail_history()\n\n! === initialization')
    anchor = '   case (3)\n! === next time step'
    t = once(t, anchor, '   case (3)\n      hourtail_accepted_dt=dt;hourtail_start=t1900\n! === next time step')
    anchor = '! 2.7  maximum size of time interval (dtEvent)\n'
    t = once(t, anchor, '      call recover_hourtail_history(hourtail_start,hourtail_accepted_dt,dt,dtmax,swsolve==1.and.numbit<MaxIt)\n\n' + anchor)
    anchor = '   case (5)\n\n      ! === reduce time step'
    t = once(t, anchor, '   case (5)\n      call block_hourtail_history(t1900)\n\n      ! === reduce time step')
    p.write_text(t)
