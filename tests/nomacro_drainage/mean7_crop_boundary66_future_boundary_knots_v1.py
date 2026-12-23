"""Independent original future boundary knots in the same crop/harvest cold window."""
from datetime import date
import io,hashlib,json,re,struct,zipfile
H=lambda b:hashlib.sha256(b).hexdigest()

def observe(a,campaign_prefix,input_prefix):
 get=a.get
 record=dict(status='RUNNING_INDEPENDENT66_FUTURE_KNOT_READ',contexts=[],model_days_this_read=0,compiler_executions_this_read=0,canonical_admission=False)
 manifest=json.loads(get(input_prefix+'/INPUTS.json'));campaign=json.loads(get(campaign_prefix+'/CAMPAIGN.json'));contexts={v['name']:v for v in campaign['contexts']};assert len(contexts)==120;selected=[v for v in manifest['cases'] if v['bottom'] in (1,2)];assert len(selected)==48
 for item in selected:
  name=item['name'];tag='flux' if item['bottom']==2 else 'groundwater';context=contexts[name];prefix=a.absolute(context['profile']);rows=[json.loads(b) for b in get(prefix+'/trajectory/daily.jsonl').splitlines()];assert [r['day'] for r in rows]==[1,2,3,4];br=get(a.absolute(context['build'])+'/BUILD.json');meta=json.loads(br);swp=get(input_prefix+'/'+name+'/swap.swp');assert H(swp)==meta['inputs']['swap.swp'];root=None
  text=swp.decode('cp1252');key='DATE2 QBOT2' if tag=='flux' else 'DATE1 GWLEVEL';lines=text.splitlines();at=next(i for i,s in enumerate(lines) if s.split()==key.split());table=[]
  for line in lines[at+1:]:
   f=line.split()
   if not f or f[0].startswith('*'):break
   assert len(f)==2;table.append((date.fromisoformat(f[0]),float(f[1])))
  assert table==[(date(2002,4,30),-.02 if tag=='flux' else -95.),(date(2002,5,2),-.02 if tag=='flux' else -95.),(date(2002,5,3),.015 if tag=='flux' else -110.),(date(2002,5,6),.015 if tag=='flux' else -110.)]
  clocks=[]
  for day in (2,4):
   with zipfile.ZipFile(io.BytesIO(get(prefix+'/trajectory/'+f'accepted-column-1-day-{day}.zip'))) as checkpoint:native=checkpoint.read('macro.bin')
   clock=struct.unpack_from('<d',native,len(native)-20)[0];assert clock==struct.unpack_from('<d',native,len(native)-12)[0];clocks.append(clock)
  knot=(date(2002,5,3)-date(1900,1,1)).days+1;assert clocks[0]<knot<clocks[1]
  cold=[json.loads(b) for b in get(prefix+'/own-cold-2/daily.jsonl').splitlines()];canonical=lambda r:{k:v for k,v in r.items() if k!='revision'};assert list(map(canonical,cold))==list(map(canonical,rows[2:]))
  if tag=='flux':
   values=[r['bottom_outward_cm'] for r in rows];assert max(abs(values[0]-.02),abs(values[1]-.02),abs(values[3]+.015))<=1e-10
   assert -.015<values[2]<.02 and values[3]<0<values[0];metrics=dict(actual_signed_outward_bottom_cm=values,full_constant_day_flux_error_cm=max(abs(values[0]-.02),abs(values[1]-.02),abs(values[3]+.015)),transition_day_is_original_adaptive_integration_not_claimed_exact_linear_quadrature=True)
  else:
   expected=[-95.,-95.,-110.,-110.];values=[r['groundwater_cm'] for r in rows];absolute=float(re.search(r'(?mi)^\s*CRITDEVH2CP\s*=\s*([^!\s]+)',text)[1]);errors=[abs(v-e) for v,e in zip(values,expected)];assert max(errors)<=absolute
   metrics=dict(actual_groundwater_level_cm=values,actual_maximum_prescribed_level_error_cm=max(errors),unchanged_original_absolute_head_convergence_cm=absolute,event_detection_is_not_new_head_precision_or_tolerance_claim=True)
  record['contexts'].append(dict(name=name,actual_model_producer=json.loads(get(prefix+'/RESULT.json'))['actual_source'],actual_BUILD_sha256=H(br),future_knot_original_clock=knot,cold_window_original_clocks=clocks,actual_table= [(d.isoformat(),v) for d,v in table],exact_cold_continuation_across_future_knot=True,**metrics))

 record['status']='INDEPENDENT48_FUTURE_BOUNDARY_KNOT_SIGN_RESPONSE_AND_EXACT_COLD_CONTINUATION_PASS'
 return record
