"""External-table AGE and prescribed-groundwater CDE composition contract.

Existing AGE/CDE and groundwater providers own all physical state. These codes
distinguish their native shapes from admitted water55 and closed CDE56.
"""


def descriptor(selectors, boundary, text):
    from coefficient58_calendar import descriptor as calendar_descriptor
    calendar=calendar_descriptor(selectors,boundary,text)
    if calendar is not None:return calendar
    kind = selectors.get('SWSOLU')
    bottom = boundary.get('SWBOTB')
    if kind != 2 and not (kind == 1 and bottom == 1):
        return None
    required = dict(SWMACRO=0, SWTILL=0, SWSOPHY=-1, SWHYST=0,
                    SWSNOW=0, SWFROST=0, SWDRA=1, SWBR=0,
                    SWMETDETAIL=0, SWCFBS=0, SWMONTH=0, SWODAT=0)
    for key, value in required.items():
        if selectors.get(key, 0 if key == 'SWTILL' else None) != value:
            raise ValueError('Unsupported external coefficient/process57: ' + key)
    if bottom not in (1, 6):
        raise ValueError('External coefficient/process57 requires bottom1/6')
    if kind == 2 and selectors.get('SWKIMPL') != 0:
        from implicit_conductivity_admission import AGE_REFUSAL
        raise ValueError(AGE_REFUSAL)
    if bottom == 1 and (selectors.get('SWHEA'), selectors.get('SWCALT')) != (1, 2):
        raise ValueError('External coefficient/process57 groundwater requires numerical heat1/2')
    from experimental_project import one
    for key in ('NPRINTDAY', 'PERIOD'):
        if int(one(text, key, r'[+-]?\d+')) != 1:
            raise ValueError('External coefficient/process57 requires dense daily ' + key)
    flags = __import__('re').findall(r'(?mi)^\s*FLPRINTDT\s*=\s*([^!\r\n]+)', text)
    if len(flags) > 1 or flags and flags[0].strip().upper() not in ('.FALSE.', 'FALSE', '.F.', 'F'):
        raise ValueError('External coefficient/process57 excludes perstep output')
    if kind == 1:
        for key in ('SWSP', 'SWDC'):
            if selectors.get(key) not in (0, 1):
                raise ValueError('Unsupported external coefficient/process57 CDE ' + key)
    return dict(kind='age' if kind == 2 else 'groundwater_cde',
                input_domain=5701 if kind == 2 else 5702,
                native_codec='S5CFA057' if kind == 2 else 'S5CFG057',
                input_tag='S5CFXA57' if kind == 2 else 'S5CFXG57',
                physical_state_owner='existing-original-AGE' if kind == 2 else 'existing-original-groundwater-CDE',
                new_physical_store=False, physical_equations_changed=False)


def selection(project):
    if not project.input_directory or getattr(project, 'macro', False):
        return None
    from external_coefficients55 import selection as coefficient_selection
    from pathlib import Path
    q = coefficient_selection(project.input_directory, original_output=getattr(project, 'original_output', True))
    if q is None:
        return None
    return descriptor(q['selectors'], {'SWBOTB': q['bottom']},
                      (Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252'))
