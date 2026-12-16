"""Six declared weather/RIA compositions using exact accepted original input members."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
BASE='be576dd85e48e7d61366231c1bc5743c7238d0d7'
WSTEM='WEATHER_TERMINAL_WINDOWS_O0_RAW_ARCHIVE'
WSHA='0dee6f4d698f37fc411e0585691f9acaba77a8c570c98333902d26bfe7e4ed9f'
RSTEM='RIA12_CORRECTED_KSAT_INPUTS_V1'
RSHA='4a1ffad231cf2421ba13d57bbc3b99110f84af31cb166414d8636e537726db57'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def materialize(output):
 output=Path(output);output.mkdir();records=[]
 with ExitStack() as stack:
  store=GitArchiveSource(R,BASE);wm=json.loads((store/(WSTEM+'.json')).read_bytes());wb=(store/wm['archive']).read_bytes()
  assert len(wb)==wm['bytes'] and SHA(wb)==wm['sha256']==WSHA
  weather=stack.enter_context(zipfile.ZipFile(io.BytesIO(wb)));assert weather.testzip() is None
  assert set(weather.namelist())==set(wm['members'])
  ria=Archive(store,RSTEM,stack);assert ria.record['sha256']==RSHA
  original_ria=ria.get('water-d1-b6/swap.swp')
  rows=[line for line in original_ria.splitlines(keepends=True) if re.match(rb'(?i)^[ \t]*(CASE|IHWCKMODEL|HeatOn|VaporCond|RIA_\w+)[ \t]*=',line)]
  assert len(rows)==16,len(rows)
  for family in ['pulsed','hourly','uniform']:
   prefix=family+'/input/';original={n[len(prefix):]:weather.read(n) for n in weather.namelist() if n.startswith(prefix)}
   assert original and all('/' not in n for n in original)
   for name,raw in original.items():item=wm['members'][prefix+name];assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
   for vapor in [False,True]:
    case=family+'-cde-heat-v'+str(int(vapor));target=output/case;target.mkdir();files={};edits=[]
    for name,before in original.items():
     after=before
     if name=='swap.swp':
      assert not re.search(rb'(?mi)^\s*(CASE|IHWCKMODEL|HeatOn|VaporCond|RIA_\w+)\s*=',before)
      for key in ['TEND','NPRINTDAY','PERIOD','SWMONTH','SWODAT','SWRES']:
       pat=rb'(?mi)^([ \t]*'+key.encode()+rb'[ \t]*=[ \t]*)([^\s!]+)'
       source=re.findall(pat,original_ria);matches=list(re.finditer(pat,after));assert len(source)==len(matches)==1,key
       m=matches[0];token=source[0][1]
       if m[2]!=token:
        edits.append(dict(key=key,offset=m.start(2),before_hex=m[2].hex(),after_hex=token.hex()));after=after[:m.start(2)]+token+after[m.end(2):]
      inverted=after
      for item in reversed(edits):
       at=item['offset'];old=bytes.fromhex(item['before_hex']);new=bytes.fromhex(item['after_hex']);assert inverted[at:at+len(new)]==new;inverted=inverted[:at]+old+inverted[at+len(new):]
      assert inverted==before
      append=b'\n'+b''.join(rows);append=append.replace(b'HeatOn = .FALSE.',b'HeatOn = .TRUE.')
      if vapor:append=append.replace(b'VaporCond = .FALSE.',b'VaporCond = .TRUE.')
      assert b'HeatOn = .TRUE.' in append
      after+=append
     (target/name).write_bytes(after);files[name]=dict(original_weather_member=prefix+name,original_sha256=SHA(before),actual_sha256=SHA(after),changed=before!=after)
    records.append(dict(case=case,family=family,HeatOn=True,VaporCond=vapor,kind='cde',implicit=0,mean=2,days=35,weather_archive_sha256=WSHA,ria_parameter_archive_sha256=RSHA,ria_parameter_member='water-d1-b6/swap.swp',literal_original_RIA_rows=[v.decode('cp1252') for v in rows],declared_RIA_flag_edits=['HeatOn TRUE']+(['VaporCond TRUE'] if vapor else []),literal_selector_edits=edits,files=files))
 q=dict(status='SIX_DECLARED_ACCEPTED_ORIGINAL_WEATHER_RIA_COMPOSITIONS_NOT_QUALIFIED',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),original_input_authority=BASE,original_weather_bytes_changed=False,original_hydraulic_coefficient_values_changed=False,physical_forcing_series_invented=False,historical_whole_project_claim=False,records=records)
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(materialize(a.output)['status'])
