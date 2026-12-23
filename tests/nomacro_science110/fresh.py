"""Current immutable warm-view audit; only original production observations."""
import copy,io,json,struct,zipfile
from decimal import Decimal as D
from app.soil_energy08.protocol import frames
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science110.views import Views,ViewPath
from tests.nomacro_science110.ledger import audit as warm_audit
from tests.nomacro_science104.ledger import audit as bare_audit
from tests.nomacro_energy08.audit import audit as cell_audit
from app.soil_energy110.backend import validate as warm_validate
from app.soil_energy105.backend import validate as bare_validate

def same(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'))==json.dumps(b,sort_keys=True,separators=(',',':'))
def normalized_cell(book):return {k:v for k,v in book.items() if k not in ['actual_source_auditor','read_seconds']}

def selected(pin):
 view=Views(pin);manifest=view.manifest;q=manifest['qualification'];actor=git('rev-parse','HEAD').decode().strip();contexts={};prefixes=0;cells=0;private_refusals=0;initializers=set();compiler_hashes=set();images={}
 assert q['status']=='EIGHTEEN_SELECTED_LOCAL_WINDOWS_UBUNTU_WARM_PRIVATE_PROFILES_INDEPENDENT_GLOBAL_LOCAL_CELL_REFERENCE_AND_COLD_PASS_PENDING_CANONICAL_ADMISSION' and q['whole_SWAP_energy_qualified'] is False and q['historical_scientific_equivalence']=='NOT_QUALIFIED'
 def native(prefix,day):
  z=zipfile.ZipFile(io.BytesIO(view.read(prefix+'/accepted-column-1-day-'+str(day)+'.zip')));assert z.testzip() is None;m=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in ['result.end','macro.bin']};assert set(m['files'])==set(files) and all(m['files'][n]==H(b) for n,b in files.items()) and m['receipt']['committed'] is True and m['receipt']['day']==day;return files
 for host in ['local','Windows','Ubuntu']:
  for opt in ['O0','O2']:
   for name in ['Braden','Gash','bare']:
    base=host+'/'+opt+'/'+name;bare=name=='bare';bundle=base+'/build/'+('energy' if bare else 'selected');meta=json.loads(view.read(bundle+'/BUILD.json'));compiler_hashes.add(meta['compiler_sha256']);initializers.add(meta['actual_source']);assert meta['optimization']==opt and meta['legacy_B1_sources_changed'] is True
    validator=bare_validate if bare else warm_validate;validator(ViewPath(view.read,bundle),meta['private_B1_rollback']);assert meta['private_B1_rollback']['original_archive_or_provider_modified'] is False
    observation=base+'/public'+('' if bare else '/selected');run=json.loads(view.read(base+'/public/'+('CURRENT_BARE110.json' if bare else 'CURRENT110.json')));day=2 if bare else 3;assert native(observation+'/full',day)==native(observation+'/cold',day);books={}
    for kind in ['full','cold']:
     directory=ViewPath(view.read,observation+'/'+kind+'/original');trace=directory/'energy08-trace.txt';rows=list(frames(trace));assert rows and all(not c[k] for _,_,c,_ in rows for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active'])
     if bare:
      skin=(directory/'energy16-surface.txt').read_text().splitlines();assert len(skin)==len(rows);records=[]
      for frame,line in zip(rows,skin):
       h=line.split();assert h[0]=='ENERGY16_SURFACE' and len(h)==21;v=list(map(float,h[1:]));assert v[:2]==list(frame[:2]);records.append((frame,v))
      book=bare_audit(records);expected=run['independent_'+kind];assert same({k:v for k,v in book.items() if k!='prefixes'},{k:v for k,v in expected.items() if k!='prefixes'});books[kind]=book
     else:
      book=warm_audit(directory);assert same(book,run['routes']['selected']['books'][kind]);soil=cell_audit(trace);assert soil['actual_source_auditor']==actor
      expected=q['local_cell']['books'][name+'/'+opt+'/'+kind] if host=='local' else q[host]['contexts'][opt+'/'+name]['books'][kind]['independent_cell_reference'];assert same(normalized_cell(soil),normalized_cell(expected));soil.pop('actual_source_auditor');soil['current_reference_auditor_rechecked']=True;books[kind]=dict(global_and_interfaces=book,soil_cell_reference=soil);assert book['root_transfer_omission_local_leaf_refusals']>0
      for path in ['energy08-trace.txt','energy22-surface.txt','energy22-original-input.txt']:assert view.read(observation+'/'+kind+'/original/'+path)==view.read(base+'/public/literal/'+kind+'/original/'+path)
      assert native(base+'/public/literal/'+kind,3)==native(observation+'/'+kind,3)
     prefixes+=len(rows);cells+=len(rows);images[base+'/'+kind]=native(observation+'/'+kind,day)
    full=list(frames(ViewPath(view.read,observation+'/full/original/energy08-trace.txt')));cold=list(frames(ViewPath(view.read,observation+'/cold/original/energy08-trace.txt')));assert [x for x in full if x[0]>=cold[0][0]]==cold
    rb=base+'/rollback';old=json.loads(view.read(rb+'/ROLLBACK110.json'));assert len(old['contexts'])==3;private={}
    for label,row in old['contexts'].items():
     p=rb+'/selected-private/'+label+'/';before=view.read(p+'PRIVATE_BEFORE.bin');after=view.read(p+'PRIVATE_AFTER_REFUSAL.bin');direct=view.read(p+'PRIVATE_DIRECT.bin');retry=view.read(p+'PRIVATE_RETRY.bin');assert before==after and direct==retry and before!=direct;h=struct.unpack_from('<13q',before);assert h[2:6]==(5000,3,8,3) and len(before)==320208
     table=struct.unpack_from('<8d',before,104+8*(8*h[2]+2));assert table==(10.,15.,40.,12.,70.,10.,95.,9.)
     for typ in ['PHYSICAL','INPUT']:assert view.read(p+'REFUSAL_'+typ+'_BEFORE.bin')==view.read(p+'REFUSAL_'+typ+'_AFTER.bin')
     for caller in ['selected-old-caller','selected-private']:
      for file in row['public_results_inputs_traces_exact_to_literal'][caller]:assert view.read(rb+'/'+caller+'/'+label+'/'+file)==view.read(rb+'/literal-original/'+label+'/'+file)
     assert row['invalid_header_and_payload_import_controls']==2 and row['no_external_restore_between_managed_refusal_and_retry'] is True;private_refusals+=1;private[label]=dict(snapshot_bytes=len(before),header=list(h),managed_private_changed_bytes=0,actual_private_transition_changed_bytes=sum(a!=b for a,b in zip(before,direct)),direct_retry_exact=True,table_values_from_original_reader=list(table),invalid_import_controls=2)
    contexts[base]=dict(actual_build_producer=meta['actual_source'],compiler_sha256=meta['compiler_sha256'],optimization=opt,books=books,private=private,complete_own_native_cold_exact=True,old_compiled_caller_public_results_exact=True)
 assert len(contexts)==18 and private_refusals==54 and len(compiler_hashes)==3
 comparisons={};exact=unequal=0
 for name in ['Braden','Gash','bare']:
  for kind in ['full','cold']:
   for host in ['local','Windows','Ubuntu']:
    a=images[host+'/O0/'+name+'/'+kind];b=images[host+'/O2/'+name+'/'+kind];pairs={n:a[n]==b[n] for n in a};exact+=sum(pairs.values());unequal+=sum(not v for v in pairs.values());comparisons[host+'/'+name+'/'+kind+'/O0-O2']=pairs
   for opt in ['O0','O2']:
    a=images['Windows/'+opt+'/'+name+'/'+kind];b=images['Ubuntu/'+opt+'/'+name+'/'+kind];pairs={n:a[n]==b[n] for n in a};exact+=sum(pairs.values());unequal+=sum(not v for v in pairs.values());comparisons[name+'/'+kind+'/'+opt+'/Windows-Ubuntu']=pairs
 return dict(status='CURRENT110_EIGHTEEN_WARM_PROFILE_FULL_COLD_DECLARED_ENERGY_LOCAL_CELL_REFERENCE_ALLOCATED_PRIVATE_AND_OLD_CALLER_PRESERVATION',contexts=contexts,actual_selected_prefixes=prefixes,actual_selected_soil_frames=cells,actual_private_managed_refusals=private_refusals,actual_invalid_private_import_controls=2*private_refusals,actual_compiler_profiles=sorted(compiler_hashes),actual_build_producers=sorted(initializers),native_strict_profile_comparisons=comparisons,native_exact_pairs=exact,native_unequal_pairs=unequal,source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',whole_water_crop_private_rollback_qualified=False,cold_process_private_memory_equality=False,automatic_CLI_internal_retry_claimed=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
