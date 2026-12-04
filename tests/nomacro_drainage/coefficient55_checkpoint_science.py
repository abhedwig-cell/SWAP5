"""Independent original restart records, affine water volume and analytical heat law."""
from pathlib import Path
from datetime import date
import argparse,hashlib,json,math,re,struct,zipfile
H=lambda raw:hashlib.sha256(raw).hexdigest()

def native_records(raw):
 out=[];at=0
 while at<len(raw):
  assert at+8<=len(raw);n=struct.unpack_from('<i',raw,at)[0];assert n>=0 and at+8+n<=len(raw)
  assert struct.unpack_from('<i',raw,at+4+n)[0]==n;out.append(raw[at+4:at+4+n]);at+=8+n
 assert at==len(raw);return out

def observe(profile,build,inputs):
 profile,build,inputs=map(Path,(profile,build,inputs));q=json.loads((profile/'RESULT.json').read_bytes());meta=json.loads((build/'BUILD.json').read_bytes());identity=meta['identity'];native=identity['external_coefficient55'];n=meta['project']['nodes']
 assert q['actual_BUILD_sha256']==H((build/'BUILD.json').read_bytes())
 days=q.get('selected_new_primary_days',q.get('days'));assert days in (3,8,35)
 text=(inputs/'swap.swp').read_text(encoding='cp1252')
 def scalar(name):
  items=re.findall(r'(?mi)^\s*'+name+r'\s*=\s*([^!\r\n]+)',text);assert len(items)==1,name
  return float(items[0].strip().replace('D','e').replace('d','e'))
 hea,calt=int(scalar('SWHEA')),int(scalar('SWCALT'));start_date=date.fromisoformat(meta['project']['start_date'])
 lines=text.splitlines();start=next(i for i,v in enumerate(lines) if v.split()[:2]==['ISUBLAY','ISOILLAY']);layers=[];widths=[];depths=[];depth=0.
 for line in lines[start+1:]:
  value=line.split('!',1)[0].strip()
  if not value:continue
  if value.startswith('*'):break
  sub,lay,size,count=value.split();count=int(count);dz=float(size)/count
  for j in range(count):layers.append(int(lay));widths.append(dz);depths.append(-depth-(j+.5)*dz)
  depth+=float(size)
 assert len(layers)==len(widths)==n
 entries=native['input_domain'][3];lay_count=native['input_domain'][2];table_words=entries*lay_count;words=native['actual_input_bit_words'];assert words==6*table_words+12*n
 paths=sorted((profile/'trajectory').glob('accepted-column-1-day-*.zip'))
 for root in sorted(profile.glob('own-cold-*')):
  if root.is_dir() and not root.name.endswith('-origin'):paths.extend(sorted(root.glob('accepted-column-1-day-*.zip')))
 assert len(paths)>=3
 max_water=max_volume=max_temperature=0.;native_theta_nodes=calculated_volume_nodes=thermal_nodes=0;observations=[]
 for path in paths:
  with zipfile.ZipFile(path) as z:
   receipt=json.loads(z.read('checkpoint.json'));raw=z.read('macro.bin');end=z.read('result.end');assert receipt['binding']==meta['binding'];assert all(H(z.read(name))==digest for name,digest in receipt['files'].items())
  row=receipt['receipt'];day=row['day'];assert raw[:8]==b'S5CF0055'
  records=native_records(end)
  integer=lambda i:struct.unpack('<i',records[i])[0]
  assert integer(0)==1 and integer(1)==0 and integer(2)==n and len(records[3])==8*n
  heads=struct.unpack('<'+str(n)+'d',records[3]);assert list(heads)==row['pressure_head_cm']
  assert integer(5)==0 and integer(6)==2 and len(records[7])==len(records[8])==8 and integer(9)==0 and integer(10)==hea
  if hea:
   assert len(records[11])==8*n;temperatures=struct.unpack('<'+str(n)+'d',records[11]);assert all(map(math.isfinite,temperatures))
   if calt==1:
    amplitude,mean,reference,damping=[scalar(v) for v in ['TAMPLI','TMEAN','TIMREF','DDAMP']];daynr=start_date.timetuple().tm_yday-1+day
    expected=[mean+amplitude*math.sin(math.pi/2+2*math.pi/365*(daynr-reference)+z/damping)*math.exp(z/damping) for z in depths]
    error=max(abs(a-b) for a,b in zip(temperatures,expected));max_temperature=max(max_temperature,error);assert error<=1e-12,(path.name,error);thermal_nodes+=n
  coefficients=raw[-344-16*words:-344];assert len(coefficients)==16*words and coefficients[:8*words]==coefficients[8*words:]
  values=struct.unpack('<'+str(words)+'d',coefficients[:8*words]);assert all(map(math.isfinite,values))
  water=None
  if identity.get('groundwater_native_state'):
   header=struct.pack('<13i',*identity['groundwater_native_state']['actual_domain']);assert raw.count(header+header)==1
   at=raw.index(header+header)+104;hydraulic=struct.unpack_from('<'+str(5*n+4)+'d',raw,at);assert tuple(hydraulic[:n])==heads;water=hydraulic[n:2*n]
  expected_water=[]
  for node,(head,lay) in enumerate(zip(heads,layers)):
   params=values[6*table_words+12*node:6*table_words+12*(node+1)];ores,osat,ksat,alpha,lexp,npar,mpar=params[:7]
   if head>=0:expected=osat
   elif head>-.01:
    critical=ores+(osat-ores)/((1+(abs(alpha*-.01)**npar))**mpar);capacity=(osat-critical)/.01;expected=min(critical+capacity*(head+.01),osat)
   else:
    x=abs(head);index=min(entries,1+int(100*x) if head>-1 else 101+int(100*math.log10(x)));offset=(lay-1)*entries+index-1;expected=values[offset]+values[table_words+offset]*x
   expected_water.append(expected)
   if water is not None:error=abs(expected-water[node]);max_water=max(max_water,error);assert error<=1e-12;native_theta_nodes+=1
  volume=math.fsum(w*dz for w,dz in zip(expected_water,widths));error=abs(volume-row['stock_end_cm'][0]);max_volume=max(max_volume,error);assert error<=1e-10,(path.name,volume,row['stock_end_cm'][0],error);calculated_volume_nodes+=n
  observations.append(dict(path=str(path),archive_sha256=H(path.read_bytes()),day=day,actual_pressure_nodes=n,actual_native_theta_available=water is not None,original_TTUTIL_input_bits_sha256=H(coefficients[:8*words])))
 return dict(status='INDEPENDENT_ORIGINAL_COEFFICIENT_NATIVE_PRESSURE_WATER_VOLUME_AND_SELECTED_ANALYTICAL_HEAT_PASS',actual_BUILD_sha256=q['actual_BUILD_sha256'],primary_days=days,actual_native_theta_law_nodes=native_theta_nodes,independent_pressure_to_water_volume_nodes=calculated_volume_nodes,analytical_temperature_law_nodes=thermal_nodes,maximum_native_theta_law_error=max_water,maximum_water_law_volume_error_cm=max_volume,maximum_analytical_temperature_error=max_temperature,thermal_scope='ORIGINAL_ANALYTICAL_LAW' if hea and calt==1 else 'ORIGINAL_NUMERICAL_PROCESS_AND_COMPLETE_NATIVE_COLD_IDENTITY_NO_NEW_PDE_EQUIVALENCE' if hea else 'INACTIVE_HEAT_NO_NEW_TEMPERATURE_FIELD_CLAIM',checkpoints=observations,model_executions=0,compiler_executions=0,canonical_admission=False)

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['profile','build','inputs','output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();q=observe(a.profile,a.build,a.inputs);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],q['independent_pressure_to_water_volume_nodes'],flush=True)
