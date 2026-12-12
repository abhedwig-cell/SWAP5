"""Restore exact original-accepted hourly inputs, preserving their software roles."""
from contextlib import ExitStack
from pathlib import Path
from datetime import date
import hashlib,json,re
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
DATA='53a81e20bf907ef07162db2631072dd7f2d8e2fc'
H=lambda raw:hashlib.sha256(raw).hexdigest()

def materialize(repository,output,calendar_start=None,root_drought=False):
 assert type(root_drought) is bool
 output=Path(output);assert output.is_dir() and not list(output.iterdir());rows=[]
 specs=[('constant','TILLAGE53_ORIGINAL_HOURLY_READER_INPUTS_FAILURES_AND_ZERO_DAY_ACCEPTANCE_RAW_V1','evidence/tillage53-original-hourly-tillage-reader-v5/RESULT.json','work/t53origiv5/O0-constant/'),('analytical','TILLAGE53_ORIGINAL_HOURLY_READER_FIVE_ADDITIONAL_ZERO_DAY_ACCEPTANCES_RAW_V2','evidence/tillage53-original-hourly-tillage-reader-v6/RESULT.json','work/t53origiv6/O0-analytical/'),('numerical','TILLAGE53_ORIGINAL_HOURLY_READER_FIVE_ADDITIONAL_ZERO_DAY_ACCEPTANCES_RAW_V2','evidence/tillage53-original-hourly-tillage-reader-v6/RESULT.json','work/t53origiv6/O0-numerical/')]
 with ExitStack() as stack:
  weather_stem='RIA12_DETAILED_WEATHER42_COMPONENT_SOURCE_AND_ORIGINAL_CI_CUSTODY_RAW_V1'
  weather=Archive(GitArchiveSource(repository,'7292fd16383dbcee11486167006eb3e21c723d92'),weather_stem,stack)
  member='actual-builds-and-observer/ria12-weather42-fullhost-nonzero-carry-v1/hourly-cde-heat-v0/worker/grass.crp'
  crop=weather.get(member);values=re.findall(r'(?mi)^\s*SWINTER\s*=\s*([^!\r\n]+)',crop.decode('cp1252'));assert len(values)==1 and values[0].strip()=='0'
  drought=re.findall(r'(?mi)^\s*SWDMI2RD\s*=\s*([^!\r\n]+)',crop.decode('cp1252'));assert len(drought)==1 and drought[0].strip()=='2'
  drought_parameters={}
  for key in ['RRIMIN','EXTENTCRIT']:
   values=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',crop.decode('cp1252'));assert len(values)==1
   drought_parameters[key]=values[0].strip();assert float(drought_parameters[key])==0.2
  for mode,stem,record,prefix in specs:
   archive=Archive(GitArchiveSource(repository,DATA),stem,stack);q=json.loads(archive.get(record));case=next(v for v in q['records'] if v['optimization']=='O0' and v['mode']==mode)
   assert case['original_reader_accepted'] and case['original_density_observations']==35
   for name,digest in case['input_inventory'].items():
    raw=archive.get(prefix+name);assert H(raw)==digest
    if Path(name).suffix.lower()=='.crp':
     text,n=re.subn(r'(?mi)^([ \t]*SWINTER[ \t]*=[ \t]*)[^!\r\n]+',lambda m:m[1]+'0 ',raw.decode('cp1252'));assert n==1;raw=text.encode('cp1252')
     if root_drought:
      text,n=re.subn(r'(?mi)^([ \t]*SWDMI2RD[ \t]*=[ \t]*)[^!\r\n]+',lambda m:m[1]+'2 ',text);assert n==1;raw=text.encode('cp1252')
      for key,value in drought_parameters.items():
       assert not re.search(r'(?mi)^\s*'+key+r'\s*=',text)
       text+='\r\n'+key+' = '+value+'\r\n'
      raw=text.encode('cp1252')
    if calendar_start is not None and Path(name).suffix.lower() in ('.swp','.bbc','.dra','.crp'):
     delta=date.fromisoformat(calendar_start)-date(2002,1,1)
     raw=re.sub(r'\b\d{4}-\d{2}-\d{2}\b',lambda m:(date.fromisoformat(m[0])+delta).isoformat(),raw.decode('cp1252')).encode('cp1252')
    target=output/mode/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
   inventory={p.relative_to(output/mode).as_posix():H(p.read_bytes()) for p in (output/mode).rglob('*') if p.is_file()}
   rows.append(dict(mode=mode,inventory=inventory,original_accepted_seed_inventory=case['input_inventory'],source_archive=stem,source_prefix=prefix,original_reader_binary_producer=case['actual_original_binary_producer']))
 q=dict(status='THREE_ORIGINAL_HOURLY_TILLAGE_INPUTS_COMPOSED_WITH_RETAINED_VALID_INTERCEPTION',data=DATA,rows=rows,calendar_start=calendar_start or '2002-01-01',root_drought_control=root_drought,absolute_retained_weather_bytes_unchanged=True,relative_management_and_crop_dates_shifted=calendar_start is not None,interception_source=dict(data='7292fd16383dbcee11486167006eb3e21c723d92',archive=weather_stem,member=member,sha256=H(crop),SWINTER=0,selected_SWDMI2RD=2 if root_drought else 'unchanged from seed',retained_SWDMI2RD=2),original_allowed_oxygen_selection_unchanged=True,changed_composition_requires_own_original_initialization=True,synthetic_software_composition_not_authentic_historical_case=True,model_executions=0,compiler_executions=0)
 q['retained_drought_parameters']=drought_parameters if root_drought else None
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');return q
