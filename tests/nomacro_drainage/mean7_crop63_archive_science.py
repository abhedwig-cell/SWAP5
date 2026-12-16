"""Independent retained crop63 stock/flux, native point laws and cold observations.

Absolute original file paths resolve explicitly into named immutable archives.
No working directory, source, BUILD or HEAD identity is projected or rewritten.
"""
from decimal import Decimal,localcontext
import csv,hashlib,io,json,math,struct,zipfile
from coefficient55_archive_science import materialize,rows
from mean7_thermal62_archive_science import checkpoint,table,STATUS
from mean7_thermal62_native_law_science import native_law
from initial_profile_age_ledger import read as age_ledger
from original_output_files import compare
from mean7_thermal62_archive_science import scalar
H=lambda b:hashlib.sha256(b).hexdigest()


class Sources:
 def __init__(self,stores,roots):
  self.stores=stores;self.roots={p.replace('\\','/').rstrip('/'):v for p,v in roots.items()}
  self.names={key+'/'+n:pin for key,store in stores.items() for n,pin in store.names.items()}
 def get(self,name):
  key,relative=name.split('/',1);return self.stores[key].get(relative)
 def absolute(self,path):
  path=path.replace('\\','/')
  for root,prefix in sorted(self.roots.items(),key=lambda v:-len(v[0])):
   if path==root:return prefix
   if path.startswith(root+'/'):return prefix+'/'+path[len(root)+1:]
  raise AssertionError('No explicit retained source for original absolute path: '+path)


def positive(a,profile,input_prefix,target):
 raw=a.get(profile+'/RESULT.json');q=json.loads(raw);assert q['status']==STATUS and q['days']==4
 build=a.absolute(q['bundle']);br=a.get(build+'/BUILD.json');meta=json.loads(br)
 assert H(br)==q['actual_BUILD_sha256'] and meta['inputs']==q['input_inventory']
 inputs={n:a.get(input_prefix+'/'+n) for n in meta['inputs']}
 assert {n:H(b) for n,b in inputs.items()}==meta['inputs']
 for name,pin in meta['identity']['donor_generated'].items():assert H(a.get(build+'/'+name))==pin
 suffix='.exe' if 'Windows' in meta.get('platform','') else ''
 # Executable spelling is taken from the actual retained names, not a
 # platform label inferred from the observer's current operating system.
 for role in ('donor','kernel'):
  candidates=[build+'/day_'+role+s for s in ('','.exe') if build+'/day_'+role+s in a.names]
  assert len(candidates)==1 and H(a.get(candidates[0]))==meta['executable_sha256'][role]
 kind=q['actual_switches']['SWSOLU'];parameters=table(inputs['Kavg_Szymkiewicz_0001_0034.unf'])
 target.mkdir();full=target/'profile';materialize(a,profile,full)
 (full/'trajectory/original/donor.stdout').write_bytes(a.get(profile+'/trajectory/original/donor.stdout'))
 daily=rows(a.get(profile+'/trajectory/daily.jsonl'));assert len(daily)==4
 maximum=prefix_max=total=Decimal(0);chemical=chemical_prefix=Decimal(0);flows=[Decimal(0)]*6
 with localcontext() as ctx:
  ctx.prec=100
  for day,r in enumerate(daily,1):
   assert r['day']==day and r['committed'] is True
   if day>1:assert r['stock_start_cm']==daily[day-2]['stock_end_cm']
   error=sum(r['stock_start_cm'])-sum(r['stock_end_cm'])+sum(r['external_flux_cm'][:7])-sum(r['external_flux_cm'][7:])
   total+=error;maximum=max(maximum,abs(error));prefix_max=max(prefix_max,abs(total))
   assert max(abs(error),abs(total),abs(r['kernel_residual_cm']))<=Decimal('1e-10')
   if kind==1:
    ledger=r['solute_ledger_mg_cm2'];first,last=r['solute_start_mg_cm2'],r['solute_end_mg_cm2']
    error=last-first-sum(ledger[2:5])+sum(ledger[5:8]);chemical=max(chemical,abs(error))
    flows=[x+y for x,y in zip(flows,ledger[2:8])]
    prefix=last-daily[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);chemical_prefix=max(chemical_prefix,abs(prefix))
    assert max(abs(error),abs(prefix),abs(last-ledger[0]))<=Decimal('1e-10')
    assert (ledger[6]>0 if q['actual_switches']['SWDC']==1 else ledger[6]==0)
 checkpoints={day:checkpoint(a.get(profile+'/trajectory/accepted-column-1-day-'+str(day)+'.zip'),meta,parameters,inputs,day) for day in (1,2,4)}
 cold=rows(a.get(profile+'/own-cold-2/daily.jsonl'))
 canonical=lambda r:{k:v for k,v in r.items() if k!='revision'}
 assert list(map(canonical,cold))==list(map(canonical,daily[2:4]))
 endpoint=checkpoint(a.get(profile+'/own-cold-2/accepted-column-1-day-4.zip'),meta,parameters,inputs,4)
 assert endpoint['native']==checkpoints[4]['native'] and endpoint['end']==checkpoints[4]['end']
 output=compare(full/'trajectory/original',full/'own-cold-2/original',meta['identity']['original_output'],2,4,meta['project']['start_date']);assert output
 age=None
 if kind==2:
  initial=next(tuple(map(float,line.split()[1:])) for line in a.get(profile+'/trajectory/original/donor.stdout').decode().splitlines() if line.startswith('HYBRID_AGE_CUMULATIVE '))
  age=age_ledger([json.loads(v) for v in a.get(profile+'/trajectory/daily.jsonl').splitlines()],initial)
 elif kind==1:
  assert daily[0]['solute_start_mg_cm2']>0
  if any(r['drainage_outward_cm']>0 or r['bottom_outward_cm']>0 for r in daily):assert any(r['solute_ledger_mg_cm2'][5]>0 for r in daily)
 return dict(report=dict(status='INDEPENDENT_RETAINED_CROP63_WATER_CONSTITUENT_FULL_NATIVE_COLD_AND_ORIGINAL_OUTPUT_PASS',
             actual_model_producer=q['actual_source'],actual_BUILD_sha256=H(br),profile_result_sha256=H(raw),
             daily_water_max_cm=str(maximum),every_prefix_water_max_cm=str(prefix_max),
             daily_CDE_max_mg_cm2=str(chemical),every_prefix_CDE_max_mg_cm2=str(chemical_prefix),AGE=age,
             checkpoints=[v['observation'] for v in checkpoints.values()]+[endpoint['observation']],
             exact_complete_native_cold=True,original_output=output,compiler_executions=0,model_executions=0),
             inputs=inputs,meta=meta,checkpoints=checkpoints,daily=[json.loads(v) for v in a.get(profile+'/trajectory/daily.jsonl').splitlines()],profile=q,build=build)


def native(a,probe,physical):
 raw=a.get(probe+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='REAL_ORIGINAL_RESTORED_CROP_ROOT_THERMAL_READ_ONLY_WITNESS_ZERO_MODEL_DAYS_PASS'
 assert q['actual_BUILD_sha256']==physical['report']['actual_BUILD_sha256'] and q['actual_model_producer']==physical['profile']['actual_source']
 assert q['physical_model_days']==0 and q['Fortran_compiler_commands']==2 and q['native_initializations']==3
 for command in q['commands']:
  for stream in ('stdout','stderr'):assert H(a.get(probe+'/'+command['role']+'.'+stream))==command[stream+'_sha256']
  assert command['returncode']==(100 if command['role'].startswith('native-day-') else 0)
  if command['role'].startswith('native-day-'):
   stdout=a.get(probe+'/'+command['role']+'.stdout')
   assert b'HYBRID_READY' in stdout and b'HYBRID_DAY_RETURN' not in stdout
 for item in q['actual_linked_objects'].values():assert H(a.get(a.absolute(item['path'])))==item['sha256']
 compile_command=q['commands'][0]['command'];link=q['commands'][1]['command']
 assert H(a.get(a.absolute(compile_command[-1])))==q['probe_object_sha256']
 assert H(a.get(a.absolute(link[2])))==q['probe_executable_sha256']
 source=a.get(probe+'/readonly-theta-main.f90');original=a.get(probe+'/original-swap_main.f90')
 assert H(original)==physical['meta']['identity']['donor_generated']['swap_main.f90'] and H(source)==q['source_inverse']['probe_sha256']
 text=source.decode('cp1252').replace('\r\n','\n');at=text.index('   block\n      integer::witness_unit\n');end=text.index('   end block\n',at)+len('   end block\n')
 text=text[:at]+text[end:];text=text.replace('use MOD_grid, only: numnod,dz','use MOD_grid, only: numnod',1)
 imports='use Variables, only: t1900, flrunend, h, gwl, qbot,theta\nuse MOD_SoilTemperature,only:tsoil\nuse plant_interface,only:rd,lai,dvs,wrt,noddrz,croptype,icrop\nuse MOD_cropdevelopment,only:wroot_node,wroot_node_top,cumdens_top,lrv_node\nuse MOD_wofost,only:s_act'
 assert text.count(imports)==1;text=text.replace(imports,'use Variables, only: t1900, flrunend, h, gwl, qbot',1)
 assert text==original.decode('cp1252').replace('\r\n','\n')
 observations=[]
 for item in q['observations']:
  day=item['day'];w=a.get(probe+'/day-'+str(day)+'/original/native-crop-root-temperature-witness.bin')
  assert H(w)==item['native_theta_dz_sha256'] and len(w)==1976
  saved=physical['checkpoints'][day];law=native_law(w[:820],saved['native'],saved['end'],physical['inputs'],physical['daily'][day-1])
  nodes,kind,occurrence,rd,lai_mirror,dvs,wrt_mirror=struct.unpack_from('<3i4d',w,820)
  mass=struct.unpack_from('<34d',w,864);density=struct.unpack_from('<34d',w,1136);cumulative=struct.unpack_from('<35d',w,1408)
  wrt,lai=struct.unpack('<2d',w[-16:]);widths=struct.unpack_from('<34d',w,276)
  assert all(math.isfinite(v) for v in (rd,dvs,lai_mirror,wrt_mirror,wrt,lai,*mass,*density,*cumulative))
  entry=dict(day=day,nodes_in_rootzone=nodes,crop_type=kind,occurrence=occurrence,RD_cm=rd,DVS=dvs,
             restored_WOFOST_WRT_kg_ha=wrt,restored_WOFOST_LAI=lai,READY_interface_WRT_kg_ha=wrt_mirror,READY_interface_LAI=lai_mirror,
             witness_sha256=H(w),thermal=law)
  if day==2:
   assert nodes>=2 and rd>0 and dvs>0 and occurrence==1
   if kind==2:
    assert wrt>0 and lai>0
    expected_mass=[(cumulative[i+1]-cumulative[i])*wrt for i in range(nodes)]
    expected=[0.]+[.5*(mass[i-1]/widths[i-1]+mass[i]/widths[i]) for i in range(1,nodes)]
    expected[0]=max(0.,2*mass[0]/widths[0]-expected[1]);expected=[v*.01 for v in expected]
    limit=128*2**-52*max(1.,wrt,*mass,*density)
    assert max(abs(x-y) for x,y in zip(mass,expected_mass))<=limit
    assert max(abs(x-y) for x,y in zip(density,expected))<=limit and abs(math.fsum(mass[:nodes])-wrt)<=limit
    entry['dimensional_point_law_pass']=True
   else:assert kind==1 and wrt==0 and all(v==0 for v in mass)
  elif day==1:assert nodes==0 and rd==0 and dvs==0 and occurrence==1
  else:assert nodes==0 and rd==0 and occurrence==2
  observations.append(entry)
 assert [v['day'] for v in observations]==[1,2,4]
 return dict(status='INDEPENDENT_RETAINED_CROP63_NATIVE_OBJECT_SOURCE_GROWTH_ROOT_DIMENSIONS_THERMAL_POINT_LAWS_PASS',
             crop_type=observations[1]['crop_type'],observations=observations,original_native_probe_result_sha256=H(raw),
             actual_original_linked_objects=len(q['actual_linked_objects']),compiler_executions=0,model_executions=0)


def stress(a,profile,physical):
 raw=a.get(profile+'/trajectory/original/result_output.csv')
 lines=[line for line in raw.decode('cp1252').splitlines() if line and not line.startswith('*')]
 data=list(csv.DictReader(lines));assert len(data)==5
 result=[]
 for day,row in enumerate(data[1:],1):
  actual,potential,dry,wet=[float(row[k]) for k in ('TACT','TPOT','TREDDRY','TREDWET')]
  assert all(math.isfinite(v) and v>=0 for v in (actual,potential,dry,wet))
  assert abs(actual-physical['daily'][day-1]['external_flux_cm'][9])<=1e-10
  assert abs(potential-actual-dry-wet)<=1e-10
  result.append(dict(day=day,actual_root_uptake_cm=actual,potential_root_uptake_cm=potential,drought_reduction_cm=dry,oxygen_reduction_cm=wet))
 assert all(v['actual_root_uptake_cm']>0 for v in result[1:])
 control=json.loads(physical['inputs']['mean7-crop-reference.json']);dry=scalar(physical['inputs']['swap.swp'],'GWLI')<-1000
 if dry:assert any(v['drought_reduction_cm']>0 for v in result)
 elif control['crop_type']==2:assert any(v['oxygen_reduction_cm']>0 for v in result)
 return dict(status='INDEPENDENT_RETAINED_ACTIVE_ROOT_UPTAKE_AND_ACTUAL_SELECTED_STRESS_FLUXES_PASS',
             actual_csv_sha256=H(raw),selected_stress='drought' if dry else 'oxygen' if control['crop_type']==2 else 'measured_no_reduction_in_wet_simple_fixture',days=result)


def public(a,prefix,profile,physical,coupling_source):
 raw=a.get(prefix+'/RESULT.json');q=json.loads(raw);meta=physical['meta']
 assert q['status']=='PUBLIC_CROP63_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS'
 assert q['actual_BUILD_sha256']==physical['report']['actual_BUILD_sha256']
 assert q['actual_original_profile_result_sha256']==H(a.get(profile+'/RESULT.json'))
 assert q['physical_Fortran_compiler_executions']==0 and (q['public_endpoints'],q['one_day_physical_trials'],q['accepted_public_days'])==(8,4,2)
 assert all(q[k] for k in ('discard_no_state_advance','replay_exact','disk_recovery_following_day_exact','complete_native_endpoint_exact'))
 assert q['actual_public_window']==[2,4]
 origin=a.get(profile+'/trajectory/accepted-column-1-day-2.zip');assert H(origin)==q['actual_origin_sha256']
 states={}
 for role,name,day in [('discarded3','public/trial-1/accepted-column-1-day-3.zip',3),
      ('replayed3','public/trial-2/accepted-column-1-day-3.zip',3),('accepted3','public/accepted-column-1-day-3.zip',3),
      ('discarded4','recovered/trial-1/accepted-column-1-day-4.zip',4),('replayed4','recovered/trial-2/accepted-column-1-day-4.zip',4),
      ('accepted4','recovered/accepted-column-1-day-4.zip',4)]:
  with zipfile.ZipFile(io.BytesIO(a.get(prefix+'/'+name))) as z:
   manifest=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in ('macro.bin','result.end')}
  assert manifest['files']=={n:H(b) for n,b in files.items()}
  expected_binding={**meta['binding'],'external_daily':dict(version=1,source_sha256=H(coupling_source),coupling_id='mean7-crop63',forcing='original-project')} if role.startswith('accepted') else meta['binding']
  assert manifest['binding']==expected_binding
  assert manifest['receipt']['day']==day
  physical_receipt={k:v for k,v in manifest['receipt'].items() if k not in ('revision','coupling')}
  expected={k:v for k,v in physical['daily'][day-1].items() if k not in ('revision','coupling')}
  assert physical_receipt==expected
  states[role]=files
 assert states['discarded3']==states['replayed3']==states['accepted3']
 assert states['discarded4']==states['replayed4']==states['accepted4']
 assert states['accepted4']=={n:physical['checkpoints'][4][k] for n,k in [('macro.bin','native'),('result.end','end')]}
 return dict(status='INDEPENDENT_RETAINED_CROP63_PUBLIC_DISCARD_REPLAY_ACCEPT_RECOVERY_ALL_NATIVE_ENDPOINTS_PASS',
             actual_result_sha256=H(raw),public_endpoints=8,one_day_trials_separate=4,accepted_public_days=2,
             original_coupling_source_sha256=H(coupling_source),compiler_executions=0,model_executions=0)
