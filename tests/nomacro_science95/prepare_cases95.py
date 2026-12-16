"""Manufacture labelled original-input controls; preserve every exact inverse edit."""
import argparse,hashlib,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R));sys.path.insert(0,str(R/'app/hybrid_water'))
import experimental_project as inputs
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(cache,custody,output):
 c=json.loads((R/'tests/nomacro_science95/PROSPECTIVE_ORIGINAL_WATER_HEAT95_V1.json').read_bytes());receipt=json.loads(custody.read_bytes());assert receipt['original_artifact']['id']==c['original_case_authority']['artifact'] and receipt['original_artifact']['digest']=='sha256:'+c['original_case_authority']['sha256']
 source=cache/'original-case';original={p.name:p.read_bytes() for p in source.iterdir()};assert len(original)==9 and {k:H(b) for k,b in original.items()}=={k:v['sha256'] for k,v in receipt['files'].items()}
 assert output.is_dir() and not any(output.iterdir());reports={}
 for case,temperatures in enumerate(c['initial_temperature_profiles_C_at_0_and_200cm']):
  out=output/('case'+str(case));out.mkdir();bodies=dict(original);raw=bodies['swap.swp'];edits=[]
  def change(old,new,label):
   nonlocal raw
   assert raw.count(old)==1,(label,raw.count(old));raw=raw.replace(old,new,1);edits.append(dict(label=label,old=old.decode('cp1252'),new=new.decode('cp1252')))
  def assignment(key,value):
   p=re.compile(rb'(?mi)^([ \t]*'+key.encode()+rb'[ \t]*=[ \t]*)([^!\r\n]*)');m=p.search(raw);assert m and len(p.findall(raw))==1,key
   change(m[0],m[1]+str(value).encode()+b' ',key)
  for key,val in dict(TEND=c['end'],SWINCO=1,SWDRA=0,SWSNOW=0,SWTOPBHEA=3,SWBOTBHEA=1,SWRES=1,SWCSV=0,SWBAL=0,SWBLC=0).items():assignment(key,val)
  def table(key,rows):
   p=re.compile(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*\r?\n.*?(?=^\* End of table)',re.S);m=p.search(raw);assert m and len(p.findall(raw))==1,key
   newline=b'\r\n' if b'\r\n' in m[0] else b'\n';new=b'  '+key.encode()+b' ='+newline+newline.join(' '.join(str(float(v)) for v in row).encode() for row in rows)+newline;change(m[0],new,key)
  table('HTB',[(0,-100),(-200,-100)]);table('TSOILTB',[(0,temperatures[0]),(-200,temperatures[1])])
  extra=b"\r\n* SCIENCE95 manufactured closed-column control, not historical/field calibration.\r\n TGSOILFILE = 'zero95'\r\n";assert not re.search(rb'(?mi)^\s*TGSOILFILE\s*=',raw);before_extra=raw;raw+=extra
  inverse=before_extra
  for e in reversed(edits):new=e['new'].encode('cp1252');assert inverse.count(new)==1;inverse=inverse.replace(new,e['old'].encode('cp1252'),1)
  assert inverse==original['swap.swp'];bodies['swap.swp']=raw
  oldmet=original['283.met'];lines=oldmet.splitlines(keepends=True);met_edits=[]
  for i,line in enumerate(lines):
   fields=line.rstrip(b'\r\n').split(b',')
   if len(fields)==12 and fields[1:4] in ([b'10',b'05',b'2002'],[b'11',b'05',b'2002']):
    new=list(fields);new[5]=new[6]=b'15.0';new[9]=new[10]=new[11]=b'0.0';ending=line[len(line.rstrip(b'\r\n')):];replacement=b','.join(new)+ending;met_edits.append(dict(line=i,old=line.decode('cp1252'),new=replacement.decode('cp1252')));lines[i]=replacement
  assert len(met_edits)==2;met=b''.join(lines);back=met
  for e in reversed(met_edits):assert back.count(e['new'].encode())==1;back=back.replace(e['new'].encode(),e['old'].encode(),1)
  assert back==oldmet;bodies['283.met']=met;bodies['zero95.tgs']=b'* Manufactured zero conductive top heat flux, W/m2\r\n DATET TGTOP\r\n 2002-05-09 0.0\r\n 2002-05-10 0.0\r\n 2002-05-11 0.0\r\n* End of table\r\n'
  for name,body in bodies.items():(out/name).write_bytes(body)
  switches=inputs.switches(raw.decode('cp1252'));assert all(switches[k]==v for k,v in dict(SWTILL=0,SWMACRO=0,SWBOTB=6,SWDRA=0,SWSNOW=0,SWFROST=0,SWSOLU=0,SWHEA=1,SWCALT=2).items())
  public={}
  try:p=inputs.load(out,original_output=True);public=dict(status='CURRENT_INPUT_PREFLIGHT_ACCEPTED_NOT_SCIENTIFIC_QUALIFICATION',case=p.case,model=p.model)
  except Exception as e:public=dict(status='CURRENT_INPUT_PREFLIGHT_REFUSED_NOT_ORIGINAL_READER_RESULT',error_type=type(e).__name__,error=str(e))
  reports[str(case)]=dict(input_inventory={k:H(v) for k,v in bodies.items()},original_input_inventory={k:H(v) for k,v in original.items()},swp_edits=edits,extra_swp=extra.decode(),met_edits=met_edits,original_swp_and_met_inverse_exact=True,all_soil_and_caloric_coefficients_literal=True,selectors=switches,current_public_input_preflight=public,original_TTUTIL_model_input_validation='NOT_YET_EXECUTED')
 r=dict(status='THREE_MANUFACTURED_ORIGINAL_INPUT_CONTROLS_PREPARED_NO_MODELS',cases=reports,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False);(output/'PREPARED95.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(status=r['status'],public_preflight={k:v['current_public_input_preflight'] for k,v in reports.items()})));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--custody',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();prepare(a.cache,a.custody,a.output)
