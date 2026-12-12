"""Declared synthetic boundary compositions of unchanged qualified tillage inputs."""
from pathlib import Path
from contextlib import ExitStack
from datetime import date,timedelta
import argparse,hashlib,json,re,subprocess,sys
SHA=lambda b:hashlib.sha256(b).hexdigest()
DATA='4b766e43e8164988397745205494bf07850c6162'

def boundary(kind,start):
 dates=[(start+timedelta(days=n)).isoformat() for n in (0,9,19,34)]
 lines=['* Explicitly synthetic software controls; no historical field calibration.',f'SWBOTB = {kind}']
 if kind==2:lines += ['SW2 = 2','DATE2 QBOT2',*[f'{d} {v:.6f}' for d,v in zip(dates,[-.02,.01,-.01,0.0])],'* End of table']
 elif kind==3:lines += ['SWBOTB3IMPL = 0','SHAPE_3 = 1.0','HDRAIN = -100.0','RIMLAY = 1000.0','SWBOTB3RESVERT = 0','SW3 = 2','DATE3 HAQUIF',*[f'{d} {v:.6f}' for d,v in zip(dates,[-120.0,-130.0,-110.0,-120.0])],'* End of table','SW4 = 0']
 elif kind==4:lines += ['SWQHBOT = 2','QTAB HTAB','-0.005000 -50.0','-0.010000 -100.0','-0.020000 -300.0','* End of table']
 elif kind==5:lines += ['DATE5 HBOT5',*[f'{d} {v:.6f}' for d,v in zip(dates,[500.0,480.0,520.0,500.0])],'* End of table']
 elif kind==8:lines += ['HPLATE = -10.0']
 else:assert kind in (6,7)
 return ('\n'.join(lines)+'\n').encode('ascii')

def main():
 p=argparse.ArgumentParser();p.add_argument('--repository',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();R=a.repository.resolve()
 sys.path.insert(0,str(R/'tests/nomacro_drainage'))
 from optional_selector33_archives import Archive
 from frost_boundary_git_archive import GitArchiveSource
 assert a.output.is_dir() and not list(a.output.iterdir())
 actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();rows=[]
 with ExitStack() as stack:
  source=Archive(GitArchiveSource(R,DATA),'TILLAGE47_WINDOWS_O2_HOST_COHORT_RAW_V1',stack)
  seeds=[f'model{m}-redist{r}-calendar-depths5' for m in (1,2,3) for r in (1,2)]+['model3-redist2-calendar-depths5-future']
  for seed in seeds:
   prefix='work/tillage47-inputs-v1/'+seed+'/';files={name.removeprefix(prefix):source.get(name) for name in source.names if name.startswith(prefix)};assert files and 'swap.swp' in files and 'swap.bbc' in files
   text=files['swap.swp'].decode('cp1252');match=re.search(r"(?mi)^[ \t]*TSTART[ \t]*=[ \t]*'?([0-9]{4}-[0-9]{2}-[0-9]{2})",text);assert match;start=date.fromisoformat(match[1])
   assert re.search(r'(?mi)^[ \t]*SWDRA[ \t]*=[ \t]*1\b',text) and re.search(r'(?mi)^[ \t]*SWBBCFILE[ \t]*=[ \t]*1\b',text) and re.search(r'(?mi)^[ \t]*SWMACRO[ \t]*=[ \t]*0\b',text)
   rapid=re.findall(r'(?mi)^[ \t]*SWDRRAP[ \t]*=[ \t]*([01])\b',text);assert rapid in ([],['0']),'Original reader excludes rapid drainage with drainage off; do not silently change a selected option'
   for drain in (0,1):
    for bottom in range(1,9):
     case=seed+f'-drain{drain}-bottom{bottom}';out=a.output/case;out.mkdir();changed,n=re.subn(r'(?mi)(^[ \t]*SWDRA[ \t]*=[ \t]*)1\b',lambda m:m[1]+str(drain),text);assert n==1
     actual_files=dict(files);actual_files['swap.swp']=changed.encode('cp1252')
     if bottom!=1:actual_files['swap.bbc']=boundary(bottom,start)
     for name,raw in actual_files.items():
      target=out/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
     differences=[name for name in files if actual_files[name]!=files[name]];assert set(differences)<={'swap.swp','swap.bbc'}
     inherited=drain==1 and bottom==1
     if inherited:assert actual_files==files
     rows.append(dict(case=case,original47_seed=seed,drainage=drain,bottom=bottom,creation_role=('UNCHANGED_QUALIFIED47_INPUT_NO_NEW_PERIOD_SELECTED' if inherited else 'NEW_BOUNDARY_COMPOSITION_NOT_HOST_QUALIFIED'),original47_host_data=DATA,original47_input_prefix=prefix,changed_files=differences,inventory={name:SHA(raw) for name,raw in actual_files.items()}))
 assert len(rows)==112 and sum(v['creation_role'].startswith('UNCHANGED') for v in rows)==7
 record=dict(status='CREATED_DECLARED_SYNTHETIC_BOUNDARY_COMPOSITIONS_NOT_HOST_QUALIFIED',actual_creation_HEAD=actual,actual_factory_file=str(Path(__file__).resolve()),actual_factory_sha256=SHA(Path(__file__).read_bytes()),reference_input_data=DATA,rows=rows,new_unqualified_compositions=105,unchanged_qualified47_inputs=7,source_only_input_creation_compilers=0,source_only_input_creation_model_executions=0,old_model_periods_reexecuted=0,new_boundary_values_synthetic_not_authentic_field_data=True,tillage_soil_weather_crop_and_other_files_not_retuned=True,physical_reference='tillage-density-hydraulic-reference38-v1',reader_authority='reference/swap-4.3.1/b1_11_frost_source/SWAP/readswap.f90:848-991',remaining_scope=['Inline boundary input','Paired head/flux bottom9','Other analytical/tabulated/Cauchy suboptions','Other maximum-horizon compositions'],functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')
 (a.output/'SOURCE.json').write_text(json.dumps(record,indent=2)+'\n');print('DECLARED_SYNTHETIC_BOUNDARY_INPUTS_CREATED_NOT_QUALIFIED',len(rows),105,7,flush=True)

if __name__=='__main__':main()
