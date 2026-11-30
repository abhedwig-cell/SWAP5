"""Explicit existing event-closure policy for original implicit RIA Snow/CDE."""

def input_domain(report):
    from implicit_ria12_state import POLICY
    owner=report.get('implicit_conductivity',{})
    selectors=report['selectors']
    fixed=dict(SWMACRO=0,SWHEA=1,SWCALT=2,SWSNOW=1,SWSOLU=1,SWFROST=0,
               SWKIMPL=1,SWSOPHY=0,SWHYST=0,SWDRA=1,SWBOTB=6)
    return (owner.get('policy')==POLICY and owner.get('implicit_ria12_composition') is True
            and all(selectors.get(k)==v for k,v in fixed.items())
            and selectors.get('SWKMEAN') in range(1,7) and report['boundary']['SWBOTB']==6)


def enabled(project):
    from time_event_closure import POLICY
    if project.time_step_policy!=POLICY or not project.original_output or project.macro:return False
    from experimental_project import inspect
    return input_domain(inspect(project.input_directory,original_output=True))
