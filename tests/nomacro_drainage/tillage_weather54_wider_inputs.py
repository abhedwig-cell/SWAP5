"""Finite mixed-context batch from retained inputs; no historical calibration.

Weather/rainfall bytes and dates remain literal. Bottom1 translates the retained
groundwater calendar to cover the software test start. Other bottom controls are
the previously explicit boundary48 software examples. CF1 is an explicitly
synthetic constant factor, permitted by the original CFTB reader.
"""
from contextlib import ExitStack
from datetime import date
from pathlib import Path
import hashlib,json,re,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage48_inputs import boundary

DATA='ee97393949560d55f3ef8bc5d3d3b1a2586a7482'
PULSED='TILLAGE54_WINDOWS_CONSTANT_PULSED_ROOT_NATIVE_PUBLIC_RAW_V3'
HOURLY='TILLAGE53_ACTIVE_ROOT_INPUT_STRICT_BALANCE_FAILURES_AND_TIGHT_CENSORS_RAW_V5'
H=lambda raw:hashlib.sha256(raw).hexdigest()


def assignment(text,key,value):
 text,n=re.subn(r'(?mi)^([ \t]*'+re.escape(key)+r'[ \t]*=[ \t]*)[^!\r\n]+',lambda m:m[1]+str(value)+' ',text)
 assert n==1,key
 return text


def bottom_input(seed,kind,start):
 if kind!=1:return boundary(kind,start),None
 text=seed.decode('cp1252')
 first=re.search(r'(?m)^\s*(\d{4}-\d{2}-\d{2})\s+[+-]?[\d.]',text)
 assert first
 delta=start-date.fromisoformat(first[1])
 shifted=re.sub(r'\b\d{4}-\d{2}-\d{2}\b',lambda m:(date.fromisoformat(m[0])+delta).isoformat(),text)
 return shifted.encode('cp1252'),dict(original_first_date=first[1],translated_first_date=start.isoformat(),days=delta.days,groundwater_values_unchanged=True)


def materialize(repository,output):
 repository,output=Path(repository),Path(output)
 assert output.is_dir() and not list(output.iterdir())
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repository).decode().strip()
 rows=[]
 with ExitStack() as stack:
  proof=GitArchiveSource(repository,DATA)
  pulsed=Archive(proof,PULSED,stack);hourly=Archive(proof,HOURLY,stack)
  assert pulsed.record['sha256']=='b91c0857a6835fbde7083f73214104a581c5586096250349d378056207717e33'
  assert hourly.record['sha256']=='c710e78483d79958d2165dc10429f10f421f37bc8fd1c62de3ad9636a625b078'
  fixtures={}
  for forcing,archive,prefix in [('pulsed',pulsed,'work/t54iv1/'),('hourly',hourly,'work/t53iv5/')]:
   source=json.loads(archive.get(prefix+'SOURCE.json'))
   for row in source['rows']:
    files={name:archive.get(prefix+row['mode']+'/'+name) for name in row['inventory']}
    assert all(H(files[n])==d for n,d in row['inventory'].items())
    fixtures[forcing,row['mode']]=files
  specs=[]
  for forcing_index,forcing in enumerate(['pulsed','hourly']):
   for bbc in [0,1]:
    for bottom in range(1,9):
     mode=['constant','analytical','numerical'][(bottom+bbc+forcing_index)%3]
     division=(bottom+forcing_index)%2
     if (forcing,bbc,bottom)==('hourly',0,6):division=0
     specs.append(dict(case=forcing+'-bbc'+str(bbc)+'-bottom'+str(bottom),forcing=forcing,mode=mode,bottom=bottom,bbc=bbc,drainage=(bottom+bbc)%2,division=division,evapotranspiration=0,n_model=1+(bottom+bbc)%3,redistribution=1+(bottom+bbc+forcing_index)%2))
  for bbc in [0,1]:
   specs.append(dict(case='reference-et-pulsed-bbc'+str(bbc),forcing='pulsed',mode='constant',bottom=6 if bbc==0 else 7,bbc=bbc,drainage=bbc,division=0,evapotranspiration=1,n_model=3,redistribution=2))
  for spec in specs:
   files=dict(fixtures[spec['forcing'],spec['mode']]);before=dict(files)
   text=files['swap.swp'].decode('cp1252')
   start=date.fromisoformat(re.search(r'(?mi)^\s*TSTART\s*=\s*(\d{4}-\d{2}-\d{2})',text)[1])
   new_boundary,translation=bottom_input(files['swap.bbc'],spec['bottom'],start)
   for key,value in [('SWBBCFILE',spec['bbc']),('SWDRA',spec['drainage']),('SWDIVIDE',spec['division']),('SWETR',spec['evapotranspiration']),('i_n_model',spec['n_model']),('iRedist',spec['redistribution'])]:text=assignment(text,key,value)
   if spec['bbc']:files['swap.bbc']=new_boundary
   else:
    begin=re.search(r'(?mi)^\s*SWBOTB\s*=',text).start()
    end=re.search(r'(?mi)^\* End of input file \.bbc[^\r\n]*',text[begin:])
    assert end
    text=text[:begin]+new_boundary.decode('cp1252')+'\r\n* End of input file .bbc'+text[begin+end.end():]
   files['swap.swp']=text.encode('cp1252')
   if spec['evapotranspiration']:
    crop=assignment(files['grass.crp'].decode('cp1252'),'SWCF',1)
    assert not re.search(r'(?mi)^\s*CFTB\s*=',crop)
    crop+='\r\n* Synthetic software factor; not a historical calibration.\r\nCFTB =\r\n0.0 1.0\r\n2.0 1.0\r\n* End of table\r\n'
    files['grass.crp']=crop.encode('cp1252')
   assert all(files[n]==raw for n,raw in before.items() if n not in ['swap.swp','swap.bbc','grass.crp'])
   target=output/spec['case']
   for name,raw in files.items():
    path=target/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
   rows.append(dict(spec,inventory={n:H(raw) for n,raw in files.items()},seed_inventory={n:H(raw) for n,raw in before.items()},bottom1_calendar_translation=translation,synthetic_CFTB_constant_1=bool(spec['evapotranspiration']),changed_files=[n for n in files if files[n]!=before[n]]))
 assert len(rows)==34
 result=dict(status='34_NEW_WEATHER_BOUNDARY54_SOFTWARE_COMPOSITIONS_NOT_ORIGINAL_READER_OR_HOST_QUALIFIED',actual_materializer=head,source_data=DATA,rows=rows,original_weather_and_rainfall_bytes_and_dates_unchanged=True,soil_and_tillage_coefficients_unchanged=True,model_and_redistribution_selectors_explicitly_varied=True,synthetic_software_inputs_not_historical_calibration=True,excluded_tillage9_model_periods=0,model_executions=0,compiler_executions=0,reference_et_original_dispatch='ReadSWAP forces daily weather for SWETR1; full crop reader requires SWCF1',remaining_inactive_selector_normalization='Original SWMETDETAIL is ignored with SWETR1; noncanonical input spelling not yet qualified')
 (output/'SOURCE.json').write_text(json.dumps(result,indent=2)+'\n')
 return result
