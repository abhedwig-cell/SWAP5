"""Independent archived physical/root/thermal/native/public observations; zero models."""
from datetime import date
from pathlib import Path
import hashlib,json,math,re,struct,subprocess,zipfile,io
from active_tillage47_control_science import source_identity,checkpoint
from tillage_weather54_host_science import observe,crc64
from active_tillage51_temperature_science import observe as thermal
from boundary_unit50_inline_archive_science import same_horizon_mutants
R=Path(__file__).resolve().parents[2]
H=lambda raw:hashlib.sha256(raw).hexdigest()


def root_edits(raw):
 total=struct.unpack_from('<q',raw,len(raw)-8)[0];at=len(raw)-total-108
 header=struct.unpack_from('<8i',raw,at);clock=struct.unpack_from('<d',raw,at+64)[0]
 edits=[('root-domain-version',[(at,'i',52),(at+32,'i',52)]),('root-domain-nodes',[(at+4,'i',header[1]+1),(at+36,'i',header[1]+1)]),('root-stale-clock',[(at+64,'d',clock+1)]),('root-negative-wet',[(at+72,'d',-.25),(at+88,'d',-.25)]),('root-above-one-dry',[(at+80,'d',1.25),(at+96,'d',1.25)]),('root-nonfinite',[(at+72,'d',float('nan')),(at+88,'d',float('nan'))]),('root-witness-copy',[(at+88,'d',0.0 if struct.unpack_from('<d',raw,at+72)[0]!=0.0 else 1.0)]),('root-size',[(at+104,'i',107)])]
 def pair(index,value):return [(at+4*index,'i',value),(at+32+4*index,'i',value)]
 weather,rain=(1,0) if header[2:4]==(0,3) else (0,3)
 heat,temp=(1,1) if header[4:6]!=(1,1) else (0,2)
 edits += [('root-foreign-weather-rain-context',pair(2,weather)+pair(3,rain)),('root-foreign-heat-temperature-context',pair(4,heat)+pair(5,temp)),('root-foreign-boundary-drainage-et-division-context',pair(6,header[6]^1)),('root-foreign-admitted-bottom-context',pair(7,7 if header[7]==6 else 6))]
 result={}
 for name,changes in edits:
  b=bytearray(raw)
  for pos,kind,value in changes:struct.pack_into('<'+kind,b,pos,value)
  result[name]=bytes(b)
 return result


def root_science(profile,bundle,inputs,resolve,expected_days=35):
 q=json.loads((profile/'RESULT.json').read_bytes());build=(bundle/'BUILD.json').read_bytes();meta=json.loads(build);assert H(build)==q['actual_BUILD_sha256']
 text=(inputs/'swap.swp').read_text(encoding='cp1252')
 one=lambda key:re.search(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',text)[1].strip()
 clock=(date.fromisoformat(one('TSTART'))-date(1900,1,1)).days+1
 bottom=int(one('SWBOTB'))
 if int(one('SWBBCFILE'))==1:
  name=one('BBCFIL').strip("'");body=(inputs/(name if name.lower().endswith('.bbc') else name+'.bbc')).read_text(encoding='cp1252')
  bottom=int(re.search(r'(?mi)^\s*SWBOTB\s*=\s*(\d+)',body)[1])
 flags=int(one('SWBBCFILE'))+2*int(one('SWDRA'))+4*int(one('SWETR'))+8*int(one('SWDIVIDE'))
 et=int(one('SWETR'))
 has=lambda key:re.search(r'(?mi)^\s*'+key+r'\s*=',text) is not None
 if has('SWMETDETAIL'):weather=int(one('SWMETDETAIL'))
 else:
  assert et==1
  weather=0
 if has('SWRAIN'):rain=int(one('SWRAIN'))
 else:
  assert et==0 and weather==1
  rain=0
 domain=[54,meta['project']['nodes'],weather,rain,int(one('SWHEA')),int(one('SWCALT')),flags,bottom]
 assert domain[2:4] in ([0,3],[1,0]) and domain[-1] in range(1,9) and meta['identity']['tillage_weather54']['domain']==domain
 rows=lambda root:[json.loads(line) for line in (root/'daily.jsonl').read_bytes().splitlines()]
 warm=rows(profile/'trajectory');assert q['trajectory']['days']==q['days']==len(warm)==expected_days and q['trajectory']['status']=='SHORT_PASS';native=[]
 def check(root,row):
  data,_=checkpoint((root/('accepted-column-1-day-'+str(row['day'])+'.zip')).read_bytes());raw=data['macro.bin'];assert raw[:8]==b'S5TLP054'
  total=struct.unpack_from('<q',raw,len(raw)-8)[0];assert 328<=total<=len(raw)-8;prefix=raw[:-total];assert len(prefix)>=156
  a,b=struct.unpack_from('<8i',prefix,len(prefix)-108),struct.unpack_from('<8i',prefix,len(prefix)-76);assert list(a)==domain and a==b
  t,wet,dry,wet_copy,dry_copy,size=struct.unpack_from('<5di',prefix,len(prefix)-44)
  assert size==108 and all(map(math.isfinite,(t,wet,dry))) and t==clock+row['day'] and 0<=wet<=1 and 0<=dry<=1 and (wet,dry)==(wet_copy,dry_copy) and [wet,dry]==row['weather_root_memory']
  native.append(dict(day=row['day'],root_prefix_sha256=H(prefix[-108:]),clock=t,original_root_witness=[wet,dry]))
 for row in warm:check(profile/'trajectory',row)
 observations=0
 for cold in q['cold']:
  root=resolve(cold['actual_output']);actual=rows(root);expected=warm[cold['start']:cold['end']]
  assert len(actual)==len(expected) and cold['exact_complete_native'] and cold['origin_unchanged']
  for a,b in zip(actual,expected):assert a['day']==b['day'] and a['weather_root_memory']==b['weather_root_memory'];observations+=1
  assert actual and actual[-1]['day']==cold['end'];check(root,actual[-1])
 nonzero=sum(any(value!=0 for value in row['weather_root_memory']) for row in warm);assert nonzero>0
 nonzero_origins=[v['start'] for v in q['cold'] if any(warm[v['start']-1]['weather_root_memory'])];assert nonzero_origins
 return dict(status='INDEPENDENT_TYPED_WEATHER_BOUNDARY54_ROOT_CARRY_WITNESS_AND_EXACT_COLD_PASS',actual_binary_producer=q['actual_binary_producer_source'],actual_BUILD_sha256=H(build),primary_days=len(warm),nonzero_root_carry_days=nonzero,nonzero_root_cold_origin_days=nonzero_origins,own_cold_windows=len(q['cold']),cold_observations=observations,native_root_prefixes_checked=len(native),domain=domain,observations=native,root_uptake_equations_recomputed=False,original_physical_root_law_changed=False,original_source_BUILD_or_native_rewritten=False,model_or_compiler_executions=0,canonical_admission=False)


def audit_context(c,resolve,public_root,early_roots,producer,public_source,opt,platform,expected_days=35,origin_day=14):
 assert expected_days in (3,35) and origin_day==(1 if expected_days==3 else 14)
 profile=resolve(c['actual_profile']);bundle=resolve(c['actual_bundle']);qraw=(profile/'RESULT.json').read_bytes();q=json.loads(qraw);inputs=resolve(q['input_root']);build=(bundle/'BUILD.json').read_bytes();meta=json.loads(build)
 assert q['actual_binary_producer_source']==producer and H(build)==q['actual_BUILD_sha256'];source_identity(meta,producer)
 for key in ['donor_flags','kernel_flags']:assert all(v in meta['identity'][key] for v in ['-'+opt,'-ffp-contract=off','-march=x86-64','-mtune=generic'])
 body=(inputs/'swap.swp').read_text(encoding='cp1252')
 if int(re.search(r'(?mi)^\s*SWBBCFILE\s*=\s*(\d+)',body)[1])==1:
  name=re.search(r"(?mi)^\s*BBCFIL\s*=\s*'([^']+)'",body)[1]
  body=(inputs/(name if name.lower().endswith('.bbc') else name+'.bbc')).read_text(encoding='cp1252')
 bottom=int(re.search(r'(?mi)^\s*SWBOTB\s*=\s*(\d+)',body)[1]);assert bottom in range(1,9)
 expected_policy=('tillage-cauchy-strict-water-1e-12-pond-jacobian48-v3' if bottom==3 else 'tillage-strict-water-1e-12-pond-jacobian48-v2' if bottom in (2,4,6,7) else 'strict-water-always-polish-v1')
 assert meta['identity']['water_polish_policy']==expected_policy
 for name,digest in meta['executable_sha256'].items():assert H((bundle/('day_'+name+('.exe' if platform=='Windows' else ''))).read_bytes())==digest
 source=subprocess.check_output(['git','show',producer+':app/hybrid_water/tillage_weather54.py'],cwd=R)
 assert meta['identity']['tillage_weather54']['source_sha256'] in [H(source),H(source.replace(b'\n',b'\r\n'))]
 if 'actual_profile_RESULT_sha256' in c:assert H(qraw)==c['actual_profile_RESULT_sha256'] and H(build)==c['actual_BUILD_sha256']
 science=observe(profile,bundle,inputs,resolve);original=c['tillage'];metric='maximum_water_law_error'
 assert {k:v for k,v in science.items() if k!=metric}=={k:v for k,v in original.items() if k!=metric}
 assert all(math.isfinite(v) and 0<=v<=1e-10 for v in [science[metric],original[metric]]) and science['days']==expected_days and len(science['cold'])>=(8 if expected_days==35 else 1)
 root=root_science(profile,bundle,inputs,resolve,expected_days);assert root==c['root']
 temperature=None
 if c['mode']!='numerical':
  temperature=thermal(profile,inputs,resolve)
  strip=lambda value:{k:([{a:b for a,b in v.items() if a not in ['path','maximum_temperature_error']} for v in x] if k=='observations' else x) for k,x in value.items()}
  assert strip(temperature)==strip(c['temperature'])
  for actual,prior in zip(temperature['observations'],c['temperature']['observations']):assert all(math.isfinite(v) and 0<=v<=1e-12 for v in [actual['maximum_temperature_error'],prior['maximum_temperature_error']])
 else:assert c['temperature']['scope']=='INHERITED_ORIGINAL_NUMERICAL_HEAT_PROCESS_AND_EXACT_COMPLETE_NATIVE_COLD_IDENTITY' and c['temperature']['new_heat_equation'] is False
 refusals=positive=0
 for native in c['compiled']:
  assert native['status']=='ACTUAL_WEATHER_BOUNDARY54_COMPILED_TILLAGE_AND_TYPED_ROOT_GUARDS_PASS' and native['physical_model_days']==0 and native['actual_original_binary_producer']==producer and native['actual_reader_BUILD_sha256']==H(build)
  day=native['day'];origin=(profile/('trajectory/accepted-column-1-day-'+str(day)+'.zip')).read_bytes();genuine,_=checkpoint(origin);assert H(origin)==native['actual_original_checkpoint_sha256']
  roots=root_edits(genuine['macro.bin']);horizons=same_horizon_mutants(genuine['macro.bin']);roles=set();yes_count=0;no_count=0
  for item in native['controls']:
   target=resolve(item['actual_output']);raw=(target/'origin/macro.bin').read_bytes();stdout=(target/'donor.stdout').read_bytes();stderr=(target/'donor.stderr').read_bytes();yes=item['role'].startswith('genuine')
   assert H(raw)==item['sha256'] and item['ready']==yes and b'HYBRID_DAY_RETURN' not in stdout
   footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160
   assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0]
   if yes:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and not stderr and item['returncode']==100 and item['receipt_refusal'] is None;yes_count+=1
   else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and item['returncode'] not in (0,100) and item['receipt_refusal'];no_count+=1
   if item['role'] in roots:assert raw==roots[item['role']];roles.add(item['role'])
   elif not yes:assert raw[:footer]==genuine['macro.bin'][:footer]
   if item['role'] in horizons:assert raw==horizons[item['role']]
  assert roles==set(roots) and (yes_count,no_count)==(2,27);refusals+=no_count;positive+=yes_count
 public=c['public'];pub=resolve(public_root);assert json.loads((pub/'RESULT.json').read_bytes())==public
 assert all(public[k] for k in ['discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact']) and public['public_endpoints']==4 and public['origin_day']==origin_day and public['full_qualified_periods_reexecuted']==0
 assert public['original_origin_sha256']==H((profile/('trajectory/accepted-column-1-day-'+str(origin_day)+'.zip')).read_bytes())
 for folder,day in [('external/trial-1',origin_day+1),('external/trial-2',origin_day+1),('external',origin_day+1),('recovered/trial-1',origin_day+2)]:
  filename='accepted-column-1-day-'+str(day)+'.zip';actual,manifest=checkpoint((pub/folder/filename).read_bytes());warm,_=checkpoint((profile/'trajectory'/filename).read_bytes())
  assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==meta['binding'] and all(actual[k]==warm[k] for k in ['macro.bin','result.end'])
  coupling=manifest['binding'].get('external_daily')
  if folder=='external':
   body=subprocess.check_output(['git','show',public_source+':app/hybrid_water/daily_coupling.py'],cwd=R)
   assert {k:v for k,v in coupling.items() if k!='source_sha256'}==dict(version=1,coupling_id='tillage48-original-output',forcing='original-project') and coupling['source_sha256'] in [H(body),H(body.replace(b'\n',b'\r\n'))]
  else:assert coupling is None
 early_count=0
 assert len(c['early'])==len(early_roots)==2
 for early,path in zip(c['early'],early_roots):
  folder=resolve(path);assert json.loads((folder/'RESULT.json').read_bytes())==early and early['model_process_attempts']==early['model_prepare_attempts']==[] and early['physical_model_days']==0 and early['genuine_initial_reader_accepted'] and early['native_constructor_refusals_before_prepare']
  origin=profile/('trajectory/accepted-column-1-day-'+str(origin_day)+'.zip') if early['adopt_native'] else resolve(public['actual_current_reader_checkpoint']);data=origin.read_bytes();genuine,_=checkpoint(data);assert H(data)==early['actual_origin_sha256'];roots=root_edits(genuine['macro.bin']);roles=set()
  for item in early['controls']:
   raw=(folder/(item['role']+'.zip')).read_bytes();parts,_=checkpoint(raw);assert H(raw)==item['forged_zip_sha256'] and H(parts['macro.bin'])==item['mutant_native_sha256'] and item['error']
   if item['role'] in roots:assert parts['macro.bin']==roots[item['role']];roles.add(item['role'])
  assert roles==set(roots) and len(early['controls'])==15;early_count+=len(early['controls'])
 assert (refusals,positive,early_count)==(27*len(c['compiled']),2*len(c['compiled']),30)
 return dict(mode=c['mode'],optimization=opt,platform=platform,actual_binary_producer=producer,actual_public_reader=public_source,actual_BUILD_sha256=H(build),science=science,water_diagnostic=dict(original=original[metric],recomputed=science[metric],unchanged_node_bound=1e-10),temperature=temperature,root=root,compiled_refusals=refusals,genuine_compiled=positive,public_endpoints=4,early_refusals=early_count,compiler_executions=0,model_executions=0)
