"""Use accepted policies, with an explicit closed CDE clock composition."""
def policies(inputs):
 from coefficient58_policies import policies as previous
 from coefficient58_calendar import descriptor
 from experimental_project import inspect
 from pathlib import Path
 q=inspect(inputs,original_output=True);calendar=descriptor(q['selectors'],q['boundary'],(Path(inputs)/'swap.swp').read_text(encoding='cp1252'))
 soil,water=previous(inputs)
 if calendar is None or calendar.get('calendar59') is not True:raise ValueError('No selected clock/month59 case')
 if calendar['kind']=='closed_cde':
  from coefficient59_cde_water_clock import POLICY
  water=POLICY
 return soil,water
