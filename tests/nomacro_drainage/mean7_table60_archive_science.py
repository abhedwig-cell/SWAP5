"""Independent reads of actual retained mean7 inputs, native state and budgets.

No production mean7 parser, footer validator, compiler or model is executed.
"""
from pathlib import Path
from decimal import Decimal,localcontext
from datetime import date
import hashlib,io,json,math,struct,zipfile
import bisect
from coefficient55_archive_science import materialize,rows
from original_output_files import compare
H=lambda b:hashlib.sha256(b).hexdigest()
F=struct.Struct('<8s12i64s64s64s64sddi')


def table(raw,expected_nodes=34):
 records=[];at=0
 while at<len(raw):
  n=struct.unpack_from('<i',raw,at)[0];assert n>=0 and at+n+8<=len(raw)
  assert struct.unpack_from('<i',raw,at+4+n)[0]==n
  records.append(raw[at+4:at+4+n]);at+=n+8
 assert at==len(raw) and len(records)==5 and len(records[0])==20
 profile,layers,nodes,count,log81=struct.unpack('<5i',records[0]);assert profile==1 and 1<=layers<=25 and nodes==expected_nodes and log81 in (0,1)
 assert len(records[1])==4*nodes and len(records[2])==8*nodes and len(records[3])==8*count and len(records[4])==8*(nodes+1)*count*count
 layer=struct.unpack('<'+str(nodes)+'i',records[1]);dz=struct.unpack('<'+str(nodes)+'d',records[2]);axis=struct.unpack('<'+str(count)+'d',records[3]);values=struct.unpack('<'+str((nodes+1)*count*count)+'d',records[4])
 assert all(1<=v<=layers for v in layer) and all(math.isfinite(v) and v>0 for v in dz)
 assert all(math.isfinite(v) for v in axis) and all(math.isfinite(v) and v>=0 for v in values)
 assert all((b<a if log81 else b>a) for a,b in zip(axis,axis[1:])) and (not log81 or count==81)
 # Original sequential file is bottom-fastest, then top, then boundary.
 # Genuine witness is Fortran array order: boundary-fastest, then top, bottom.
 native=records[3]+b''.join(records[4][8*(b*count*count+i*count+j):8*(b*count*count+i*count+j+1)] for j in range(count) for i in range(count) for b in range(nodes+1))
 return dict(header=[1,nodes,layers,count,log81,7],sha256=H(raw),native_parameter_bits=native,words=len(native)//8,axis=axis,values=values)


def numeric(a,prefix,build,expected_source,source_LF):
 raw=a.get(prefix+'/RESULT.json');q=json.loads(raw);assert q['status']=='SMALL_ACTUAL_ORIGINAL_MEAN7_NUMERIC_A_PASS_NOT_DISPATCHED_OR_ADMITTED' and q['actual_source']==expected_source
 assert q['primary_model_periods']==0 and q['full_application_or_restart_qualified'] is False
 for name,pin in q['source_files'].items():
  b=a.get(build+'/'+name);assert H(b)==pin['sha256'] and a.get(prefix+'/'+name)==b
  if name!='driver.f90':assert H(b.replace(b'\r\n',b'\n'))==source_LF[name]
 for name,pin in {**q['objects'],**q['actual_module_files']}.items():assert H(a.get(build+'/'+name))==pin
 exe=build+('/mean7.exe' if expected_source=='42fecc950489afacf5e2e5f5ca46e501bc6852c4' else '/mean7');assert H(a.get(exe))==q['executable_sha256']
 for number,cmd in enumerate(q['commands'],1):
  assert cmd['returncode']==0
  for tail in ['stdout','stderr']:assert H(a.get(prefix+'/'+str(number)+'.'+tail))==cmd[tail+'_sha256']
 observations=[]
 for index,name in enumerate(['ordinary','log81'],8):
  t=table(a.get(prefix+'/'+name+'/Kavg_Szymkiewicz_0001_0002.unf'),expected_nodes=2);axis=t['axis'];n=len(axis);points=a.get(prefix+'/'+name+'/queries.txt').decode().splitlines();output=a.get(prefix+'/'+str(index)+'.stdout').decode().splitlines();assert len(points)==len(output)
  nodes=0;worst=Decimal(0)
  with localcontext() as context:
   context.prec=80;D=Decimal.from_float
   for requested,actual in zip(points,output):
    b,x,y=requested.split();b=int(b);x=float(x);y=float(y);tokens=actual.split();assert len(tokens)==4 and int(tokens[0])==b
    words=[struct.pack('<Q',int(v,16)) for v in tokens[1:]];assert words[0]==struct.pack('<d',x) and words[1]==struct.pack('<d',y);value=struct.unpack('<d',words[2])[0];assert math.isfinite(value)
    ordered=[-v for v in axis] if name=='log81' else axis
    xx,yy=(-x,-y) if name=='log81' else (x,y);i=max(0,min(n-2,bisect.bisect_right(ordered,xx)-1));j=max(0,min(n-2,bisect.bisect_right(ordered,yy)-1))
    u=(D(x)-D(axis[i]))/(D(axis[i+1])-D(axis[i]));v=(D(y)-D(axis[j]))/(D(axis[j+1])-D(axis[j]));at=lambda i,j:t['values'][b*n*n+i*n+j]
    corners=[at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)];expected=(1-u)*(1-v)*D(corners[0])+u*(1-v)*D(corners[1])+u*v*D(corners[2])+(1-u)*v*D(corners[3])
    scale=max(Decimal(1),abs(expected),*(abs(D(c)) for c in corners))*(1+abs(u))*(1+abs(v));limit=Decimal(128)*Decimal(2)**-52*scale;error=abs(D(value)-expected);assert error<=limit;worst=max(worst,error/limit)
    if x in axis and y in axis:assert words[2]==struct.pack('<d',at(axis.index(x),axis.index(y)));nodes+=1
  recorded=q['tables'][index-8];assert len(points)==recorded['queries'] and nodes==recorded['exact_all_matrix_nodes'] and t['sha256']==recorded['input_sha256']
  observations.append(dict(table=name,actual_queries=len(points),exact_parameter_node_bits=nodes,maximum_error_over_unchanged_conditioned_binary64_limit=str(worst)))
 assert sum(v['actual_queries'] for v in observations)==20100 and sum(v['exact_parameter_node_bits'] for v in observations)==19830
 return dict(status='INDEPENDENT_ORIGINAL_MEAN7_NUMERIC_RAW_A_20100_QUERIES_AND19830_EXACT_TABLE_NODES_PASS',actual_source=expected_source,actual_report_sha256=H(raw),optimization=q['optimization'],tables=observations,original_error_formatting_qualified=False,compiler_executions=0,model_executions=0,canonical_admission=False)


def checkpoint(raw,meta,parameters,day,public_source_sha=None):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  m=json.loads(z.read('checkpoint.json'));expected_binding=meta['binding']
  if public_source_sha is not None:expected_binding={**expected_binding,'external_daily':dict(version=1,source_sha256=public_source_sha,coupling_id='mean7-table60',forcing='original-project')}
  assert m['binding']==expected_binding and m['receipt']['day']==day
  for name,pin in m['files'].items():assert H(z.read(name))==pin
  native=z.read('macro.bin');assert native[:8]==b'S5WMT060' and len(native)>F.size
  f=F.unpack(native[-F.size:]);assert f[0]==b'S5KAV060' and list(f[1:7])==list(f[7:13])==parameters['header']
  assert f[13]==f[14]==parameters['sha256'].encode()
  expected=meta['identity']['mean7_table60'];assert f[15]==f[16]==expected['input_binding'].encode()
  identity=meta['identity'];assert identity['soil_table_policy'] is None
  # BUILD uses null for unchanged original TSPACK; the project policy has an
  # explicit name in its native-input binding. Do not equate null to any policy.
  binding=H(json.dumps(dict(inputs=sorted(meta['inputs'].items()),soil='original-tspack-v1',time=identity['time_step_policy'],water=identity['water_polish_policy'],nodes=meta['project']['nodes'],policy='original-explicit-mean7-little-endian-record32-input60-v1'),sort_keys=True,separators=(',',':')).encode());assert binding==expected['input_binding']
  assert expected['input_sha256']==parameters['sha256'] and expected['header']==parameters['header']
  assert math.isfinite(f[17]) and f[17]==f[18] and f[19]==332
  # Receipt and serialized original clock must identify the same accepted day.
  assert f[17]==(date.fromisoformat(meta['project']['start_date'])-date(1900,1,1)).days+1+day
  return dict(native=native,end=z.read('result.end'),manifest=m)


def positive(a,profile,build,initial,input_prefix,target,*,suffix,witness,native,public,witness_original=None):
 raw=a.get(profile+'/RESULT.json');q=json.loads(raw);assert q['status']=='BOUNDED_MEAN7_FOURDAY_WATER_DAILY_PREFIX_FULL_NATIVE_AND_USER_OUTPUT_EXACT_COLD_PASS_NOT_ADMITTED' and q['days']==4
 br=a.get(build+'/BUILD.json');meta=json.loads(br);assert H(br)==q['actual_BUILD_sha256'] and meta['inputs']==q['input_inventory']
 for role in ['donor','kernel']:assert H(a.get(build+'/day_'+role+suffix))==meta['executable_sha256'][role]
 for name,pin in meta['identity']['donor_generated'].items():assert H(a.get(build+'/'+name))==pin
 target.mkdir();inputs=target/'inputs';inputs.mkdir()
 for name,pin in meta['inputs'].items():
  b=initial.get(input_prefix+'/'+name);assert H(b)==pin;(inputs/name).write_bytes(b)
 parameters=table((inputs/'Kavg_Szymkiewicz_0001_0034.unf').read_bytes())
 full=target/'profile';materialize(a,profile,full);daily=rows((full/'trajectory/daily.jsonl').read_bytes());assert len(daily)==4
 maximum=prefix_max=total=Decimal(0)
 with localcontext() as context:
  context.prec=80
  for number,r in enumerate(daily,1):
   assert r['day']==number and r['committed'] is True
   residual=sum(r['stock_start_cm'])-sum(r['stock_end_cm'])+sum(r['external_flux_cm'][:7])-sum(r['external_flux_cm'][7:]);total+=residual
   maximum=max(maximum,abs(residual));prefix_max=max(prefix_max,abs(total));assert max(abs(residual),abs(total),abs(r['kernel_residual_cm']))<=Decimal('1e-10')
 assert any(r['stock_start_cm']!=r['stock_end_cm'] or any(v!=0 for v in r['external_flux_cm']) for r in daily)
 checkpoints={day:checkpoint((full/'trajectory'/f'accepted-column-1-day-{day}.zip').read_bytes(),meta,parameters,day) for day in [1,2,4]}
 cold=full/'own-cold-2';resumed=rows((cold/'daily.jsonl').read_bytes());canonical=lambda r:{k:v for k,v in r.items() if k!='revision'}
 assert list(map(canonical,resumed))==list(map(canonical,daily[2:4]))
 end=checkpoint((cold/'accepted-column-1-day-4.zip').read_bytes(),meta,parameters,4)
 assert end['native']==checkpoints[4]['native'] and end['end']==checkpoints[4]['end']
 output=compare(full/'trajectory/original',cold/'original',meta['identity']['original_output'],2,4,meta['project']['start_date']);assert output
 wr=a.get(witness+'/RESULT.json');w=json.loads(wr);assert w['status']=='ACTUAL_PRODUCTION_MEAN7_OBJECT_ALL_LOADED_PARAMETER_BITS_AND_READONLY_MAIN_INVERSE_PASS_ZERO_MODEL_DAYS' and w['actual_BUILD_sha256']==H(br)
 original=witness_original or witness;bits=a.get(original+'/original/mean7-input-witness.bin')
 assert struct.unpack('<6i',bits[:24])==tuple(parameters['header']) and bits[24:]==parameters['native_parameter_bits'] and H(bits)==w['actual_native_witness_sha256']
 assert w['actual_native_parameter_words']==parameters['words']
 out=a.get(original+'/actual-original-initialization.stdout');assert b'HYBRID_READY' in out and b'HYBRID_DAY_RETURN' not in out and b'Swap normal completion!' in out
 if witness_original:
  failed=a.get(original+'/RESULT.json');old=json.loads(failed);assert H(failed)==w['original_failed_report_sha256'] and old['status']=='FAILED_READONLY_MEAN7_NATIVE_WITNESS_NOT_MODEL_OR_ADMISSION'
  assert [v['returncode'] for v in old['commands']]==[0,0,100] and w['Fortran_compiler_commands_executed_this_read']==w['native_initializations_executed_this_read']==0
 main=a.get(build+'/swap_main.f90');assert a.get(original+'/original-swap_main.f90')==main and b'Call Exit(100)' in main
 nr=a.get(native+'/RESULT.json');n=json.loads(nr);assert n['status']=='TWENTY_SEVEN_GENUINE_COMPILED_MEAN7_FOOTER_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS' and n['actual_BUILD_sha256']==H(br) and n['physical_model_days']==n['Fortran_compiler_executions']==0 and len(n['controls'])==29
 for item in n['controls']:
  base=native+'/'+item['role'];b=a.get(base+'/origin/macro.bin');out=a.get(base+'/donor.stdout');err=a.get(base+'/donor.stderr');genuine=item['role'].startswith('genuine')
  assert H(b)==item['native_sha256'] and (b'HYBRID_READY' in out)==genuine and b'HYBRID_DAY_RETURN' not in out
  if genuine:assert b==checkpoints[2]['native'] and item['returncode']==100 and b'Swap normal completion!' in out
  else:
   assert b!=checkpoints[2]['native'] and item['returncode'] not in (0,100) and item['python_structural_refusal'] and item['public_constructor_refusal'] and not item['public_model_process_attempts']
   forged=a.get(base+'/coherent-manifest-forgery.zip');assert H(forged)==item['forged_zip_sha256']
   with zipfile.ZipFile(io.BytesIO(forged)) as z:
    m=json.loads(z.read('checkpoint.json'));assert z.read('macro.bin')==b and m['files']['macro.bin']==H(b)
 pr=a.get(public+'/RESULT.json');p=json.loads(pr);assert p['status']=='PUBLIC_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and p['actual_BUILD_sha256']==H(br) and p['actual_original_profile_result_sha256']==H(raw)
 assert p['physical_Fortran_compiler_executions']==0 and p['support_C_compiler_executions']==len(p['support_C_compiler_commands'])==2
 for cmd in p['support_C_compiler_commands']:assert Path(cmd['command'][0]).stem.lower() in ('cc','gcc','clang') and cmd['returncode']==0
 if suffix=='.exe':coupling_source=a.get('actual-indexed-methods/'+p['actual_observer']+'/app/hybrid_water/daily_coupling.py')
 else:
  with zipfile.ZipFile(io.BytesIO(a.get('source/actual-producer-source.zip'))) as z:coupling_source=z.read('app/hybrid_water/daily_coupling.py')
 accepted=a.get(public+'/recovered/'+p['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
 with zipfile.ZipFile(io.BytesIO(accepted)) as z:source_sha=json.loads(z.read('checkpoint.json'))['binding']['external_daily']['source_sha256']
 assert source_sha in {H(coupling_source),H(coupling_source.replace(b'\r\n',b'\n')),H(coupling_source.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))}
 end=checkpoint(accepted,meta,parameters,4,public_source_sha=source_sha)
 assert end['native']==checkpoints[4]['native'] and end['end']==checkpoints[4]['end']
 assert (p['public_endpoints'],p['one_day_physical_trials'],p['accepted_public_days'])==(8,4,2)
 diagnostics={}
 for name in a.names:
  if name.startswith(profile+'/') and Path(name).suffix.lower() in ('.wrn','.war','.log','.err','.stdout'):
   b=a.get(name);assert b'No convergence was reached' not in b;diagnostics[name]=H(b)
 assert diagnostics
 return dict(status='INDEPENDENT_ORIGINAL_MEAN7_INPUT_NATIVE_LOADED_BITS_WATER_DAILY_PREFIX_COLD_AND_PUBLIC_PASS',actual_model_producer=q['actual_source'],actual_BUILD_sha256=H(br),profile_result_sha256=H(raw),input_sha256=parameters['sha256'],native_header=parameters['header'],loaded_parameter_words=parameters['words'],daily_max_cm=str(maximum),every_prefix_max_cm=str(prefix_max),complete_cold_native_user_output_exact=True,user_output=output,compiled_native_refusals=27,genuine_controls=2,public_early_refusals=27,public_endpoints=8,public_one_day_trials=4,readonly_original_observer_failure_retained=witness_original is not None,diagnostics=diagnostics,compiler_executions=0,model_executions=0,canonical_admission=False)
