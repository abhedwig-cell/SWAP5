"""Labelled explicit bare-water fixtures; no historical matrix is invented."""
from pathlib import Path
import argparse,csv,hashlib,io,json,re,struct,subprocess,sys
from datetime import date,timedelta
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from mean7_table60 import grid,describe
H=lambda b:hashlib.sha256(b).hexdigest()


def control(text,key,value):
 pattern=r'(?mi)^([ \t]*'+re.escape(key)+r'[ \t]*=[ \t]*)([^!\r\n]+)'
 if not re.search(pattern,text):
  if key not in ('SWTILL','NUM_DECIMALS','FLPRINTDT'):raise ValueError('Missing actual parent selector: '+key)
  return text+'\n'+key+' = '+value+'\n'
 result,n=re.subn(pattern,lambda m:m[1]+value+' ',text)
 if n!=1:raise ValueError('Ambiguous actual parent selector: '+key)
 return result


def make(output):
 assert output.is_dir() and not list(output.iterdir())
 source=R/'reference/swap-4.3.1/projects/1.hupselbrook';original={p.relative_to(source).as_posix():p.read_bytes() for p in source.rglob('*') if p.is_file()}
 changes=dict(SWMACRO='0',SWSOLU='0',SWSOPHY='0',SWKIMPL='0',SWCROP='0',SWHEA='0',SWBR='0',SWTILL='0',SWHYST='0',SWSNOW='0',SWFROST='0',SWDRA='1',SWBBCFILE='0',SWBOTB='6',SWDISCRVERT='0',SWMETDETAIL='0',SWRAIN='0',SWETR='0',SWIRFIX='0',SWCSV='1',NUM_DECIMALS='12',SWMONTH='0',SWODAT='0',SWRES='0',PERIOD='1',NPRINTDAY='1',TSTART='2002-03-29',TEND='2002-04-04')
 weather=original['283.met'];active='\n'.join(line for line in weather.decode('cp1252').splitlines() if line.strip() and not line.lstrip().startswith('*'))
 meteo=list(csv.DictReader(io.StringIO(active)));by_date={date(int(r['YYYY']),int(r['MM']),int(r['DD'])):r for r in meteo};assert len(by_date)==len(meteo)
 start=date.fromisoformat(changes['TSTART']);end=date.fromisoformat(changes['TEND']);dates=[start+timedelta(days=i) for i in range((end-start).days+1)]
 assert all(d in by_date for d in dates),'Selected mean7 window lacks actual original weather rows'
 text=original['swap.swp'].decode('cp1252')
 for key,value in changes.items():text=control(text,key,value)
 text=control(text,'FLPRINTDT','.FALSE.')
 layer,dz=grid(text);cases=[]
 for name,log81,mean in [('ordinary',0,7),('log81',1,7),('source-only-mean2-parent',0,2)]:
  case=output/name;case.mkdir()
  for path,raw in original.items():p=case/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
  current=control(text,'SWKMEAN',str(mean));(case/'swap.swp').write_bytes(current.encode('cp1252'))
  heads=tuple([0.]+[-i/10 for i in range(1,11)]+[-10.**(i/10) for i in range(1,71)]) if log81 else (-1e6,-1000.,-100.,-10.,-1.,0.,1.)
  n=len(heads);nodes=len(layer)
  # Synthetic positive K values in cm/day. This is a declared software
  # parameter fixture, not a reconstructed Darcian field calibration.
  values=tuple(.02+.001*b+.000001*i*i+.0000007*j*j+.00000002*i*j+.000000001*((i+j)%2) for b in range(nodes+1) for i in range(n) for j in range(n))
  parts=[struct.pack('<5i',1,layer[-1],nodes,n,log81),struct.pack('<'+str(nodes)+'i',*layer),struct.pack('<'+str(nodes)+'d',*dz),struct.pack('<'+str(n)+'d',*heads),struct.pack('<'+str(len(values))+'d',*values)]
  table=b''.join(struct.pack('<i',len(p))+p+struct.pack('<i',len(p)) for p in parts);filename='Kavg_Szymkiewicz_0001_'+str(nodes).zfill(4)+'.unf';(case/filename).write_bytes(table)
  selection=describe(case,original_output=True)
  assert (selection is None)==(mean==2)
  if selection is not None:assert selection['table'].nodes==nodes and selection['table'].numh==n and selection['table'].sha256==H(table)
  actual={p.relative_to(case).as_posix():H(p.read_bytes()) for p in case.rglob('*') if p.is_file()}
  assert all(actual[p]==H(b) for p,b in original.items() if p!='swap.swp')
  cases.append(dict(name=name,mean=mean,log81=log81,nodes=nodes,heads=n,input_inventory=actual,original_swp_sha256=H(original['swap.swp']),new_swp_sha256=actual['swap.swp'],table=filename,table_sha256=H(table),role='SOURCE_ONLY_UNEXECUTED_MEAN2_BASELINE' if mean==2 else 'LABELLED_SYNTHETIC_EXPLICIT_BARE_WATER_MEAN7_FIXTURE'))
 return dict(status='LABELLED_MEAN7_SOFTWARE_INPUT_FIXTURES_WRITTEN_NO_MODEL_OR_COMPILER',changes=changes,FLPRINTDT='.FALSE.',parent_project=str(source),original_inventory={p:H(b) for p,b in original.items()},actual_original_weather=dict(filename='283.met',sha256=H(weather),first_date=str(min(by_date)),last_date=str(max(by_date)),selected_actual_rows={str(d):by_date[d] for d in dates}),cases=cases,primary_model_periods=0,historical_field_calibration=False)


def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 q=make(a.output);q['actual_factory_source']=head;(a.output/'INPUTS.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],len(q['cases']),flush=True)


if __name__=='__main__':main()
