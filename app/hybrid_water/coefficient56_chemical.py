"""Explicit external-table/CDE domain; existing CDE owns physical state."""
MAGIC=b'S5CF0056'
TAG=b'S5CFX056'
DOMAIN=56


def enabled(project):
    if not getattr(project,'solute',False):return False
    from external_coefficients55 import enabled as coefficient_enabled
    return coefficient_enabled(project)


def require_selection(selectors,boundary,text):
    required=dict(SWMACRO=0,SWTILL=0,SWSOPHY=-1,SWSOLU=1,SWHYST=0,
                  SWSNOW=0,SWFROST=0,SWDRA=1,SWBR=0,SWMETDETAIL=0,
                  SWCFBS=0,SWMONTH=0,SWODAT=0)
    for key,value in required.items():
        if selectors.get(key,0 if key=='SWTILL' else None)!=value:
            raise ValueError('Unqualified external coefficient/CDE56 composition: '+key)
    if boundary.get('SWBOTB')!=6:
        raise ValueError('External coefficient/CDE56 first scope requires closed bottom6')
    for key in ('SWSP','SWDC'):
        if selectors.get(key) not in (0,1):
            raise ValueError('Missing/unsupported original CDE56 selector: '+key)
    from experimental_project import one
    for key in ('NPRINTDAY','PERIOD'):
        if int(one(text,key,r'[+-]?\d+'))!=1:
            raise ValueError('External coefficient/CDE56 requires dense daily output: '+key)
    return dict(native_codec=MAGIC.decode(),input_domain=DOMAIN,
                physical_state_owner='existing-original-dense-daily-CDE',
                static_coefficient_inputs_compared_never_restored=True,
                new_physical_store=False,physical_equations_changed=False)

# NEVER MERGE external coefficient source ownership negative
