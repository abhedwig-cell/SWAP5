"""Actual compiled and independent Python native refusals; zero model days."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from active_tillage43 import SATURATED_POLICY as POLICY,validate_candidate as validate_tillage
from active_tillage48_host_science import crc64
from active_tillage48_current_reader import exact_program
SHA=lambda b:hashlib.sha256(b).hexdigest()

def validate_candidate(raw,receipt,project):
 validate_tillage(raw,receipt,project)
 from tillage_weather_dispatch54 import owner
 owner(project).validate_candidate(raw,receipt,project)

def controls(inputs,build,reference,prior_profile,out,day,water_polish_policy):
 profile=prior_profile;q=json.loads((profile/'RESULT.json').read_bytes());case=q['case'];opt=q['optimization'];original_build=Path(q['build_root'])
 assert q['status']=='ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_PHYSICAL_NATIVE_EXACT_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED'
 project=m.e.load(inputs,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=POLICY,water_polish_policy=water_polish_policy)
 meta,inputs=m.validate_bundle(build,reference,project);original_meta=json.loads((original_build/'BUILD.json').read_bytes())
 if original_build.resolve()==build.resolve():
  # Own fresh profiles already use the same actual reader bundle. Check its
  # complete recorded identity and actual bytes, including absent optional
  # budget-source metadata, instead of an older cross-bundle field subset.
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
  assert not subprocess.check_output(['git','diff','--name-only',q['actual_binary_producer_source'],head,'--','app','src','tools','reference'],cwd=R)
  assert (original_build/'BUILD.json').read_bytes()==(build/'BUILD.json').read_bytes()
  assert original_meta==meta
  for name,digest in meta['identity']['donor_generated'].items():assert SHA((build/name).read_bytes())==digest
  for key,name in [('donor','day_donor'),('kernel','day_kernel')]:assert SHA(m.h.executable(build,name).read_bytes())==meta['executable_sha256'][key]
  inverse=dict(same_actual_original_and_reader_bundle=True,complete_BUILD_identity_exact=True,all_generated_program_and_executable_bytes_verified=True,unchanged_actual_program_dependencies=True,original_binary_producer=q['actual_binary_producer_source'],actual_reader_observer_source=head,original_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),current_reader_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),optional_budget_source_present=('budget_source' in meta['identity']),original_metadata_rebound=False)
 else:inverse=exact_program(original_build,build,q['actual_binary_producer_source'])
 assert SHA((original_build/'BUILD.json').read_bytes())==q['actual_BUILD_sha256'];root=out;root.mkdir()
 source=profile/'trajectory'/f'accepted-column-1-day-{day}.zip'
 with zipfile.ZipFile(source) as z:raw=z.read('macro.bin')
 total=struct.unpack_from('<q',raw,len(raw)-8)[0];footer=len(raw)-total;payload=footer+160;_,phase,nl,nn,nc=struct.unpack_from('<5i',raw,payload+136);at=payload+164
 for kind,n in [('i',nn),('i',nl),('d',nn),('d',nn),('d',nn),('d',nl),('d',nc*nl),('d',nc*nn),('d',nn),('d',nn),('d',nn),('d',nn),('d',nl),('d',nl)]:at+=(4 if kind=='i' else 8)*n
 private=at+8;schema,ntill,itill,ntypes,model,redist,nsoil,ncp=struct.unpack_from('<8i',raw,private+136);assert ntill==7 and ntypes==3*nsoil and nsoil in (3,4,5);fields={};at=private+176
 for name,n in [('Type_Tillage',ntill),('iType_Tillage',ntypes),('iTT1',ntill),('iTT2',ntill)]:fields[name]=at;at+=4*n
 order=[('Date_tillage',ntill+1),('Z_tillage',ntill),('I_tillage',ntill),('TAB_Rho_tillage',ntypes),('TAB_Rho_cons',ntypes),('TAB_K_R_cons',ntypes)]+([('Rho_tillage',nsoil),('Rho_cons',nsoil),('K_R_cons',nsoil)] if phase==2 else [])+([('TAB_Rho_match',ntypes),('TAB_N_match',ntypes)]+([('Rho_match',nsoil),('N_match',nsoil),('Slope_match',nsoil)] if phase==2 else []) if model==3 else [])
 for name,n in order:fields[name]=at;at+=8*n
 assert at==private+struct.unpack_from('<q',raw,private-8)[0]
 variations=[]
 def edited(name,edits):
  b=bytearray(raw)
  for pos,kind,value in edits:struct.pack_into('<'+kind,b,pos,value)
  inner=len(raw)-40;struct.pack_into('<Q',b,inner,crc64(b[payload+136:inner]));struct.pack_into('<Q',b,len(raw)-16,crc64(b[footer:-16]));variations.append((name,bytes(b)))
 edited('valid-other-redistribution',[(private+156,'i',1 if redist==2 else 2)])
 edited('valid-other-event-counter',[(private+144,'i',2 if itill!=2 else 3)])
 event_index=max(0,itill-2) if phase==2 else 0;event_type=struct.unpack_from('<i',raw,fields['Type_Tillage']+4*event_index)[0]
 edited('immutable-bound-event-type',[(fields['Type_Tillage']+4*event_index,'i',1+event_type%3)])
 edited('immutable-last-type-coefficient',[(fields['TAB_K_R_cons']+8*(ntypes-1),'d',.0875)])
 edited('immutable-event-date',[(fields['Date_tillage']+8,'d',struct.unpack_from('<d',raw,fields['Date_tillage']+8)[0]+1)])
 edited('immutable-end-of-calendar-sentinel',[(fields['Date_tillage']+8*ntill,'d',struct.unpack_from('<d',raw,fields['Date_tillage']+8*ntill)[0]+1)])
 # Both altered contexts preserve the original effective event horizons.
 # Recompute both CRCs; only configured immutable reader tables may reject them.
 first_depth=struct.unpack_from('<d',raw,fields['Z_tillage'])[0]
 other_first_depth=(0.5 if first_depth==0 else first_depth+0.25 if first_depth<1 else first_depth-0.01)
 edited('immutable-same-horizon-individual-depth',[(fields['Z_tillage'],'d',other_first_depth)])
 maximum=struct.unpack_from('<d',raw,private+168)[0];other_maximum=maximum-0.01
 z_values=struct.unpack_from('<'+str(ntill)+'d',raw,fields['Z_tillage'])
 changes=[(private+168,'d',other_maximum)]+[(fields['Z_tillage']+8*j,'d',other_maximum) for j,z in enumerate(z_values) if z==maximum]
 assert len(changes)>1 and other_maximum>max(z for z in z_values if z<maximum)
 edited('immutable-same-compartment-maximum-and-table',changes)
 if phase==2:
  event_types=struct.unpack_from('<'+str(ntill)+'i',raw,fields['Type_Tillage']);selected=event_types[itill-2]
  previous=[j for j in range(itill-2) if event_types[j]!=selected]
  other_index=previous[-1] if previous else next(j for j,t in enumerate(event_types) if t!=selected);other=event_types[other_index];other_counter=other_index+2
  edits=[];second=[];last=[];swaps=[]
  first=struct.unpack_from('<i',raw,fields['iTT1']+4*(other-1))[0]
  for name,tab in [('Rho_tillage','TAB_Rho_tillage'),('Rho_cons','TAB_Rho_cons'),('K_R_cons','TAB_K_R_cons')]+([('Rho_match','TAB_Rho_match'),('N_match','TAB_N_match')] if model==3 else []):
   for j in range(nsoil):
    change=(fields[name]+8*j,'d',struct.unpack_from('<d',raw,fields[tab]+8*(first-1+j))[0]);edits.append(change)
    if j==1:second.append(change)
    if j==nsoil-1:last.append(change)
    swaps.append((fields[name]+8*j,'d',struct.unpack_from('<d',raw,fields[name]+8*(nsoil-1-j))[0]))
  edited('all-working-inputs-valid-other-type',edits)
  edited('counter-and-working-inputs-agree-on-stale-type',edits+[(private+144,'i',other_counter)])
  edited('second-horizon-working-inputs-only-other-type',second)
  edited('last-horizon-working-inputs-only-other-type',last)
  edited('all-working-horizon-order-swapped',swaps)
  pos=fields['iTT1']+4*(selected-1);edited('valid-selected-slice-first-row-shift',[(pos,'i',struct.unpack_from('<i',raw,pos)[0]+1)])
  pos=fields['iTT2']+4*(selected-1);edited('valid-selected-slice-last-row-shift',[(pos,'i',struct.unpack_from('<i',raw,pos)[0]-1)])
 else:
  edits=[(private+160,'i',1),(private+164,'i',15),(private+168,'d',15.0)]+[(fields['Z_tillage']+8*j,'d',15.0) for j in range(ntill)]
  edited('valid-shallower-complete-horizon-context',edits)
 # The additional typed root prefix precedes the unchanged tillage envelope.
 root_at=footer-108
 assert root_at>=48 and raw[:8]==m.e.auxiliary_magic(project)
 clock=struct.unpack_from('<d',raw,root_at+64)[0]
 root_variants=[('root-domain-version',[(root_at,'i',52),(root_at+32,'i',52)]),
  ('root-domain-nodes',[(root_at+4,'i',nn+1),(root_at+36,'i',nn+1)]),
  ('root-stale-clock',[(root_at+64,'d',clock+1)]),
  ('root-negative-wet',[(root_at+72,'d',-.25),(root_at+88,'d',-.25)]),
  ('root-above-one-dry',[(root_at+80,'d',1.25),(root_at+96,'d',1.25)]),
  ('root-nonfinite',[(root_at+72,'d',float('nan')),(root_at+88,'d',float('nan'))]),
  ('root-witness-copy',[(root_at+88,'d',0.0 if struct.unpack_from('<d',raw,root_at+72)[0]!=0.0 else 1.0)]),('root-size',[(root_at+104,'i',107)])]
 from tillage_weather54_context_mutants import mutations
 root_variants.extend(mutations(raw,root_at))
 for name,edits in root_variants:
  value=bytearray(raw)
  for pos,kind,field in edits:struct.pack_into('<'+kind,value,pos,field)
  variations.append((name,bytes(value)))
 observed=[]
 for name,value in [('genuine-before',raw),*variations,('genuine-after',raw)]:
  target=root/format(len(observed),'02d');target.mkdir(parents=True);origin=target/'origin';receipt=m.h.verify_checkpoint(source,day,original_meta['binding'],origin);(origin/'macro.bin').write_bytes(value);worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',day,origin,receipt),True,True,project)
  p=subprocess.run([str(m.h.executable(build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20);(target/'donor.stdout').write_bytes(p.stdout);(target/'donor.stderr').write_bytes(p.stderr);ready=b'HYBRID_READY' in p.stdout;assert b'HYBRID_DAY_RETURN' not in p.stdout
  try:validate_candidate(value,receipt,project)
  except ValueError as error:refusal=str(error)
  else:refusal=None
  genuine=name.startswith('genuine');assert ready==genuine and (refusal is None)==genuine,(case,day,name,p.stderr[-500:]);observed.append(dict(role=name,actual_output=str(target),sha256=SHA(value),ready=ready,returncode=p.returncode,receipt_refusal=refusal))
 result=dict(status='ACTUAL_WEATHER_BOUNDARY54_COMPILED_TILLAGE_AND_TYPED_ROOT_GUARDS_PASS',case=case,optimization=opt,day=day,phase=phase,actual_original_binary_producer=q['actual_binary_producer_source'],actual_reader_observer_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),exact_original_current_program_bridge=inverse,actual_reader_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),actual_original_checkpoint_sha256=SHA(source.read_bytes()),controls=observed,physical_model_days=0,original_checkpoint_or_BUILD_rebound=False)
 (root/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result
