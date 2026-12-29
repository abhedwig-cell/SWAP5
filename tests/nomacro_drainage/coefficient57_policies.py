"""Explicit selection of existing numerical policies for the new process batch."""
def policies(inputs):
    from experimental_project import inspect
    from external_coefficients55 import POLICY
    from coefficient56_sorption_polish import POLICY as SORPTION
    from coefficient55_water_polish import POLICY as CLOSED
    from coefficient55_affine_polish import POLICY as AFFINE
    report=inspect(inputs,original_output=True);s=report['selectors']
    assert s['SWSOPHY']==-1 and s.get('SWTILL',0)==0 and s['SWSOLU'] in (1,2)
    soil=SORPTION if s['SWSOLU']==1 and s['SWSP']==1 else POLICY
    water='strict-water-always-polish-v1'
    if report['boundary']['SWBOTB']==6 and s['SWKIMPL']==0:
        water=AFFINE if s['SWHEA']==0 else CLOSED
    return soil,water
