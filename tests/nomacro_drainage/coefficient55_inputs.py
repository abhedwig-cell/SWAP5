"""Finite related coefficient compositions from retained original-derived input bytes."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
D='0ad68ada1cc47b0a083e999d8452d0f04ff8fcdd'
STEM='COEFFICIENT55_ORIGINAL_INITIALIZATION_DERIVED_INPUTS_AND_FRONTEND_GAP_RAW_V1'
H=lambda raw:hashlib.sha256(raw).hexdigest()
PLAN=[
 ('groundwater-implicit-numerical-mean2',dict(SWKIMPL=1,SWHEA=1,SWCALT=2,SWKMEAN=2),1),
 ('closed-constant-explicit-mean1',dict(SWKIMPL=0,SWHEA=0,SWCALT=1,SWKMEAN=1),6),
 ('closed-analytical-implicit-mean6',dict(SWKIMPL=1,SWHEA=1,SWCALT=1,SWKMEAN=6),6),
 ('closed-numerical-explicit-mean3',dict(SWKIMPL=0,SWHEA=1,SWCALT=2,SWKMEAN=3),6),
 ('closed-constant-implicit-mean4',dict(SWKIMPL=1,SWHEA=0,SWCALT=1,SWKMEAN=4),6),
 ('groundwater-explicit-numerical-mean5',dict(SWKIMPL=0,SWHEA=1,SWCALT=2,SWKMEAN=5),1),
]

def create(output):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();output.mkdir()
 with ExitStack() as stack:
  a=Archive(GitArchiveSource(R,D),STEM,stack);report=json.loads(a.get('coefficient55-original-init-v1/RESULT.json'));context=next(v for v in report['contexts'] if v['driver_optimization']=='O0' and v['role']=='derived_external_coefficients')
  prefix='coefficient55-original-init-v1/O0-derived_external_coefficients/';inputs={name:a.get(prefix+name) for name in context['input_inventory']};assert all(H(raw)==context['input_inventory'][name] for name,raw in inputs.items())
  archive_sha=a.record['sha256']
 hupsel=(R/'reference/swap-4.3.1/projects/1.hupselbrook/swap.swp').read_bytes();temperature={}
 for key in ['TAMPLI','TMEAN','TIMREF','DDAMP']:
  matches=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',hupsel.decode('cp1252'));assert len(matches)==1;temperature[key]=matches[0].strip()
 result=dict(status='CONTROLLED_ORIGINAL_COEFFICIENT_COMPOSITIONS_INPUTS_ONLY_NOT_RUNTIME_QUALIFIED',actual_factory=head,source_data=D,source_archive=STEM,source_archive_sha256=archive_sha,source_prefix=prefix,original_input_inventory=context['input_inventory'],original_hupsel_swp_sha256=H(hupsel),retained_original_analytical_parameters=temperature,synthetic_software_compositions=True,historical_field_calibration_claimed=False,model_days=0,excluded_tillage9_model_periods=0,rows=[])
 for name,selectors,bottom in PLAN:
  work=output/name;work.mkdir()
  for filename,raw in inputs.items():dest=work/filename;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
  text=inputs['swap.swp'].decode('cp1252')
  for key,value in selectors.items():
   text,count=re.subn(r'(?mi)^(\s*'+key+r'\s*=\s*)[+-]?\d+\b',lambda m:m[1]+str(value),text);assert count==1,key
  if selectors['SWHEA']==1 and selectors['SWCALT']==1:
   for key,value in temperature.items():
    assert not re.search(r'(?mi)^\s*'+key+r'\s*=',text);text+='\n'+key+' = '+value+'\n'
  (work/'swap.swp').write_bytes(text.encode('cp1252'))
  crop_changes={}
  if (selectors['SWHEA'],selectors['SWCALT'])!=(1,2):
   # Original physical oxygen2 requires numerical heat. These explicitly
   # controlled alternative-thermal inputs select original oxygen0 instead;
   # this is a declared physical option, never an automatic runtime fallback.
   for crop in work.glob('*.crp'):
    raw=crop.read_bytes();body,count=re.subn(r'(?mi)^(\s*SWOXYGEN\s*=\s*)2\b',r'\g<1>0',raw.decode('cp1252'));assert count==1
    crop.write_bytes(body.encode('cp1252'));crop_changes[crop.name]=dict(selector='SWOXYGEN',before=2,after=0,original_sha256=H(raw),controlled_sha256=H(crop.read_bytes()),reason='Explicit original oxygen0 software composition; oxygen2 without numerical heat remains an original refusal, not a migrated feature')
  if bottom==6:(work/'swap.bbc').write_bytes(b'* Controlled original closed-boundary composition; not a new field dataset.\nSWBOTB = 6\n')
  inventory={p.relative_to(work).as_posix():H(p.read_bytes()) for p in work.rglob('*') if p.is_file()}
  assert all(inventory[k]==digest for k,digest in context['input_inventory'].items() if k not in ['swap.swp','swap.bbc'] and k not in crop_changes)
  result['rows'].append(dict(name=name,selectors=selectors,bottom=bottom,inventory=inventory,coefficient_arrays_and_scalar_files_unchanged=True,original_weather_bytes_unchanged=True,crop_changes=crop_changes,original_crop_bytes_unchanged=not crop_changes))
 (output/'SOURCE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=create(a.output);print(q['status'],len(q['rows']),flush=True)
