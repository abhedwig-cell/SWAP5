"""Independent raw-state observations. No production hydraulic/state parser."""
import csv,hashlib,io,json,math,re,struct,sys,zipfile
from pathlib import Path
from datetime import date
root=Path(sys.argv[1])
def table(text,key):
 lines=text.splitlines();i=next(i for i,s in enumerate(lines) if s.split() and s.split()[0].upper()==key)
 header=lines[i].upper().split();out=[]
 for s in lines[i+1:]:
  if 'end of table' in s.lower():break
  if not s.strip() or s.lstrip().startswith(('*','!')):continue
  out.append(dict(zip(header,s.split(),strict=True)))
 return out
def payload(raw):
 total=struct.unpack_from('<q',raw,len(raw)-8)[0];part=raw[-total:]
 assert raw[:8]==b'S5TLP048' and part[:8]==b'S5TC4301'
 body=part[160:-32];assert body[:8]==b'S5TSJ048'
 schema,phase,nl,nn,nc=struct.unpack_from('<5i',body,136);assert schema==1
 at=164;out={}
 for name,kind,count in [('layer','i',nn),('bottom','i',nl),('dz','d',nn),('distance','d',nn),('zbot','d',nn),('density','d',nl),('parameters','d',nc*nl),('hydraulics','d',nc*nn),('water','d',nn),('head','d',nn),('residual','d',nn),('saturated','d',nn)]:
  out[name]=struct.unpack_from('<'+str(count)+kind,body,at);at+=count*(4 if kind=='i' else 8)
 return out,nc
def tillage(opt):
 folder=root/('tillage-O0-v2' if opt=='O0' else 'tillage-O2');text=(root/'tillage/input/swap.swp').read_text(encoding='cp1252')
 base=table(text,'ORES');events=table(text,'DATE_TILLAGE');coeff=table(text,'ITYPE_TILLAGE');grid=table(text,'ISUBLAY')
 rho=[float(v['BDENS']) for v in base];initial=list(rho);rain=0.;current=None
 start=date.fromisoformat(re.search(r'(?mi)^\s*TSTART\s*=\s*(\S+)',text)[1])
 byday={(date.fromisoformat(v['DATE_TILLAGE'])-start).days+1:v for v in events}
 bottoms={};depth=0.
 for row in grid:depth+=float(row['HSUBLAY']);bottoms[int(row['ISOILLAY'])]=depth
 density_error=parameter_error=cache_error=water_error=drain_error=0.;changed=rain_changed=0
 rows=[json.loads(v) for v in (folder/'full/daily.jsonl').read_text().splitlines()]
 observations=[]
 for row in rows:
  day=row['day'];before=list(rho)
  if day in byday:
   event=byday[day];current=[v for v in coeff if int(v['ITYPE_TILLAGE'])==int(event['TYPE_TILLAGE'])]
   for j in range(len(rho)):
    if bottoms[j+1]<=float(event['Z_TILLAGE'])+1e-10:rho[j]-=float(event['I_TILLAGE'])*(rho[j]-float(current[j]['RHO_TILLAGE']))
  elif current is not None:
   for j in range(len(rho)):
    cons=float(current[j]['RHO_CONS']);rho[j]=cons-(cons-rho[j])*math.exp(-float(current[j]['K_R'])*rain*10)
   if rain>0 and rho!=before:rain_changed+=1
  changed+=rho!=before
  witness=row['active_tillage_memory'];density_error=max(density_error,max(abs(a-b) for a,b in zip(witness[3:],rho,strict=True)));rain=witness[1]
  with zipfile.ZipFile(folder/'full'/f'accepted-column-1-day-{day}.zip') as z:fields,nc=payload(z.read('macro.bin'))
  assert list(fields['density'])==witness[3:] and list(fields['head'])==row['pressure_head_cm']
  for j,b in enumerate(base):
   ratio=rho[j]/initial[j];sat=float(b['OSAT'])*(2650-rho[j])/(2650-initial[j]);n=float(b['NPAR'])
   expected=[float(b['ORES'])*ratio,sat,float(b['KSATFIT'])*(sat/float(b['OSAT']))**3*ratio**-3,float(b['ALFA'])*ratio**-3.97,float(b['LEXP']),n,1-1/n]
   actual=fields['parameters'][j*nc:j*nc+7]
   parameter_error=max(parameter_error,max(abs(a-b)/max(1,abs(b)) for a,b in zip(actual,expected)))
  for i,layer in enumerate(fields['layer']):
   par=fields['parameters'][(layer-1)*nc:layer*nc];cache=fields['hydraulics'][i*nc:(i+1)*nc]
   assert cache[:10]==par[:10] and cache[24]==cache[1]-cache[0]
   residual,sat,k,alpha,l,n,m=par[:7];assert par[8]==0
   theta=lambda h:residual+(sat-residual)/(1+abs(alpha*h)**n)**m
   critical=theta(-.01);capacity=(sat-critical)/.01
   cache_error=max(cache_error,abs(cache[25]-critical),abs(cache[26]-capacity))
   h=fields['head'][i]
   expected=sat if h>=0 else critical+capacity*(h+.01) if h>-.01 else theta(h)
   water_error=max(water_error,abs(expected-fields['water'][i]))
  drain_error=max(drain_error,abs(row['drainage_outward_cm']-sum(row['external_flux_cm'][13:15])))
  observations.append(dict(day=day,density=list(fields['density']),drainage_out_cm=row['drainage_outward_cm']))
 assert density_error<1e-10 and parameter_error<1e-12 and cache_error<1e-12 and water_error<1e-10 and rain_changed>0
 # Detector negative: unchanged pre-tillage hydraulic parameters must be detected.
 stale=float(base[0]['OSAT']);actual=rows[0]['active_tillage_memory'][3]
 corrected=stale*(2650-actual)/(2650-initial[0]);assert abs(stale-corrected)>1e-3
 return dict(density_max_error=density_error,hydraulic_parameter_max_relative_error=parameter_error,critical_cache_max_error=cache_error,retention_max_error=water_error,native_node_checks=len(rows)*113,days_density_changes=changed,rain_reconsolidation_days=rain_changed,drain_receipt_flux_identity_max_error=drain_error,drain_equation_independently_recomputed=False,stale_cache_detector_negative_gap=abs(stale-corrected),observations=observations)
def records(raw):
 out=[];at=0
 while at<len(raw):
  n=struct.unpack_from('<i',raw,at)[0];assert 0<n<len(raw)
  assert struct.unpack_from('<i',raw,at+4+n)[0]==n
  out.append(raw[at+4:at+4+n]);at+=n+8
 assert at==len(raw);return out
def crop(opt):
 folder=root/f'crop-{opt}';temps=[]
 for day in (149,153,180,185):
  with zipfile.ZipFile(folder/'full'/f'accepted-column-1-day-{day}.zip') as z:r=records(z.read('result.end'))
  # Pinned original read_ini calls: END/FILTER/N/H/POND/SNOW/REDU/LDWET/HYST/HEA/TSOIL.
  integer=lambda i:struct.unpack('<i',r[i])[0]
  assert [integer(i) for i in (0,1,2,5,6,8,9)]==[1,0,34,0,1,0,1]
  t=struct.unpack('<34d',r[10]);assert all(math.isfinite(v) for v in t)
  temps.append(dict(day=day,min_c=min(t),max_c=max(t),temperature_c=list(t)))
 assert temps[0]['temperature_c']!=temps[1]['temperature_c']
 lines=[s for s in (folder/'full/original/result_output.csv').read_text().splitlines() if s.strip() and not s.startswith('*')]
 rows=list(csv.DictReader(lines));active=[r for r in rows if float(r['TACT'])>0]
 assert active and any(float(r['LAI'])>0 for r in active)
 assert max(float(r['DVS']) for r in rows)>0, 'Crop development must be active'
 return dict(original_end_records_directly_parsed=True,thermal_nodes_observed=len(temps)*34,temperature_snapshots=temps,active_uptake_days=len(active),maximum_transpiration_cm=max(float(r['TACT']) for r in active),maximum_actual_lai=max(float(r['LAI']) for r in active),maximum_actual_root_mass=max(float(r['WRT']) for r in active),crop_mode="original simple crop; WRT=0 is expected; no WOFOST biomass qualification",heat_PDE_energy_equivalence_independently_qualified=False)
q={opt:dict(tillage=tillage(opt),crop=crop(opt)) for opt in ('O0','O2')}
(root/'INDEPENDENT_OBSERVATIONS.json').write_text(json.dumps(q,indent=2)+'\n')
print({k:{p:dict(v,observations=None,temperature_snapshots=None) for p,v in values.items()} for k,values in q.items()})
