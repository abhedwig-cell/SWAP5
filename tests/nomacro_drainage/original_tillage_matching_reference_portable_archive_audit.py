"""Independent original/reference Ubuntu IEEE and native artifact custody."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,io,json,re,subprocess,sys,tarfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from original_tillage_matching_reference_archive_audit import audit as windows_audit,native,production_inverse,diagnostic_inverse
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM
SHA=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='a36bf9be394e1566dd1d77e7d68598ee78aa4563'
EXPECTED={'O0':'7d1213cfc8fcd1eef644cc6bfadca5409582bc42d29cfedc54524639974842ac','O2':'f9e81c9036cb6127aad556ccf4398003a49b3b2298144a7b057b6e8b45ef0df0'}
CRITICAL=['app/hybrid_water/original_tillage_matching_reference.py','tests/nomacro_drainage/original_tillage_matching_reference_probe.py','app/hybrid_water/original_tillage_workspace_checkpoint.py','tests/nomacro_drainage/original_tillage_workspace_state_probe.py']
git=lambda ref,path:subprocess.check_output(['git','show',ref+':'+path],cwd=R)


def audit(revision):
 windows=windows_audit(revision);results=[];seen=set();diagnostics={'original_invalid_inactive':0,'reference_avoided_inactive':0,'model3_invalid_role_preserved':0}
 with ExitStack() as stack:
  proof=GitArchiveSource(R,revision);win=Archive(proof,'ORIGINAL_TILLAGE_MATCHING35_WINDOWS_RAW_V1',stack);capsule=Archive(proof,STEM,stack)
  for opt in ['O0','O2']:
   store=Archive(proof,'ORIGINAL_TILLAGE_MATCHING35_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
   assert store.record['sha256']==EXPECTED[opt] and store.record['official_artifact']['digest']=='sha256:'+EXPECTED[opt] and store.record['original_run']==46766927928 and store.record['actual_compiler_source']==SOURCE
   q=json.loads(store.get('observations/RESULT.json'));assert q['actual_source']==SOURCE and q['compiler_executions']==4 and q['link_executions']==2
   assert q['model_days']==q['model_executions']==0 and q['technical_warm_executions']==q['technical_cold_executions']==12 and q['technical_negative_executions']==96 and len(q['contexts'])==12 and len(q['foreign_reference_refusals'])==12
   for path in CRITICAL:assert git(SOURCE,path)==git(revision,path),'Changed actual portable source: '+path
   assert q['actual_reference_generator_sha256']==SHA(git(SOURCE,CRITICAL[0])) and q['actual_controller_sha256']==SHA(git(SOURCE,CRITICAL[1]))
   assert q['actual_compiler_sha256']=='3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
   raw=store.get('controller-source.tar');custody=json.loads(store.get('controller-source.json'));assert custody['producer_head']==SOURCE and SHA(raw)==custody['sha256'] and len(raw)==custody['bytes']
   declared=['tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','tests/nomacro_mixtures','.github/workflows/nomacro-extended-implicit.yml'];entries={}
   for row in subprocess.check_output(['git','ls-tree','-r','-z',SOURCE,'--',*declared],cwd=R).split(b'\0'):
    if row:
     fields,path=row.split(b'\t',1);mode,kind,blob=fields.decode().split();assert kind=='blob' and mode!='120000';entries[path.decode()]=blob
   with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
    assert len(tar.getnames())==len(set(tar.getnames()))==len(custody['members']) and set(tar.getnames())==set(custody['members'])==set(entries)
    for path,item in custody['members'].items():
     body=tar.extractfile(path).read();assert len(body)==item['bytes'] and SHA(body)==item['sha256'] and hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==item['git_blob']==entries[path]
    assert tar.extractfile(CRITICAL[1]).read()==git(SOURCE,CRITICAL[1])
   workflow='.github/workflows/nomacro-tillage-matching35-reference-component.yml';assert store.get('actual-workflow.yml')==git(SOURCE,workflow)
   selection=json.loads(store.get('actual-selection.json'));assert selection['status']=='SELECTED_NOT_QUALIFIED' and selection['group']=='tillage_matching35_reference_component' and selection['candidate']=='4534f213ab53da4db7f6f701037c498f74f88a7f'
   assert subprocess.check_output(['git','diff','--name-only',selection['candidate'],SOURCE],cwd=R).decode().splitlines()==['integration/f-ci/nomacro-complete01/TILLAGE_MATCHING35_SELECTION_V1.json']
   original=AcceptedPlatform(capsule,opt);reuse=json.loads(store.get('original-reuse/RESULT.json'))
   assert reuse['actual_source']==SOURCE and reuse['compiler_executions']==reuse['model_executions']==0 and not reuse['old_SOURCE_BUILD_or_path_fields_rewritten']
   assert reuse['original_provider_record_sha256']==SHA(original.get('original-provider/PREPARED.json'))==q['original_provider_record_sha256']
   for name,item in reuse['restored'].items():
    body=original.get(name);assert len(body)==item['bytes'] and SHA(body)==item['sha256']
   productions={};natives={}
   for variant in ['original','reference']:
    prefix='build/'+opt+'-'+variant+'/';winprefix='builds/'+opt+'/'+opt+'-'+variant+'/'
    production=store.get(prefix+'production-tillage.f90');compiled=store.get(prefix+'tillage.f90');assert production==win.get(winprefix+'production-tillage.f90') and compiled==win.get(winprefix+'tillage.f90');diagnostic_inverse(compiled,production);productions[variant]=production
    meta=json.loads(store.get(prefix+'BUILD.json'));assert meta['actual_source']==SOURCE and meta['variant']==variant and meta['production_generated_sha256']==SHA(production) and meta['instrumented_generated_sha256']==SHA(compiled)
    assert SHA(store.get(prefix+'technical-state'))==meta['executable_sha256'] and len(meta['unchanged_original_objects'])==61
    for name,digest in meta['unchanged_original_objects'].items():assert SHA(original.get('original-provider/build/swap-obj/'+name))==digest
    assert store.get(prefix+'technical_driver.f90')==win.get(winprefix+'technical_driver.f90')
    commands=meta['commands'];assert len(commands)==63 and all(v['returncode']==0 for v in commands)
    for index,command in enumerate(commands):
     out=store.get(prefix+'command-'+str(index)+'.stdout');err=store.get(prefix+'command-'+str(index)+'.stderr');assert not err
     if command['kind']=='compiler':assert command['command'][1]=='-'+opt and all(flag in command['command'] for flag in ['-fsignaling-nans','-frounding-math','-fno-fast-math','-ffp-contract=off'])
     elif command['kind']=='link':assert not any(Path(v).name=='swap_main.o' for v in command['command'])
     elif command['kind']=='technical_negative':assert b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in out
     else:
      assert command['kind'] in ['technical_warm','technical_cold'] and b'ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_DEFINED_STATE_NATIVE_PASS' in out
      args=command['command'];phase,model=args[1],int(args[2])
      if phase=='initial':
       if model==3:assert b'MODEL3_INVALID_SENTINEL_ROLE_PRESERVED_NOT_PHYSICAL_QUALIFICATION' in out;diagnostics['model3_invalid_role_preserved']+=1
       elif variant=='original':assert b'ORIGINAL_INACTIVE_MATCHING_READ_IEEE_INVALID_AND_POISONED_SLOPE_WITNESS' in out;diagnostics['original_invalid_inactive']+=1
       else:assert b'REFERENCE_INACTIVE_MATCHING_READ_AND_DERIVED_SLOPE_AVOIDED' in out;diagnostics['reference_avoided_inactive']+=1
    for item in [v for v in q['contexts'] if v['variant']==variant]:
     phase,model=item['phase'],item['model'];assert item['optimization']==opt;key=(opt,variant,phase,model);assert key not in seen;seen.add(key)
     name=phase+'-'+str(model)+'.bin';body=store.get(prefix+name);checked=native(body,phase,model,variant)
     assert checked['sha256']==item['native_sha256'] and checked['bytes']==item['native_bytes'] and store.get(prefix+name+'.cold.bin')==body==win.get(winprefix+name)
     for role,digest in item['all_eight_native_corruption_roles'].items():
      poison=store.get(prefix+phase+'-'+str(model)+'-'+role+'.bin');assert SHA(poison)==digest and poison==win.get(winprefix+phase+'-'+str(model)+'-'+role+'.bin')
     natives[(variant,phase,model)]=body;results.append(dict(optimization=opt,variant=variant,phase=phase,model=model,native=checked,actual_Windows_Ubuntu_source_driver_and_native_bytes_exact=True))
   production_inverse(productions['original'],productions['reference'])
   for item in q['foreign_reference_refusals']:
    v,p,m=item['variant'],item['phase'],item['model'];other='reference' if v=='original' else 'original';own=natives[(v,p,m)];foreign=natives[(other,p,m)];assert own[:72]!=foreign[:72] and own[72:]==foreign[72:] and SHA(foreign)==item['actual_foreign_sha256'] and item['returncode']==0
    prefix='build/'+opt+'-'+v+'/foreign-'+p+'-'+str(m);assert b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in store.get(prefix+'.stdout') and not store.get(prefix+'.stderr')
   for name in store.names:store.get(name)
  assert seen=={(o,v,p,m) for o in ['O0','O2'] for v in ['original','reference'] for p in ['initial','post'] for m in [1,2,3]}
  assert diagnostics==dict(original_invalid_inactive=8,reference_avoided_inactive=8,model3_invalid_role_preserved=8)
 return dict(status='INDEPENDENT_WINDOWS_UBUNTU_ORIGINAL_REFERENCE_IEEE_WITNESSES_SOURCE_SDK_NATIVE_AND_ALL_REFUSAL_ROLES_PASS',archive_source=revision,actual_Ubuntu_source=SOURCE,Windows=windows,Ubuntu=results,Ubuntu_actual_IEEE_roles=diagnostics,actual_fresh_native_cold_contexts_all_platforms=48,actual_native_corruption_refusals_all_platforms=384,actual_foreign_reference_refusals_all_platforms=48,old_native_envelopes_rebound=False,compiler_executions=0,model_executions=0,active_physical_tillage_admitted=False,functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--revision',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit(a.revision)
 with a.output.open('x',encoding='utf8') as f:f.write(json.dumps(q,indent=2)+'\n')
 print(q['status'],flush=True)
