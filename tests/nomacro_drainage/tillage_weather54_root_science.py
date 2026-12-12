"""Independently decode root-prefix bytes against original read-only witnesses.

This verifies state custody and exact recovery, not a new root uptake law.
"""
from pathlib import Path
import hashlib,json,math,struct,zipfile
from explicit_bottom9_runtime import m
H=lambda raw:hashlib.sha256(raw).hexdigest()

def observe(profile,inputs,bundle=None):
 profile,inputs=Path(profile),Path(inputs);q=json.loads((profile/'RESULT.json').read_bytes())
 bundle=Path(bundle or q['build_root']);build=(bundle/'BUILD.json').read_bytes();assert H(build)==q['actual_BUILD_sha256']
 policy=json.loads(build)['identity']['water_polish_policy']
 project=m.e.load(inputs,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference='tillage-saturated-redistribution-reference48-v1',water_polish_policy=policy)
 s=m.e.switches((inputs/'swap.swp').read_text(encoding='cp1252'))
 boundary=s
 if s['SWBBCFILE']==1:
  import re
  name=re.search(r"(?mi)^\s*BBCFIL\s*=\s*'([^']+)'",(inputs/'swap.swp').read_text(encoding='cp1252'))[1]
  boundary=m.e.switches((inputs/(name if name.lower().endswith('.bbc') else name+'.bbc')).read_text(encoding='cp1252'))
 flags=s['SWBBCFILE']+2*s['SWDRA']+4*s['SWETR']+8*s['SWDIVIDE']
 domain=[54,project.nodes,s['SWMETDETAIL'],s['SWRAIN'],s['SWHEA'],s['SWCALT'],flags,boundary['SWBOTB']]
 assert q['trajectory']['days']==q['days'] and q['trajectory']['status']=='SHORT_PASS'
 warm=m.rows(profile/'trajectory');assert len(warm)==q['days'];native=[]
 def check_native(root,row):
  path=root/('accepted-column-1-day-'+str(row['day'])+'.zip')
  with zipfile.ZipFile(path) as z:raw=z.read('macro.bin')
  assert raw[:8]==b'S5TLP054';total=struct.unpack_from('<q',raw,len(raw)-8)[0];assert 328<=total<=len(raw)-8
  prefix=raw[:-total];assert len(prefix)>=156
  first,second=struct.unpack_from('<8i',prefix,len(prefix)-108),struct.unpack_from('<8i',prefix,len(prefix)-76)
  assert list(first)==domain and first==second
  clock,wet,dry,wet_copy,dry_copy,size=struct.unpack_from('<5di',prefix,len(prefix)-44)
  assert size==108 and all(map(math.isfinite,(clock,wet,dry))) and clock==project.start_clock+row['day']
  assert 0<=wet<=1 and 0<=dry<=1 and (wet,dry)==(wet_copy,dry_copy)
  assert [wet,dry]==row['weather_root_memory']
  native.append(dict(day=row['day'],root_prefix_sha256=H(prefix[-108:]),clock=clock,original_root_witness=[wet,dry]))
 for row in warm:check_native(profile/'trajectory',row)
 cold_records=0
 for cold in q['cold']:
  root=Path(cold['actual_output']);actual=m.rows(root);expected=warm[cold['start']:cold['end']]
  assert len(actual)==len(expected) and cold['exact_complete_native'] and cold['origin_unchanged']
  for a,b in zip(actual,expected):
   assert a['day']==b['day'] and a['weather_root_memory']==b['weather_root_memory'];cold_records+=1
  assert actual and actual[-1]['day']==cold['end'];check_native(root,actual[-1])
 nonzero=sum(any(value!=0 for value in row['weather_root_memory']) for row in warm)
 nonzero_origins=[v['start'] for v in q['cold'] if any(warm[v['start']-1]['weather_root_memory'])]
 assert nonzero_origins,'Cold origins did not exercise nonzero saved root state'
 assert nonzero>0,'Root state coverage remains zero-only'
 return dict(status='INDEPENDENT_TYPED_WEATHER_BOUNDARY54_ROOT_CARRY_WITNESS_AND_EXACT_COLD_PASS',actual_binary_producer=q['actual_binary_producer_source'],actual_BUILD_sha256=q['actual_BUILD_sha256'],primary_days=len(warm),nonzero_root_carry_days=nonzero,nonzero_root_cold_origin_days=nonzero_origins,own_cold_windows=len(q['cold']),cold_observations=cold_records,native_root_prefixes_checked=len(native),domain=domain,observations=native,root_uptake_equations_recomputed=False,original_physical_root_law_changed=False,original_source_BUILD_or_native_rewritten=False,model_or_compiler_executions=0,canonical_admission=False)
