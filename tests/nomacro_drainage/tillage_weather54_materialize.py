"""Compose exact retained pulsed rainfall/weather with accepted May tillage inputs."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,re
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
PARENT='58b274617dfe98d53be86a6dfa539da6c3275f85'
H=lambda raw:hashlib.sha256(raw).hexdigest()
WEATHER='RIA12_DETAILED_WEATHER42_COMPONENT_SOURCE_AND_ORIGINAL_CI_CUSTODY_RAW_V1'
SEED='TILLAGE53_ACTIVE_ROOT_INPUT_STRICT_BALANCE_FAILURES_AND_TIGHT_CENSORS_RAW_V5'
SOURCE_PREFIX='actual-builds-and-observer/ria12-weather42-fullhost-nonzero-carry-v1/pulsed-cde-heat-v0/worker/'


def materialize(repository,output):
 output=Path(output);assert output.is_dir() and not list(output.iterdir());rows=[]
 with ExitStack() as stack:
  proof=GitArchiveSource(repository,PARENT);weather=Archive(proof,WEATHER,stack);seed=Archive(proof,SEED,stack)
  assert weather.record['sha256']=='26f720fb786ea1801ea065e56eda957b94274f860c15647488093b5d2b1f92d9' and seed.record['sha256']=='c710e78483d79958d2165dc10429f10f421f37bc8fd1c62de3ad9636a625b078'
  source=weather.get(SOURCE_PREFIX+'swap.swp');text=source.decode('cp1252');cards={}
  for key in ['SWMETDETAIL','SWRAIN','SWDIVIDE','SWETR','METFIL','LAT','LONG','LONG_TZ','RAINFIL']:
   values=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',text);assert len(values)==1,key;cards[key]=values[0].strip()
  assert [cards[k] for k in ['SWMETDETAIL','SWRAIN','SWDIVIDE','SWETR']]==['0','3','1','0']
  names=[cards[key].strip("'") for key in ['METFIL','RAINFIL']]
  assert names==['283.met','hupsel.rain']
  forcing={name:weather.get(SOURCE_PREFIX+name) for name in names}
  assert H(forcing['hupsel.rain'])=='66ea9149d9dabb81754c80375239a7c5237462f2b474a1028db7d9f0333c5316'
  original=json.loads(seed.get('work/t53iv5/SOURCE.json'));assert original['calendar_start']=='2002-05-01' and original['root_drought_control'] is True
  for mode in ['constant','analytical','numerical']:
   before=next(v for v in original['rows'] if v['mode']==mode);root=output/mode;changes=[]
   for name,digest in before['inventory'].items():
    raw=seed.get('work/t53iv5/'+mode+'/'+name);assert H(raw)==digest
    if name=='swap.swp':
     body=raw.decode('cp1252')
     for key,value in cards.items():
      pattern=r'(?mi)^([ \t]*'+key+r'[ \t]*=[ \t]*)([^!\r\n]*)';old=re.findall(pattern,body);assert len(old)<=1,key
      if old:
       previous=old[0][1].strip();body,n=re.subn(pattern,lambda m:m[1]+value+' ',body);assert n==1
      else:
       assert key=='RAINFIL';previous=None;body+='\r\n'+key+' = '+value+'\r\n'
      changes.append(dict(key=key,original_seed_value=previous,exact_retained_source_value=value))
     raw=body.encode('cp1252')
    target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
   for name,raw in forcing.items():(root/name).write_bytes(raw)
   inventory={p.relative_to(root).as_posix():H(p.read_bytes()) for p in root.rglob('*') if p.is_file()}
   rows.append(dict(mode=mode,inventory=inventory,original_accepted_seed_inventory=before['inventory'],changed_cards=changes,original_seed_member_prefix='work/t53iv5/'+mode+'/'))
  result=dict(status='THREE_RETAINED_PULSED_RAIN_TILLAGE_INPUTS_COMPOSED_NOT_ORIGINAL_READER_OR_DYNAMIC_QUALIFICATION',source_ref=PARENT,seed_archive=SEED,seed_archive_sha256=seed.record['sha256'],weather_archive=WEATHER,weather_archive_sha256=weather.record['sha256'],weather_source_prefix=SOURCE_PREFIX,weather_source_swp_sha256=H(source),forcing_files={name:H(raw) for name,raw in forcing.items()},rows=rows,calendar_start='2002-05-01',root_drought_control=True,original_allowed_oxygen_selection_unchanged=True,original_weather_and_rainfall_bytes_unchanged=True,original_weather_and_rainfall_dates_unchanged=True,tillage_dates_and_crop_parameters_unchanged_from_accepted53_seed=True,synthetic_software_composition_not_authentic_historical_case=True,active_tillage_solute_hysteresis_nutrient_macro_and_physical_oxygen2_not_selected=True,excluded_tillage9_model_periods=0,model_executions=0,compiler_executions=0)
  (output/'SOURCE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result
