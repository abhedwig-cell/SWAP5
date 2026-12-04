"""Explicit bounded external-table calendar dispatch; not runtime-qualified."""
import re

def descriptor(selectors,boundary,text):
 if selectors.get('SWSOPHY')!=-1 or selectors.get('SWSOLU') not in (1,2):return None
 def integer(key,default=None):
  rows=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',text)
  if not rows and default is not None:return default
  if len(rows)!=1 or re.fullmatch(r'[+-]?\d+\s*',rows[0]) is None:raise ValueError('Missing/ambiguous external calendar58 '+key)
  return int(rows[0])
 month=integer('SWMONTH');dates=0 if month else integer('SWODAT');npd=integer('NPRINTDAY');period=0 if month else integer('PERIOD')
 flags=re.findall(r'(?mi)^\s*FLPRINTDT\s*=\s*([^!\r\n]+)',text)
 if len(flags)>1:raise ValueError('Ambiguous external calendar58 FLPRINTDT')
 token=flags[0].strip().upper() if flags else '.FALSE.'
 if token not in ('.FALSE.','FALSE','.F.','F','.TRUE.','TRUE','.T.','T'):raise ValueError('Invalid external calendar58 FLPRINTDT')
 perstep=token in ('.TRUE.','TRUE','.T.','T');clock=perstep or npd>1
 if month==0 and dates==0 and npd==1 and period==1 and not perstep:return None
 if month not in (0,1) or dates not in (0,1) or not 1<=npd<=1440 or not 0<=period<=366:raise ValueError('Unqualified external calendar58 selectors')
 if clock and month:raise ValueError('External calendar58 clock/month composition is outside this first batch')
 if perstep and not dates:raise ValueError('First per-step calendar58 selection requires explicit original output dates')
 required=dict(SWMACRO=0,SWTILL=0,SWHYST=0,SWSNOW=0,SWFROST=0,SWDRA=1,SWBR=0,SWMETDETAIL=0,SWCFBS=0,SWHEA=1,SWCALT=2)
 for key,value in required.items():
  if selectors.get(key,0 if key=='SWTILL' else None)!=value:raise ValueError('Unqualified external calendar58 '+key)
 bottom=boundary.get('SWBOTB');kind=selectors['SWSOLU']
 if bottom not in (1,6):raise ValueError('External calendar58 requires bottom1/6')
 if kind==2 and selectors.get('SWKIMPL')!=0:
  from implicit_conductivity_admission import AGE_REFUSAL
  raise ValueError(AGE_REFUSAL)
 if kind==1:
  for key in ('SWSP','SWDC'):
   if selectors.get(key) not in (0,1):raise ValueError('Unqualified external calendar58 CDE '+key)
 fmt=integer('SWCSV',0);precision=integer('NUM_DECIMALS',5) if fmt else None
 if fmt not in (0,1,2,3) or precision is not None and not 5<=precision<=12:raise ValueError('Unqualified external calendar58 output representation')
 identity=('G' if bottom==1 else 'C')+('A' if kind==2 else 'C')+('C' if clock else 'I')
 return dict(kind='age' if kind==2 else 'groundwater_cde' if bottom==1 else 'closed_cde',input_domain=(5802 if clock else 5801) if kind==2 else (5804 if clock else 5803),native_codec='S5'+identity+'058',input_tag='S5CFXA58' if kind==2 else 'S5CFXC58',physical_state_owner='existing-original-AGE' if kind==2 else 'existing-original-CDE',calendar_state_owner='existing-original-AGE-calendar' if kind==2 else 'existing-original-CDE-clock' if clock else 'existing-original-CDE-interval',clock=clock,perstep=perstep,month=month,dates=dates,nprintday=npd,requested_period=period,new_physical_store=False,physical_equations_changed=False)


def selection(project):
 if not getattr(project,'original_output',False) or project.macro or not project.input_directory:return None
 from external_coefficients55 import selection as inputs
 q=inputs(project.input_directory,original_output=project.original_output)
 if q is None:return None
 from pathlib import Path
 return descriptor(q['selectors'],dict(SWBOTB=q['bottom']),(Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252'))

# NEVER MERGE external coefficient source ownership negative
