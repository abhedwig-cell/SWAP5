"""Explicit policy selection for the genuinely changed calendar interfaces."""
def policies(inputs):
 from experimental_project import inspect
 from external_coefficients55 import POLICY
 from coefficient58_cde_source import POLICY as CDE
 from coefficient55_water_polish import POLICY as CLOSED
 from coefficient58_water_clock import POLICY as CLOCK
 from coefficient58_calendar import descriptor
 from pathlib import Path
 report=inspect(inputs,original_output=True);q=descriptor(report['selectors'],report['boundary'],(Path(inputs)/'swap.swp').read_text(encoding='cp1252'))
 if q is None:raise ValueError('No selected external calendar58 case')
 water='strict-water-always-polish-v1'
 if report['boundary']['SWBOTB']==6:water=CLOCK if q['kind']=='age' and q['clock'] else CLOSED
 return POLICY if q['kind']=='age' else CDE,water
