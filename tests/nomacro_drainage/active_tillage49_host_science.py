"""Independent bytes, Decimal budgets, management law and native cache observer."""
from pathlib import Path
from datetime import date
from decimal import Decimal,localcontext
import hashlib,io,json,math,re,struct,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from historical_tspack_archive_science import ledger
from original_tillage_composition38_native_audit import crc64 as bit_crc64
SHA=lambda b:hashlib.sha256(b).hexdigest()
PHYSICAL='be602460e1f008522cf7d430c646d84f1fe0fdaa949dcde029e89da9b6303828'
ORIGINAL_CRITICAL_HEAD_CM=-1e-2

def original_zero_entry_water(parameters,head):
 """Independent original zero-entry MvG law, including its critical secant.

 Original MOD_MvG_functions: h_crit; calc_cofgen_extra26/27; WatCon.
 The current retained soil inputs have zero air entry. No production function
 or cached value is used to calculate this reference.
 """
 assert parameters[8]==0.0,'Outside the retained zero-air-entry input scope'
 residual,saturated,_,alpha,_,power,exponent=parameters[:7]
 analytic=lambda pressure:residual+(saturated-residual)/(1+abs(alpha*pressure)**power)**exponent
 critical=analytic(ORIGINAL_CRITICAL_HEAD_CM)
 capacity=(saturated-critical)/(-ORIGINAL_CRITICAL_HEAD_CM)
 if head>=0:water=saturated
 elif head>ORIGINAL_CRITICAL_HEAD_CM:water=min(saturated,critical+capacity*(head-ORIGINAL_CRITICAL_HEAD_CM))
 else:water=analytic(head)
 return water,critical,capacity

# Independent byte contributions derived from the retained serial bit observer.
_CRC_TABLE=tuple(bit_crc64(bytes([v])) for v in range(256))
def crc64(raw):
 value=0
 for byte in raw:value=((value<<8)&0xffffffffffffffff)^_CRC_TABLE[(value>>56)^byte]
 return value
assert crc64(bytes(range(256))*3)==bit_crc64(bytes(range(256))*3)

def observe(profile,compiled,inputs,resolve_path=Path):
 q=json.loads((profile/'RESULT.json').read_bytes());assert q['status']=='ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_PHYSICAL_NATIVE_EXACT_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED'
 meta_raw=(compiled/'BUILD.json').read_bytes();meta=json.loads(meta_raw);assert SHA(meta_raw)==q['actual_BUILD_sha256']
 inventory=dict(q['input_inventory']);assert meta['inputs']==inventory
 for n,d in inventory.items():assert SHA((inputs/n).read_bytes())==d
 for n,d in meta['identity']['donor_generated'].items():assert SHA((compiled/n).read_bytes())==d
 body=(inputs/'swap.swp').read_bytes().decode('cp1252')
 one=lambda key:re.search(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',body)[1].strip()
 start=one('TSTART');end=one('TEND');clock=(date.fromisoformat(start)-date(1900,1,1)).days+1
 model=int(one('i_n_model'));redist=int(one('iRedist'))
 def table(first):
  lines=body.splitlines();i=next(i for i,v in enumerate(lines) if v.split() and v.split()[0].upper()==first)
  header=[v.upper() for v in lines[i].split()];out=[]
  for line in lines[i+1:]:
   if 'end of table' in line.lower():break
   if line.strip() and not line.lstrip().startswith('*'):out.append(dict(zip(header,line.split('!',1)[0].split())))
  return out
 events=table('DATE_TILLAGE');coefficients=table('ITYPE_TILLAGE');by_type={}
 for v in coefficients:by_type.setdefault(int(v['ITYPE_TILLAGE']),[]).append(v)
 grid=table('ISUBLAY');bottoms={};depth=0.0
 for v in grid:depth+=float(v['HSUBLAY']);bottoms[int(v['ISOILLAY'])]=depth
 # Independently reproduce original CalcGrid's sequential negative zbotcp.
 node_horizons=[];cell_bottoms=[];zbottom=0.0
 for row in grid:
  width=float(row['HSUBLAY'])/int(row['NCOMP'])
  for _ in range(int(row['NCOMP'])):
   zbottom-=width;cell_bottoms.append(-zbottom);node_horizons.append(int(row['ISOILLAY']))
 input_depths=[float(v['Z_TILLAGE']) for v in events]
 assert input_depths and all(math.isfinite(z) and 0<=z<=cell_bottoms[-1] for z in input_depths)
 maximum=max(input_depths)
 located=[j for j in range(1,len(cell_bottoms)) if cell_bottoms[j-1]<maximum<=cell_bottoms[j]]
 assert len(located)==1
 ncp=located[0]+1;affected=node_horizons[ncp-1]
 assert ncp==len(node_horizons) or node_horizons[ncp]!=affected
 def original_event_horizon(z):
  # Original Change_Bdens starts at node2 and defaults NumSoilHo to1.
  return next((node_horizons[j] for j in range(1,len(cell_bottoms)) if cell_bottoms[j-1]<z<=cell_bottoms[j]),1)
 assert all(len(v)==affected for v in by_type.values())
 base_parameters=table('ORES');assert len(base_parameters)==5
 texture=table('PSAND') if model==2 else None
 event_days={(date.fromisoformat(v['DATE_TILLAGE'])-date.fromisoformat(start)).days+1:(int(v['TYPE_TILLAGE']),float(v['I_TILLAGE']),original_event_horizon(float(v['Z_TILLAGE']))) for v in events}
 cons=target=rate=None;selected_type=None
 water_policy=meta['identity']['water_polish_policy'];assert water_policy in ('strict-water-always-polish-v1','tillage-strict-water-1e-12-polish48-v1','tillage-strict-water-1e-12-pond-jacobian48-v2','tillage-cauchy-strict-water-1e-12-pond-jacobian48-v3')
 expected_binding=SHA(json.dumps(dict(inputs=sorted(inventory.items()),policy='tillage-saturated-redistribution-reference48-v1',physical=PHYSICAL,time='configured-dtmax-physical-growth-v2',water=water_policy,start=start,end=end,nodes=113),sort_keys=True,separators=(',',':')).encode())
 assert meta['identity']['active_tillage43']['binding']==expected_binding
 full=resolve_path(q['reused_actual_warm_profile']['path'])/'trajectory' if q.get('reused_actual_warm_profile') else profile/'trajectory'
 raw_rows=(full/'daily.jsonl').read_bytes();decimal_rows,budgets=ledger(raw_rows,0,q['days'],False);rows=[json.loads(v) for v in raw_rows.splitlines()]
 with localcontext() as c:
  c.prec=80;prefix=Decimal(0);prefix_max=Decimal(0)
  for row in decimal_rows:
   f=row['external_flux_cm'];prefix+=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(f[:7])-sum(f[7:]);prefix_max=max(prefix_max,abs(prefix));assert abs(prefix)<=Decimal('1e-10')
 rho=[float(v['BDENS']) for v in base_parameters];initial_rho=list(rho);previous_rain=0.0;index=1
 nvalue=[float(v['NPAR']) for v in base_parameters];slope=[0.0]*affected;selected_type=None;density_error=parameter_error=0.0;native=[]
 critical_cache_error=water_law_error=0.0;critical_linear_native_samples=0
 for row in rows:
  day=row['day'];before=list(rho)
  if day in event_days:selected_type,intensity,mechanical_horizons=event_days[day]
  for j in range(affected):
   if day in event_days:
    coeff=by_type[selected_type][j];cons=float(coeff['RHO_CONS']);target=float(coeff['RHO_TILLAGE'])
    if model==3:slope[j]=(nvalue[j]-float(coeff['N_MATCH']))/(cons-float(coeff['RHO_MATCH']))
    if j<mechanical_horizons:rho[j]-=intensity*(rho[j]-target)
   elif index>1:
    coeff=by_type[selected_type][j];cons=float(coeff['RHO_CONS']);rate=float(coeff['K_R']);rho[j]=cons-(cons-rho[j])*math.exp(-rate*previous_rain*10)
   if model==2:nvalue[j]=1+(nvalue[j]-1)*(rho[j]/before[j])**(-.97+1.28*float(texture[j]['PSILT'])/float(texture[j]['PCLAY']))
   elif model==3:nvalue[j]=max(1.001,nvalue[j]+(rho[j]-before[j])*slope[j])
  if day in event_days:index+=1
  memory=row['active_tillage_memory'];assert memory[0]==clock+day and memory[2]==(1 if index==1 else 2) and len(memory)==8
  density_error=max(density_error,max(abs(a-b) for a,b in zip(memory[3:],rho)));assert density_error<1e-10;previous_rain=memory[1]
  checkpoint=full/f'accepted-column-1-day-{day}.zip'
  if not checkpoint.is_file():continue
  with zipfile.ZipFile(io.BytesIO(checkpoint.read_bytes())) as z:raw=z.read('macro.bin');manifest=json.loads(z.read('checkpoint.json'))
  assert raw[:8]==b'S5TLP048' and SHA(raw)==manifest['files']['macro.bin']
  total,=struct.unpack_from('<q',raw,len(raw)-8);part=raw[-total:]
  assert part[:8]==b'S5TC4301' and part[8:72]==PHYSICAL.encode() and part[72:136]==expected_binding.encode()
  t,rain,length=struct.unpack_from('<ddq',part,136);assert t==clock+day and rain==previous_rain and total==length+192
  copyt,copyrain,crc,trailer=struct.unpack_from('<ddQq',part,len(part)-32)
  assert (copyt,copyrain,trailer)==(t,rain,total) and crc64(part[:-16])==crc
  payload=part[160:-32];assert payload[:8]==b'S5TSJ048' and payload[8:136]==part[8:136]
  schema,phase,nl,nn,nc=struct.unpack_from('<5i',payload,136);assert (schema,phase,nl,nn,nc)==(1,1 if index==1 else 2,5,113,42)
  at=156;pond,=struct.unpack_from('<d',payload,at);at+=8;fields={}
  for name,kind,size in [('layer','i',nn),('bottom','i',nl),('dz','d',nn),('disnod','d',nn),('zbot','d',nn),('density','d',nl),('parameters','d',nc*nl),('hydraulics','d',nc*nn),('water','d',nn),('pressure','d',nn),('residual','d',nn),('saturated','d',nn),('layer_saturated','d',nl),('layer_conductivity','d',nl)]:
   fields[name]=struct.unpack_from('<'+str(size)+kind,payload,at);at+=size*(4 if kind=='i' else 8);assert all(math.isfinite(v) for v in fields[name])
  nested_length,=struct.unpack_from('<q',payload,at);at+=8;private=payload[at:at+nested_length]
  assert at+nested_length+8==len(payload) and crc64(payload[136:-8])==struct.unpack('<Q',payload[-8:])[0]
  assert private[:8]==(b'SW5TSI48' if phase==1 else b'SW5TSP48') and private[8:136]==part[8:136]
  assert struct.unpack_from('<8i',private,136)==(1,len(events),index,len(coefficients),model,redist,affected,ncp)
  assert struct.unpack_from('<d',private,168)[0]==bottoms[affected]
  pos=176;nt=len(events);nr=len(coefficients);private_fields={}
  for name,kind,count in [('Type_Tillage','i',nt),('iType_Tillage','i',nr),('iTT1','i',nt),('iTT2','i',nt),('Date_tillage','d',nt+1),('Z_tillage','d',nt),('I_tillage','d',nt),('TAB_Rho_tillage','d',nr),('TAB_Rho_cons','d',nr),('TAB_K_R_cons','d',nr)]+([('Rho_tillage','d',affected),('Rho_cons','d',affected),('K_R_cons','d',affected)] if phase==2 else [])+([('TAB_Rho_match','d',nr),('TAB_N_match','d',nr)]+([('Rho_match','d',affected),('N_match','d',affected),('Slope_match','d',affected)] if phase==2 else []) if model==3 else []):
   private_fields[name]=struct.unpack_from('<'+str(count)+kind,private,pos);pos+=(4 if kind=='i' else 8)*count
  assert pos==len(private)
  assert list(private_fields['Type_Tillage'])==[int(v['TYPE_TILLAGE']) for v in events]
  assert list(private_fields['iType_Tillage'])==[int(v['ITYPE_TILLAGE']) for v in coefficients]
  positions={typ:[i+1 for i,v in enumerate(coefficients) if int(v['ITYPE_TILLAGE'])==typ] for typ in range(1,nt+1)}
  assert list(private_fields['iTT1'])==[v[0] if v else 0 for v in positions.values()]
  assert list(private_fields['iTT2'])==[v[-1] if v else 0 for v in positions.values()]
  assert list(private_fields['Date_tillage'][:nt])==[clock+d-1 for d in event_days]
  assert private_fields['Date_tillage'][nt]==(date.fromisoformat(end)-date(1900,1,1)).days+2
  assert list(private_fields['Z_tillage'])==[float(v['Z_TILLAGE']) for v in events]
  # The original decimal reader stores 0.750 as the adjacent binary64 value.
  # Keep its native bytes literal; permit at most one ULP against Python's parse.
  assert all(abs(a-float(v['I_TILLAGE']))<=math.ulp(float(v['I_TILLAGE'])) for a,v in zip(private_fields['I_tillage'],events))
  close=lambda a,b:abs(a-b)<=1e-12*max(1,abs(b))
  for name,key in [('TAB_Rho_tillage','RHO_TILLAGE'),('TAB_Rho_cons','RHO_CONS'),('TAB_K_R_cons','K_R')]+([('TAB_Rho_match','RHO_MATCH'),('TAB_N_match','N_MATCH')] if model==3 else []):
   assert all(close(a,float(v[key])) for a,v in zip(private_fields[name],coefficients))
  if phase==2:
   assert selected_type is not None
   for name,key in [('Rho_tillage','RHO_TILLAGE'),('Rho_cons','RHO_CONS'),('K_R_cons','K_R')]+([('Rho_match','RHO_MATCH'),('N_match','N_MATCH')] if model==3 else []):assert all(close(a,float(v[key])) for a,v in zip(private_fields[name],by_type[selected_type]))
   if model==3:assert all(close(a,b) for a,b in zip(private_fields['Slope_match'],slope))
  assert list(fields['density'])==memory[3:] and list(fields['pressure'])==row['pressure_head_cm']
  p=fields['parameters'];errors=[]
  for j,base in enumerate(base_parameters):
   ratio=rho[j]/initial_rho[j];r=float(base['ORES'])*ratio;sat=float(base['OSAT'])*(2650-rho[j])/(2650-initial_rho[j]);k=float(base['KSATFIT'])*(sat/float(base['OSAT']))**3*ratio**-3;alpha=float(base['ALFA'])*ratio**-3.97
   expected=(r,sat,k,alpha,float(base['LEXP']),nvalue[j],1-1/nvalue[j]);actual=p[j*nc:j*nc+7]
   errors.append(max(abs(a-b)/max(1,abs(b)) for a,b in zip(actual,expected)))
  error=max(errors);parameter_error=max(parameter_error,error);assert error<1e-12
  h=fields['hydraulics']
  for node,layer in enumerate(fields['layer']):
   par=p[(layer-1)*nc:layer*nc];hyd=h[node*nc:(node+1)*nc]
   assert hyd[:12]==par[:12] and hyd[24]==hyd[1]-hyd[0] and fields['residual'][node]==hyd[0] and fields['saturated'][node]==hyd[1]
   head=fields['pressure'][node];theta,critical,capacity=original_zero_entry_water(par,head)
   critical_cache_error=max(critical_cache_error,abs(hyd[25]-critical),abs(hyd[26]-capacity))
   assert close(hyd[25],critical) and close(hyd[26],capacity)
   if ORIGINAL_CRITICAL_HEAD_CM<head<0:critical_linear_native_samples+=1
   water_law_error=max(water_law_error,abs(theta-fields['water'][node]))
   assert abs(theta-fields['water'][node])<=1e-10
  assert abs(math.fsum(v*d for v,d in zip(fields['water'],fields['dz']))-row['stock_end_cm'][0])<=1e-10 and pond==row['stock_end_cm'][1]
  state=row['active_tillage_state'];assert state['sha256']==SHA(part) and state['bytes']==total and state['clock']==t and state['nraidt']==rain
  native.append(dict(day=day,phase=phase,event_counter=index,sha256=SHA(raw),parameter_relative_error=error))
 cold=[]
 for item in q['cold']:
  out=resolve_path(item['actual_output']);low,high=item['start'],item['end'];coldrows=[json.loads(v) for v in (out/'daily.jsonl').read_bytes().splitlines()]
  ledger((out/'daily.jsonl').read_bytes(),low,high,False)
  for warm,actual in zip(rows[low:high],coldrows):
   assert all(warm[k]==v for k,v in actual.items() if k!='revision')
  with zipfile.ZipFile(io.BytesIO((full/f'accepted-column-1-day-{high}.zip').read_bytes())) as a,zipfile.ZipFile(io.BytesIO((out/f'accepted-column-1-day-{high}.zip').read_bytes())) as b:
   for name in ['result.end','macro.bin']:assert a.read(name)==b.read(name)
  for name in ['fort.222','fort.226']:
   warm=(full/'original'/name).read_bytes().splitlines(keepends=True);actual=(out/'original'/name).read_bytes().splitlines(keepends=True)
   assert len(warm)==q['days'] and actual==warm[low:high],(name,low,high)
  cold.append(dict(start=low,end=high,complete_native_and_actual_tillage_output_exact=True))
 return dict(status='ACTUAL_GENERAL_CALENDAR_TILLAGE_INDEPENDENT_LAWS_HYDRAULICS_PRIVATE_STATE_BALANCES_AND_COLD_OUTPUT_PASS',case=q['case'],management_types=len(by_type),affected_horizons=affected,affected_depth_cm=bottoms[affected],affected_nodes=ncp,selected_type_sequence=[v[0] for v in event_days.values()],event_mechanical_horizon_sequence=[v[2] for v in event_days.values()],actual_binary_producer=q['actual_binary_producer_source'],actual_BUILD_sha256=SHA(meta_raw),days=q['days'],budgets=budgets,every_water_prefix_max_cm=str(prefix_max),maximum_density_error=density_error,maximum_parameter_relative_error=parameter_error,constitutive_reference='ORIGINAL_ZERO_AIR_ENTRY_MVG_WITH_CRITICAL_SECANT',original_critical_head_cm=ORIGINAL_CRITICAL_HEAD_CM,maximum_critical_cache_error=critical_cache_error,maximum_water_law_error=water_law_error,critical_linear_native_samples=critical_linear_native_samples,native=native,cold=cold,compiler_executions=0,model_executions=0)
