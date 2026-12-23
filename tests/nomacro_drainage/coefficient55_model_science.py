"""Independent original affine water law at actual full native checkpoints."""
from pathlib import Path
import argparse,hashlib,json,math,struct,zipfile
H=lambda raw:hashlib.sha256(raw).hexdigest()

def observe(profile,build,inputs):
 profile,build,inputs=map(Path,(profile,build,inputs));q=json.loads((profile/'RESULT.json').read_bytes());meta=json.loads((build/'BUILD.json').read_bytes());identity=meta['identity'];native=identity['external_coefficient55'];n=meta['project']['nodes']
 assert q['actual_BUILD_sha256']==H((build/'BUILD.json').read_bytes()) and q['selected_new_primary_days']==35
 text=(inputs/'swap.swp').read_text(encoding='cp1252');lines=text.splitlines();start=next(i for i,v in enumerate(lines) if v.split()[:2]==['ISUBLAY','ISOILLAY']);layers=[];widths=[]
 for line in lines[start+1:]:
  value=line.split('!',1)[0].strip()
  if not value:continue
  if value.startswith('*'):break
  sub,lay,depth,count=value.split();count=int(count);layers.extend([int(lay)]*count);widths.extend([float(depth)/count]*count)
 assert len(layers)==len(widths)==n
 entries=native['input_domain'][3];lay_count=native['input_domain'][2];table_words=entries*lay_count;words=native['actual_input_bit_words'];assert words==6*table_words+12*n
 header=struct.pack('<13i',*identity['groundwater_native_state']['actual_domain']);paths=sorted((profile/'trajectory').glob('accepted-column-1-day-*.zip'))
 for root in sorted(profile.glob('own-cold-*')):
  if root.is_dir() and not root.name.endswith('-origin'):paths.extend(sorted(root.glob('accepted-column-1-day-*.zip')))
 assert len(paths)==10
 maximum_water_law_error=maximum_volume_error=0.;rows=[]
 for path in paths:
  rawzip=path.read_bytes()
  with zipfile.ZipFile(path) as z:
   receipt=json.loads(z.read('checkpoint.json'));raw=z.read('macro.bin');assert receipt['binding']==meta['binding'];assert all(H(z.read(name))==digest for name,digest in receipt['files'].items())
  assert raw[:8]==b'S5CF0055' and raw.count(header+header)==1
  coefficients=raw[-344-16*words:-344];assert len(coefficients)==16*words and coefficients[:8*words]==coefficients[8*words:]
  values=struct.unpack('<'+str(words)+'d',coefficients[:8*words]);assert all(map(math.isfinite,values))
  at=raw.index(header+header)+104;hydraulic=struct.unpack_from('<'+str(5*n+4)+'d',raw,at);heads=hydraulic[:n];water=hydraulic[n:2*n]
  assert list(heads)==receipt['receipt']['pressure_head_cm']
  for node,(head,w,lay) in enumerate(zip(heads,water,layers)):
   params=values[6*table_words+12*node:6*table_words+12*(node+1)];ores,osat,ksat,alpha,lexp,npar,mpar=params[:7]
   if head>=0:expected=osat
   elif head>-.01:
    critical=ores+(osat-ores)/((1+(abs(alpha*-.01)**npar))**mpar);capacity=(osat-critical)/.01;expected=min(critical+capacity*(head+.01),osat)
   else:
    x=abs(head);index=min(entries,1+int(100*x) if head>-1 else 101+int(100*math.log10(x)));offset=(lay-1)*entries+index-1
    expected=values[offset]+values[table_words+offset]*x
   error=abs(expected-w);maximum_water_law_error=max(maximum_water_law_error,error);assert error<=1e-12,(path.name,node+1,head,w,expected,error)
  volume=math.fsum(w*dz for w,dz in zip(water,widths));error=abs(volume-hydraulic[-1]);maximum_volume_error=max(maximum_volume_error,error);assert error<=1e-10
  assert hydraulic[-1]==receipt['receipt']['stock_end_cm'][0]
  rows.append(dict(path=str(path),archive_sha256=H(rawzip),day=receipt['receipt']['day'],water_law_nodes=n,native_input_bits_sha256=H(coefficients[:8*words])))
 return dict(status='INDEPENDENT_ORIGINAL_AFFINE_WATER_LAW_AND_NATIVE_VOLUME_PASS',actual_binary_producer=q['actual_binary_producer'],actual_BUILD_sha256=q['actual_BUILD_sha256'],primary_days=35,actual_checkpoint_nodes=len(paths)*n,maximum_water_law_error=maximum_water_law_error,maximum_volume_error_cm=maximum_volume_error,checkpoints=rows,original_TTUTIL_bits_used_without_normalization=True,model_executions=0,compiler_executions=0,canonical_admission=False)

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['profile','build','inputs','output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();q=observe(a.profile,a.build,a.inputs);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],q['actual_checkpoint_nodes'],flush=True)
