"""Independent actual Git/ZIP Snow67 native, cache, node-law and custody reads.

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
from mean7_table60_archive_science import table
from mean7_snow67_temperature_law import native_law
from mean7_snow67_native_science import PROBE_BLOCK_SHA256

R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
WIN='SWKMEAN67_ORIGINAL_SNOW_SOURCE_SEAMS_WINDOWS_B_EVENT_CACHE_NATIVE_PUBLIC_AND_FAILURE_ROLES_RAW_V2'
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
 assert prior['status']=='SELECTED_SNOW67_EVENT_B_FOURDAY_LEDGER_FULL_NATIVE_COLD_AND_OUTPUT_PASS_INDEPENDENT_EVENT_CACHE_SCIENCE_PENDING' and prior['new_primary_model_days']==4
 assert q['status']=='REAL_ORIGINAL_RESTORED_SNOW67_CACHE_HYDRAULIC_MATRIX_WITNESS_PASS_ZERO_MODEL_DAYS' and q['physical_model_days']==0 and q['Fortran_compiler_commands']==2 and q['native_initializations']==3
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
 inverse=(text[:start]+text[end:]).replace('use MOD_grid, only: numnod,dz,layer,disnod','use MOD_grid, only: numnod',1).replace('use Variables, only: t1900, flrunend, h, gwl, qbot,theta,k,kmean,dimoca,q,volact,swbotb\nuse MOD_swap_base,only:swmacro,swsolu,swdra,swhea,swcalt\nuse MOD_SoilTemperature,only:tsoil,heacon,heacap,tetop,tebot\nuse MOD_snow,only:ssnow,slw,gsnow,snrai\nuse MOD_Kavg_Szym,only:mean7_input_witness','use Variables, only: t1900, flrunend, h, gwl, qbot',1);assert inverse==base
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
  hyd=get(root,'native-hydraulic-witness.bin');assert struct.unpack_from('<7i',hyd)==(n,0,kind,1,1,1,2)
  header=[14,n,0,0,1,0,1,0,1,2,1,0,0] if not kind else [2,n,0,1,1,0,1,0,1,2,1,0,1];needle=struct.pack('<13i',*header)*2;assert native.count(needle)==1;offset=native.index(needle)+104
  expected=hyd[28:28+8*(5*n+2)]+hyd[28+8*(8*n+4):28+8*(8*n+6)];assert len(expected)==8*(5*n+4) and native[offset:offset+len(expected)]==expected
  footer=struct.unpack('<8s12i64s64s64s64sddi',native[-332:]);param=identity['mean7_table60' if not kind else 'mean7_constituents61'];assert footer[0]==(b'S5KAV060' if not kind else b'S5KAV061') and list(footer[1:7])==list(footer[7:13])==parameters['header'] and footer[13]==footer[14]==H(files['Kavg_Szymkiewicz_0001_0034.unf']).encode() and footer[15]==footer[16]==param['input_binding'].encode() and footer[-1]==332
  assert footer[-3]==footer[-2]==struct.unpack_from('<d',native,12)[0] and native[:8]==(b'S5WMT060' if not kind else b'S5MCT061')
  obs.append(dict(day=day,thermal_cache_bits_exact=True,all_immutable_matrix_bits_exact=True,hydraulic_bits_exact=True,restored_snow_cm=values[-4],node_law=law))
 assert [v['day'] for v in obs]==[1,2,4]
 cold=prior['own_cold'][0];assert cold['start']==2 and cold['end']==4 and cold['exact_complete_native'] and cold['exact_physical'] and all(v['exact'] for v in cold['exact_user_output'].values())
 cold_names=[name for name in a.names if name.startswith(profile+'/own-cold-2/') and name.endswith('accepted-column-1-day-4.zip')];assert len(cold_names)==1
 with zipfile.ZipFile(io.BytesIO(a.get(cold_names[0]))) as z,zipfile.ZipFile(io.BytesIO(get(profile,'trajectory/accepted-column-1-day-4.zip'))) as other:
  for name in ('macro.bin','result.end'):assert z.read(name)==other.read(name)
 return dict(actual_model_producer=prior['actual_source'],actual_compile_source=prior['actual_compile_source'],actual_native_observer=q['actual_observer'],actual_BUILD_sha256=H(br),new_primary_days=4,own_cold_windows=1,observations=obs,daily_water_max_cm=str(water_max),every_prefix_water_max_cm=str(prefix_max),daily_CDE_max_mg_cm2=str(cdemax),every_prefix_CDE_max_mg_cm2=str(cdeprefixmax),original_input_BUILD_source_and_reader_roles_preserved=True)


def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();contexts=[]
 with ExitStack() as stack:
  proof=GitArchiveSource(R,a.data);win=Archive(proof,WIN,stack);public=Archive(proof,PUBLIC,stack)
  old=Archive(GitArchiveSource(R,'ef54b0f8cad59c04504809dc6c699a9db21203a8'),'SWKMEAN63_COMPLETE_CURRENT_WINDOWS_NATIVE_COLD_PUBLIC_PROVIDER_AND_ORIGINAL_OBSERVER_ROLES_RAW_V5',stack)
  roots=json.loads(win.get('ACTUAL_ROOTS_V1.json'));mounts={NORMAL(v):k for k,v in roots.items()};external=lambda path:old.get('actual-Windows-provider/'+path.split('/J_windows_provider/',1)[1])
  for opt in ('O0','O2'):
   for kind in ('water','cde'):
    version='v2' if (opt,kind)==('O0','water') else 'v1';profile=f'actual-Windows-primary-and-cold/m67-snow-event-B-{opt}-{kind}-{version}';build=f'actual-registered-work/SWKMEAN67_EVENT_B_{opt}_BUILD_ALLOCATION_V1/{kind}/bundle';witness=f'actual-Windows-readonly-native/{opt}-{kind}';item='water-ordinary-groundwater1-numerical-snow-event' if kind=='water' else 'conservative-cde-ordinary-groundwater1-numerical-snow-event';row=observe(win,profile,build,witness,'actual-inputs/m67-snow-event-inputs-v1/'+item,mounts,external);contexts.append(dict(host='Windows-'+opt,kind=kind,**row));print('INDEPENDENT_ACTUAL_SNOW67_ARCHIVE_CONTEXT',contexts[-1]['host'],kind,flush=True)
  for opt in ('O0','O2'):
   arc=Archive(proof,f'SWKMEAN67_UBUNTU_{opt}_ORIGINAL_EVENT_CACHE_C_ARTIFACT_V3',stack);port=json.loads(arc.get('PORTABLE.json'));command=next(v['command'] for v in port['commands'] if v['role']=='two-exact-current-Snow-source-A');actual_root=NORMAL(command[command.index('--output')+1]).rsplit('/',1)[0];mounts={actual_root:''}
   for kind in ('water','cde'):
    item='water-ordinary-groundwater1-numerical-snow-event' if kind=='water' else 'conservative-cde-ordinary-groundwater1-numerical-snow-event';row=observe(arc,kind+'-profile','builds/'+kind+'/bundle',kind+'-native','inputs/'+item,mounts,lambda path:(_ for _ in ()).throw(AssertionError('Outside actual Ubuntu archive roots: '+path)));contexts.append(dict(host='Ubuntu-'+opt,kind=kind,**row));print('INDEPENDENT_ACTUAL_SNOW67_ARCHIVE_CONTEXT',contexts[-1]['host'],kind,flush=True)
  for arc in (win,public):
   for name in arc.names:arc.get(name)
 result=dict(status='INDEPENDENT_ACTUAL_GIT_SNOW67_EIGHT_FOUR_HOST_EVENT_CACHE_NATIVE_MATRIX_NODE_LAWS_AND_COLD_CONTEXTS_PASS',actual_observer=head,actual_data=a.data,actual_reader_sha256=H(Path(__file__).read_bytes()),contexts=contexts,unique_primary_days=32,exact_full_native_cold_windows=8,restored_native_observations=24,compiler_executions=0,model_executions=0,old_qualified_periods_reexecuted=0,canonical_admission=False,whole_scientific_status='NOT_QUALIFIED');a.output.write_bytes(json.dumps(result,indent=2).encode()+b'\n');print(result['status'],flush=True)


if __name__=='__main__':main()
