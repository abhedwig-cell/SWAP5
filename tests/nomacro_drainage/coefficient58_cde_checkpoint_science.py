"""Independent calendar58 closed/groundwater CDE affine/Freundlich laws; no models."""
from pathlib import Path
from datetime import date
import argparse,hashlib,json,math,re,struct,zipfile
from coefficient55_checkpoint_science import native_records
H=lambda b:hashlib.sha256(b).hexdigest()


def observe(profile,build,inputs):
 profile,build,inputs=map(Path,(profile,build,inputs));q=json.loads((profile/'RESULT.json').read_bytes());meta=json.loads((build/'BUILD.json').read_bytes())
 assert q['actual_BUILD_sha256']==H((build/'BUILD.json').read_bytes())
 n=meta['project']['nodes'];native=meta['identity']['external_coefficient55'];text=(inputs/'swap.swp').read_text(encoding='cp1252')
 def tokens(key):
  found=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',text);assert len(found)==1,key;return found[0].strip().split()
 def scalar(key):
  v=tokens(key);assert len(v)==1;return float(v[0].replace('D','e').replace('d','e'))
 assert scalar('SWSOLU')==1 and scalar('SWSOPHY')==-1 and scalar('SWREDU')==2
 lines=text.splitlines();start=next(i for i,v in enumerate(lines) if v.split()[:2]==['ISUBLAY','ISOILLAY']);layers=[];widths=[]
 for line in lines[start+1:]:
  v=line.split('!',1)[0].strip()
  if not v:continue
  if v.startswith('*'):break
  sub,lay,size,count=v.split();count=int(count)
  layers.extend([int(lay)]*count);widths.extend([float(size)/count]*count)
 assert len(layers)==len(widths)==n
 depths=[];depth=0.
 for dz in widths:depths.append(-depth-.5*dz);depth+=dz
 at=next(i for i,line in enumerate(lines) if line.split()[:2]==['ORES','OSAT']);header=lines[at].split();densities=[]
 for line in lines[at+1:]:
  v=line.split('!',1)[0].strip()
  if not v:continue
  if v.startswith('*'):break
  row=v.split();assert len(row)==len(header);densities.append(float(row[header.index('BDENS')]))
 count=native['input_domain'][2];entries=native['input_domain'][3];tw=count*entries;words=native['actual_input_bit_words'];assert len(densities)==count and words==6*tw+12*n
 sorption=scalar('SWSP')==1
 if sorption:
  ks=list(map(float,tokens('KF')));assert len(ks) in (1,count)
  if len(ks)==1:ks*=count
  cref,exponent=scalar('CREF'),scalar('FREXP');assert cref>0 and exponent>0
 else:ks=[0.]*count;cref=exponent=1.
 paths=sorted((profile/'trajectory').glob('accepted-column-1-day-*.zip'))
 for root in sorted(profile.glob('own-cold-*')):
  if root.is_dir() and not root.name.endswith('-origin'):paths.extend(sorted(root.glob('accepted-column-1-day-*.zip')))
 assert len(paths)>=3
 out=[];max_water=max_mass=max_local_mass=max_node=max_temperature=0.;thermal_nodes=0
 for path in paths:
  with zipfile.ZipFile(path) as z:
   receipt=json.loads(z.read('checkpoint.json'));raw=z.read('macro.bin');end=z.read('result.end')
   assert receipt['binding']==meta['binding'] and all(H(z.read(name))==digest for name,digest in receipt['files'].items())
  row=receipt['receipt'];records=native_records(end);integer=lambda i:struct.unpack('<i',records[i])[0]
  assert integer(0)==1 and integer(1)==0 and integer(2)==n and len(records[3])==8*n
  heads=struct.unpack('<'+str(n)+'d',records[3]);assert list(heads)==row['pressure_head_cm']
  assert integer(5)==0 and integer(6)==2 and len(records[7])==len(records[8])==8 and integer(9)==0
  hea=int(scalar('SWHEA'));assert integer(10)==hea
  ci=12 if hea else 11
  if hea:
   assert len(records[11])==8*n;temperatures=struct.unpack('<'+str(n)+'d',records[11]);assert all(map(math.isfinite,temperatures))
   if int(scalar('SWCALT'))==1:
    amplitude,mean,reference,damping=[scalar(v) for v in ['TAMPLI','TMEAN','TIMREF','DDAMP']];daynr=date.fromisoformat(meta['project']['start_date']).timetuple().tm_yday-1+row['day']
    expected_temperature=[mean+amplitude*math.sin(math.pi/2+2*math.pi/365*(daynr-reference)+z/damping)*math.exp(z/damping) for z in depths]
    max_temperature=max(max_temperature,max(abs(a-b) for a,b in zip(temperatures,expected_temperature)));thermal_nodes+=n
  assert integer(ci)==1 and len(records[ci+1])==8*n and integer(ci+2)==1
  cml=struct.unpack('<'+str(n)+'d',records[ci+1]);assert all(math.isfinite(v) and v>=0 for v in cml)
  assert native['input_domain'][0] in (5803,5804) and native['process58']['kind'] in ('closed_cde','groundwater_cde') and native['native_codec'] in ('S5CCI058','S5CCC058','S5GCI058','S5GCC058') and raw[:8]==native['native_codec'].encode() and struct.unpack_from('<i',raw,8)[0]==n
  conserved=struct.unpack_from('<'+str(n+2)+'d',raw,48);cmsy=conserved[:n];surface,stock=conserved[n:]
  assert all(math.isfinite(v) and v>=0 for v in conserved)
  assert abs(math.fsum(v*dz for v,dz in zip(cmsy,widths))+surface-stock)<=1e-10
  assert stock==row['solute_end_mg_cm2']
  block=raw[-344-16*words:-344];assert len(block)==16*words and block[:8*words]==block[8*words:]
  values=struct.unpack('<'+str(words)+'d',block[:8*words]);assert all(map(math.isfinite,values))
  footer=struct.unpack('<8s20i64s64sddi',raw[-344:-108]);assert footer[0]==b'S5CFXC58' and list(footer[1:11])==native['input_domain'] and footer[1:11]==footer[11:21]
  theta=[];expected=[]
  for node,(head,lay,concentration) in enumerate(zip(heads,layers,cml)):
   params=values[6*tw+12*node:6*tw+12*(node+1)];ores,osat,ksat,alpha,lexp,npar,mpar=params[:7]
   if head>=0:w=osat
   elif head>-.01:
    critical=ores+(osat-ores)/((1+(abs(alpha*-.01)**npar))**mpar);capacity=(osat-critical)/.01;w=min(critical+capacity*(head+.01),osat)
   else:
    x=abs(head);index=min(entries,1+int(100*x) if head>-1 else 101+int(100*math.log10(x)));offset=(lay-1)*entries+index-1;w=values[offset]+values[tw+offset]*x
   theta.append(w);expected.append(w*concentration+densities[lay-1]*ks[lay-1]*cref*(concentration/cref)**exponent)
  water=math.fsum(w*dz for w,dz in zip(theta,widths));water_error=abs(water-row['stock_end_cm'][0]);mass=math.fsum(v*dz for v,dz in zip(expected,widths))+surface
  mass_error=abs(mass-stock);local_error=math.fsum(abs(a-b)*dz for a,b,dz in zip(expected,cmsy,widths));node_error=max(abs(a-b) for a,b in zip(expected,cmsy))
  max_water=max(max_water,water_error);max_mass=max(max_mass,mass_error);max_local_mass=max(max_local_mass,local_error);max_node=max(max_node,node_error)
  out.append(dict(path=str(path),archive_sha256=H(path.read_bytes()),day=row['day'],actual_native_nodes=n,native_CML_sha256=H(records[ci+1]),native_CMSY_sha256=H(raw[48:48+8*n]),original_TTUTIL_input_bits_sha256=H(block[:8*words]),water_volume_error_cm=water_error,chemical_inventory_error_mg_cm2=mass_error,integrated_absolute_constitutive_error_mg_cm2=local_error,maximum_node_CMSY_error_mg_cm3=node_error))
 result=dict(status='INDEPENDENT_ORIGINAL_NATIVE_COEFFICIENT_WATER_AND_CDE_FREUNDLICH_INVENTORY_PASS' if max_water<=1e-10 and max_mass<=1e-10 and max_local_mass<=1e-10 and max_temperature<=1e-12 else 'INDEPENDENT_NATIVE_WATER_OR_CDE_CONSTITUTIVE_INVENTORY_REFUSAL_NOT_QUALIFIED',actual_BUILD_sha256=q['actual_BUILD_sha256'],primary_days=q['days'],actual_native_concentration_and_conserved_stock_nodes=len(out)*n,maximum_water_volume_error_cm=max_water,maximum_chemical_inventory_error_mg_cm2=max_mass,maximum_integrated_absolute_constitutive_error_mg_cm2=max_local_mass,maximum_node_CMSY_error_mg_cm3=max_node,original_analytical_temperature_law_nodes=thermal_nodes,maximum_analytical_temperature_error=max_temperature,numerical_heat_PDE_equivalence_claimed=False,sorption=sorption,checkpoints=out,acceptance_limit_water_cm=1e-10,acceptance_limit_mass_mg_cm2=1e-10,model_executions=0,compiler_executions=0,canonical_admission=False)
 return result


if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['profile','build','inputs','output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();q=observe(a.profile,a.build,a.inputs);a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],q['maximum_chemical_inventory_error_mg_cm2'],flush=True)
 assert q['status'].endswith('_PASS')
