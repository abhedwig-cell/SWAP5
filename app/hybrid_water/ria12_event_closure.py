"""Explicit existing event-closure policy for original implicit RIA Snow/CDE."""

def input_domain(report):
    from implicit_ria12_state import POLICY
    from ria12_active_state import POLICY as ACTIVE_POLICY
    owner=report.get('implicit_conductivity',{})
    selectors=report['selectors']
    fixed=dict(SWMACRO=0,SWHEA=1,SWSNOW=1,SWSOLU=1,SWFROST=0,
               SWKIMPL=1,SWSOPHY=0,SWHYST=0,SWDRA=1,SWBOTB=6)
    return (owner.get('policy') in (POLICY,ACTIVE_POLICY) and owner.get('implicit_ria12_composition') is True
            and all(selectors.get(k)==v for k,v in fixed.items())
            and (selectors.get('SWCALT')==2 or
                 owner.get('policy')==ACTIVE_POLICY and selectors.get('SWCALT')==1)
            and selectors.get('SWKMEAN') in range(1,7) and report['boundary']['SWBOTB']==6)


def enabled(project):
    from time_event_closure import POLICY
    if project.time_step_policy!=POLICY or not project.original_output or project.macro:return False
    from experimental_project import inspect
    return input_domain(inspect(project.input_directory,original_output=True))


def head_parent(source,project):
    """Invert only the existing terminal guard before the whole-parent comparison."""
    if not enabled(project):return source
    anchor=b'   use hybrid_day_window, only: budget_enabled, budget_step, budget_total, budget_start, budget_retries\n'
    addition=(b'   use hybrid_terminal_water_receipt, only: terminal_water_residual\n'
              b'   use variables, only: tcum\n')
    if source.count(anchor+addition)!=1:raise ValueError('Foreign RIA event terminal receipt imports')
    source=source.replace(anchor+addition,anchor,1)
    anchor=b'         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
    addition=(b'\n         if(tcum+dt>=1d0-1d-8)then\n'
              b'            if(abs(terminal_water_residual())>1d-10)flnonconv=.true.\n'
              b'         end if')
    if source.count(anchor+addition)!=1:raise ValueError('Foreign RIA event terminal water guard')
    return source.replace(anchor+addition,anchor,1)
