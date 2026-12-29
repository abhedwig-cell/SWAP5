"""Independent actual Git/ZIP Snow/crop68 native, cache, node-law and custody reads.

No compiler/model runs, no filesystem reconstruction of an old SOURCE or HEAD.
Absolute original paths are resolved only through explicit original archive roots.
"""
from pathlib import Path
from contextlib import ExitStack
from decimal import Decimal,localcontext
import argparse,hashlib,io,json,math,struct,subprocess,zipfile
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from coefficient55_checkpoint_science import native_records
from mean7_constituents61_archive_science import scalar
from mean7_table60_archive_science import table
from mean7_snow67_temperature_law import native_law
from mean7_snow_boundary69_native_science import PROBE_BLOCK_SHA256,crop_root

R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
WIN='SWKMEAN69_ORIGINAL_WINDOWS_B_JOINT_SNOW_LOWER_BOUNDARY_CROP_EVENT_NATIVE_CACHE_PUBLIC_AND_SOURCE_ROLES_RAW_V2'
PUBLIC='SWKMEAN67_ORIGINAL_UBUNTU_HTTP_CUSTODY_WINDOWS_PUBLIC_TRANSACTIONS_AND_OBSERVER_FAILURE_ROLES_RAW_V3'
NORMAL=lambda s:str(s).replace('\\','/').rstrip('/')


def checkpoint(body,meta,row):
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None and set(z.namelist())=={'checkpoint.json','result.end','macro.bin'}
  q=json.loads(z.read('checkpoint.json'));assert q['binding']==meta['binding'] and q['receipt']==row
  for name,pin in q['files'].items():assert H(z.read(name))==pin
  return z.read('macro.bin'),z.read('result.end')


def observe(a,profile,build,witness,input_root,mounts,external):
 get=lambda root,name:a.get(root+'/'+name)
 pr=get(profile,'RESULT.json');prior=json.loads(pr);br=get(build,'BUILD.json');meta=json.loads(br);wr=get(witness,'RESULT.json');q=json.loads(wr);identity=meta['identity']
 assert prior['status']=='SELECTED_SNOW_BOUNDARY69_EVENT_B_FOURDAY_LEDGER_FULL_NATIVE_COLD_AND_OUTPUT_PASS_INDEPENDENT_EVENT_CACHE_SCIENCE_PENDING' and prior['new_primary_model_days']==4
 assert q['status']=='REAL_ORIGINAL_RESTORED_SNOW_BOUNDARY69_CACHE_HYDRAULIC_MATRIX_WITNESS_PASS_ZERO_MODEL_DAYS' and q['physical_model_days']==0 and q['Fortran_compiler_commands']==2 and q['native_initializations']==4
 assert H(br)==prior['actual_BUILD_sha256']==q['actual_BUILD_sha256'] and q['actual_model_producer']==prior['actual_source'] and H(pr)==q['original_profile_sha256']
 files={name:get(input_root,name) for name in meta['inputs']};assert {n:H(b) for n,b in files.items()}==meta['inputs']==prior['input_inventory']
 def actual(path):
  path=NORMAL(path)
  for prefix,target in sorted(mounts.items(),key=lambda v:-len(v[0])):
   if path.startswith(prefix+'/'):return a.get((target+'/' if target else '')+path[len(prefix)+1:])
  return external(path)
 for name,pin in identity['donor_generated'].items():assert H(get(build,name))==pin
 for role,stem in [('donor','day_donor'),('kernel','day_kernel')]:
  names=[n for n in a.names if n in (build+'/'+stem,build+'/'+stem+'.exe')];assert len(names)==1 and H(a.get(names[0]))==meta['executable_sha256'][role]
 for name,item in q['actual_linked_objects'].items():assert H(actual(item['path']))==item['sha256']
 assert {n:q['actual_linked_objects'][n]['sha256'] for n in identity['donor_objects']}==identity['donor_objects']
 original=get(witness,'original-swap_main.f90');changed=get(witness,'readonly-theta-main.f90');assert original==get(build,'swap_main.f90') and H(original)==q['source_inverse']['original_raw_sha256'] and H(changed)==q['source_inverse']['probe_sha256']
 base=original.decode('cp1252').replace('\r\n','\n');text=changed.decode('cp1252').replace('\r\n','\n');start=text.index('   block\n');end=text.index('   end block\n',start)+len('   end block\n');assert H(text[start:end].encode('cp1252'))==PROBE_BLOCK_SHA256
 crop_begin=end;assert text[crop_begin:].startswith('   block\n');crop_end=text.index('   end block\n',crop_begin)+len('   end block\n');assert H(text[crop_begin:crop_end].encode('cp1252'))=='ba6fc3f18b7de55f706b8fea9c8aa4419dafcf9deb6f19dff5ea141ad31fdda9'
 inverse=(text[:start]+text[crop_end:]).replace('use MOD_grid, only: numnod,dz,layer,disnod','use MOD_grid, only: numnod',1).replace('use Variables, only: t1900, flrunend, h, gwl, qbot,theta,k,kmean,dimoca,q,volact,swbotb\nuse MOD_swap_base,only:swmacro,swsolu,swdra,swhea,swcalt\nuse MOD_SoilTemperature,only:tsoil,heacon,heacap,tetop,tebot\nuse MOD_snow,only:ssnow,slw,gsnow,snrai\nuse MOD_Kavg_Szym,only:mean7_input_witness\nuse plant_interface,only:rd,lai,dvs,wrt,noddrz,croptype,icrop\nuse MOD_cropdevelopment,only:wroot_node,wroot_node_top,cumdens_top,lrv_node\nuse MOD_wofost,only:s_act','use Variables, only: t1900, flrunend, h, gwl, qbot',1);assert inverse==base
 for cmd in q['commands']:
  assert cmd['returncode']==(100 if cmd['role'].startswith('native-day-') else 0)
  for stream in ('stdout','stderr'):assert H(get(witness,cmd['role']+'.'+stream))==cmd[stream+'_sha256']
 assert H(actual(q['commands'][0]['command'][-1]))==q['probe_object_sha256'] and H(actual(q['commands'][1]['command'][2]))==q['probe_executable_sha256']
 rows=[json.loads(line) for line in get(profile,'trajectory/daily.jsonl').splitlines()];assert [v['day'] for v in rows]==[1,2,3,4]
 decimal_rows=[json.loads(line,parse_float=Decimal) for line in get(profile,'trajectory/daily.jsonl').splitlines()]
 with localcontext() as ctx:
  ctx.prec=80;water=prefix=water_max=prefix_max=Decimal(0);cdemax=cdeprefixmax=Decimal(0);cdeflows=[Decimal(0)]*6
  for i,row in enumerate(decimal_rows):
   assert row['committed'];water=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);prefix+=water;water_max=max(water_max,abs(water));prefix_max=max(prefix_max,abs(prefix));assert max(abs(water),abs(prefix),abs(row['kernel_residual_cm']))<=Decimal('1e-10')
   if 'solute_ledger_mg_cm2' in row:
    ledger=row['solute_ledger_mg_cm2'];residual=row['solute_end_mg_cm2']-row['solute_start_mg_cm2']-sum(ledger[2:5])+sum(ledger[5:8]);cdeflows=[v+w for v,w in zip(cdeflows,ledger[2:8])];total=row['solute_end_mg_cm2']-decimal_rows[0]['solute_start_mg_cm2']-sum(cdeflows[:3])+sum(cdeflows[3:]);assert max(abs(residual),abs(total))<=Decimal('1e-10');cdemax=max(cdemax,abs(residual));cdeprefixmax=max(cdeprefixmax,abs(total))
 assert rows[1]['stock_end_cm'][2]>0 and rows[2]['stock_end_cm'][2]<rows[1]['stock_end_cm'][2]
 parameters=table(files['Kavg_Szymkiewicz_0001_0034.unf']);kind=0 if 'mean7_table60' in identity else 1;n=meta['project']['nodes'];assert n==34;obs=[]
 for item in q['observations']:
  day=item['day'];cp=get(profile,f'trajectory/accepted-column-1-day-{day}.zip');assert H(cp)==item['original_checkpoint_sha256'];row=rows[day-1];native,endraw=checkpoint(cp,meta,row);root=witness+f'/day-{day}/original'
  for name,pin in item['additional_read_only_witnesses'].items():body=get(root,name);assert len(body)==pin['bytes'] and H(body)==pin['sha256']
  matrix=get(root,'native-mean7-input-witness.bin');assert matrix==struct.pack('<6i',*parameters['header'])+parameters['native_parameter_bits']
  cache=get(root,'native-snow-cache-witness.bin');assert len(cache)==4+8*(2*n+6) and struct.unpack_from('<i',cache)[0]==n;values=struct.unpack_from('<'+str(2*n+6)+'d',cache,4);payload=cache[4:4+8*(2*n+2)];assert native.count(payload)==1 and all(map(math.isfinite,values)) and min(values[:2*n])>0
  assert values[-4]==row['stock_end_cm'][2]==struct.unpack('<d',native_records(endraw)[6])[0] and values[-3]==struct.unpack('<d',native_records(endraw)[7])[0]
  thermal=get(root,'native-theta-dz-temperature-witness.bin');law=native_law(thermal,native,endraw,files,row)
  bottom=int(scalar(files['swap.swp'],'SWBOTB'));assert bottom in (5,6,8) and scalar(files['swap.swp'],'SWDRA')==0
  hyd=get(root,'native-hydraulic-witness.bin');assert struct.unpack_from('<7i',hyd)==(n,0,kind,bottom,0,1,2)
  heads=struct.unpack_from('<34d',hyd,28);theta=struct.unpack_from('<34d',hyd,28+8*n);widths=struct.unpack_from('<34d',hyd,28+8*(5*n+2))
  assert list(heads)==row['pressure_head_cm'] and heads==struct.unpack('<34d',native_records(endraw)[3])
  assert abs(math.fsum(t*dz for t,dz in zip(theta,widths))-row['stock_end_cm'][0])<=1e-10
  root_at=len(native)-332-96;root_header=struct.unpack_from('<16i',native,root_at);expected=(3,n,kind,1,0,bottom,0,0)
  assert root_header[:8]==root_header[8:]==expected
  rates=struct.unpack_from('<4d',native,root_at+64);assert rates[:2]==rates[2:] and all(map(math.isfinite,rates))
  footer=struct.unpack('<8s12i64s64s64s64sddi',native[-332:]);param=identity['mean7_table60' if not kind else 'mean7_constituents61'];assert footer[0]==(b'S5KAV060' if not kind else b'S5KAV061') and list(footer[1:7])==list(footer[7:13])==parameters['header'] and footer[13]==footer[14]==H(files['Kavg_Szymkiewicz_0001_0034.unf']).encode() and footer[15]==footer[16]==param['input_binding'].encode() and footer[-1]==332
  assert footer[-3]==footer[-2]==struct.unpack_from('<d',native,12)[0] and native[:8]==(b'S5WMT060' if not kind else b'S5MCT061')
  obs.append(dict(day=day,thermal_cache_bits_exact=True,all_immutable_matrix_bits_exact=True,original_pressure_and_water_stock_exact=True,original_root_domain_mirrors_and_rates_finite=True,restored_snow_cm=values[-4],node_law=law))
 assert [v['day'] for v in obs]==[1,2,3,4]
 cold=prior['own_cold'][0];assert cold['start']==2 and cold['end']==4 and cold['exact_complete_native'] and cold['exact_physical'] and all(v['exact'] for v in cold['exact_user_output'].values())
 cold_names=[name for name in a.names if name.startswith(profile+'/own-cold-2/') and name.endswith('accepted-column-1-day-4.zip')];assert len(cold_names)==1
 with zipfile.ZipFile(io.BytesIO(a.get(cold_names[0]))) as z,zipfile.ZipFile(io.BytesIO(get(profile,'trajectory/accepted-column-1-day-4.zip'))) as other:
  for name in ('macro.bin','result.end'):assert z.read(name)==other.read(name)
 crop=crop_root(ArchivePath(a,profile),ArchivePath(a,build),ArchivePath(a,input_root),ArchivePath(a,witness))
 return dict(crop_root_thermal_uptake_event_cold=crop,actual_model_producer=prior['actual_source'],actual_compile_source=prior['actual_compile_source'],actual_native_observer=q['actual_observer'],actual_BUILD_sha256=H(br),new_primary_days=4,own_cold_windows=1,observations=obs,daily_water_max_cm=str(water_max),every_prefix_water_max_cm=str(prefix_max),daily_CDE_max_mg_cm2=str(cdemax),every_prefix_CDE_max_mg_cm2=str(cdeprefixmax),original_input_BUILD_source_and_reader_roles_preserved=True)


class ArchivePath:
 def __init__(self,archive,key):self.archive=archive;self.key=key.rstrip('/')
 def __truediv__(self,name):return ArchivePath(self.archive,self.key+'/'+str(name))
 def read_bytes(self):return self.archive.get(self.key)
 def read_text(self,encoding='utf8'):return self.read_bytes().decode(encoding)
 def __str__(self):return self.key


def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists();contexts=[]
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 with ExitStack() as stack:
  win=Archive(GitArchiveSource(R,a.data),WIN,stack)
  old=Archive(GitArchiveSource(R,'ef54b0f8cad59c04504809dc6c699a9db21203a8'),'SWKMEAN63_COMPLETE_CURRENT_WINDOWS_NATIVE_COLD_PUBLIC_PROVIDER_AND_ORIGINAL_OBSERVER_ROLES_RAW_V5',stack)
  roots=json.loads(win.get('ACTUAL_ROOTS_V1.json'));mounts={NORMAL(v):k for k,v in roots.items()}
  def external(path):
   assert '/J_windows_provider/' in path,'Outside explicit original Windows archive mounts: '+path
   return old.get('actual-Windows-provider/'+path.split('/J_windows_provider/',1)[1])
  inputs=json.loads(win.get('actual-event-inputs/INPUTS.json'));assert len(inputs['cases'])==12
  for opt in ('O0','O2'):
   for i,item in enumerate(inputs['cases']):
    profile='actual-Windows-primary-and-native/'+opt+'/c'+str(i);build='actual-Windows-primary-builds/'+opt+'/c'+str(i)+'/bundle';witness=profile+'/native-witness-v1'
    row=observe(win,profile,build,witness,'actual-event-inputs/'+item['name'],mounts,external)
    assert row['observations'][1]['restored_snow_cm']>0 and row['observations'][2]['restored_snow_cm']==row['observations'][3]['restored_snow_cm']==0
    assert not subprocess.check_output(['git','diff','--name-only',row['actual_model_producer'],head,'--','app','src','tools','reference'],cwd=R)
    contexts.append(dict(host='Windows-'+opt,index=i,name=item['name'],kind=item['kind'],crop=item['crop'],**row));print('INDEPENDENT_ACTUAL_JOINT69_ARCHIVE_CONTEXT',opt,i,flush=True)
  for name in win.names:win.get(name)
 assert len(contexts)==24 and sum(v['new_primary_days'] for v in contexts)==96
 q=dict(status='INDEPENDENT_ACTUAL_GIT_WINDOWS69_TWENTY_FOUR_JOINT_SNOW_CROP_ROOT_CACHE_HYDRAULIC_TEMPERATURE_CDE_AND_COLD_CONTEXTS_PASS',actual_observer=head,actual_data=a.data,actual_reader_sha256=H(Path(__file__).read_bytes()),actual_crop_reader_sha256=H(Path(__file__).with_name('mean7_snow_boundary69_native_science.py').read_bytes()),contexts=contexts,unique_primary_days=96,exact_full_native_cold_windows=24,restored_native_observations=96,temperature_node_observations=3264,CDE_pointwise_nodes=1632,compiler_executions=0,model_executions=0,old_qualified_periods_reexecuted=0,canonical_admission=False,whole_scientific_status='NOT_QUALIFIED')
 a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],flush=True)


if __name__=='__main__':main()
