"""Independent actual Ubuntu source/SDK/native custody; no model replay."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,io,json,subprocess,sys,tarfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from original_tillage_workspace_state_archive_audit import audit as windows_audit,native,source_inverse
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM
SHA=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='ffd389ffa2efb4f08d76e6475e21597c027aeb58'
EXPECTED={'O0':'8c7103de22579b7a58df588bec7397c4ebe26a68b58ebe46be7cadf5347ac167','O2':'420b8802f7820129887149ba263b3db2951c35092d526e205b0f57b4798ce2f3'}
CRITICAL=['app/hybrid_water/original_tillage_workspace_checkpoint.py','app/hybrid_water/original_tillage_initial_checkpoint.py','app/hybrid_water/original_tillage_checkpoint.py','tests/nomacro_drainage/original_tillage_workspace_state_probe.py']
git=lambda ref,path:subprocess.check_output(['git','show',ref+':'+path],cwd=R)


def audit(revision):
 windows=windows_audit(revision);results=[];seen=set()
 with ExitStack() as stack:
  proof=GitArchiveSource(R,revision);win=Archive(proof,'ORIGINAL_TILLAGE_WORKSPACE34_WINDOWS_RAW_V1',stack)
  capsule=Archive(proof,STEM,stack);old=Archive(GitArchiveSource(R,'637e75151e31f6b8c06efcf037be78dcf8848868'),'ORIGINAL_TILLAGE_COMPOSED32_WINDOWS_RAW_V2',stack)
  for opt in ['O0','O2']:
   store=Archive(proof,'ORIGINAL_TILLAGE_WORKSPACE34_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
   assert store.record['sha256']==EXPECTED[opt] and store.record['official_artifact']['digest']=='sha256:'+EXPECTED[opt]
   assert store.record['original_run']==46758240084 and store.record['actual_compiler_source']==SOURCE
   q=json.loads(store.get('observations/RESULT.json'));assert q['actual_source']==SOURCE and q['compiler_executions']==2 and q['link_executions']==1
   assert q['model_days']==q['model_executions']==0 and q['technical_warm_executions']==q['technical_cold_executions']==6 and q['technical_negative_executions']==48 and len(q['contexts'])==6
   for path in CRITICAL:assert git(SOURCE,path)==git(revision,path),'Changed actual portable qualified source: '+path
   assert q['actual_generator_sha256']==SHA(git(SOURCE,CRITICAL[0])) and q['actual_controller_sha256']==SHA(git(SOURCE,CRITICAL[-1]))
   assert q['actual_compiler_sha256']=='3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
   capsule_raw=store.get('controller-source.tar');custody=json.loads(store.get('controller-source.json'))
   assert custody['producer_head']==SOURCE and SHA(capsule_raw)==custody['sha256'] and len(capsule_raw)==custody['bytes']
   declared=['tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','tests/nomacro_mixtures','.github/workflows/nomacro-extended-implicit.yml']
   entries={}
   for row in subprocess.check_output(['git','ls-tree','-r','-z',SOURCE,'--',*declared],cwd=R).split(b'\0'):
    if row:
     fields,path=row.split(b'\t',1);mode,kind,blob=fields.decode().split();assert kind=='blob' and mode!='120000';entries[path.decode()]=blob
   with tarfile.open(fileobj=io.BytesIO(capsule_raw)) as tar:
    assert len(tar.getnames())==len(set(tar.getnames()))==len(custody['members']) and set(tar.getnames())==set(custody['members'])==set(entries)
    for path,item in custody['members'].items():
     raw=tar.extractfile(path).read();assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
     assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==item['git_blob']==entries[path]
    assert tar.extractfile(CRITICAL[-1]).read()==git(SOURCE,CRITICAL[-1])
   workflow='.github/workflows/nomacro-tillage-workspace34-component.yml';assert store.get('actual-workflow.yml')==git(SOURCE,workflow)
   selection=json.loads(store.get('actual-selection.json'));assert selection['status']=='SELECTED_NOT_QUALIFIED' and selection['group']=='tillage_workspace34_component'
   assert selection['candidate']=='928e5c34cf63afc90264e1f5e4ab8b85b630f159'
   assert subprocess.check_output(['git','diff','--name-only',selection['candidate'],SOURCE],cwd=R).decode().splitlines()==['integration/f-ci/nomacro-complete01/TILLAGE_WORKSPACE34_SELECTION_V1.json']
   original=AcceptedPlatform(capsule,opt);reuse=json.loads(store.get('original-reuse/RESULT.json'))
   assert reuse['actual_source']==SOURCE and reuse['compiler_executions']==reuse['model_executions']==0 and not reuse['old_SOURCE_BUILD_or_path_fields_rewritten']
   assert reuse['original_provider_record_sha256']==SHA(original.get('original-provider/PREPARED.json'))==q['original_provider_record_sha256']
   for name,item in reuse['restored'].items():
    raw=original.get(name);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
   generated=store.get('build/tillage.f90');assert SHA(generated)==q['generated_sha256'] and generated==win.get('builds/'+opt+'/tillage.f90')
   source_inverse(generated,old.get('builds/'+opt+'/tillage.f90'),original.get('original-provider/build/swap-selected/tillage.f90'))
   meta=json.loads(store.get('build/BUILD.json'));assert meta['actual_source']==SOURCE and meta['generated_sha256']==SHA(generated)
   assert SHA(store.get('build/technical-state'))==meta['executable_sha256'] and len(meta['unchanged_original_objects'])==61
   for name,digest in meta['unchanged_original_objects'].items():assert SHA(original.get('original-provider/build/swap-obj/'+name))==digest
   commands=meta['commands'];assert len(commands)==63 and all(v['returncode']==0 for v in commands)
   for index,command in enumerate(commands):
    out=store.get('build/command-'+str(index)+'.stdout');err=store.get('build/command-'+str(index)+'.stderr');assert not err
    if command['kind']=='technical_negative':assert b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in out
    elif command['kind'] in ['technical_warm','technical_cold']:assert b'ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_DEFINED_STATE_NATIVE_PASS' in out
    elif command['kind']=='compiler':assert command['command'][1]=='-'+opt
    elif command['kind']=='link':assert not any(Path(v).name=='swap_main.o' for v in command['command'])
   for item in q['contexts']:
    phase,model=item['phase'],item['original_i_n_model'];assert item['optimization']==opt
    key=(opt,phase,model);assert key not in seen;seen.add(key);name=phase+'-'+str(model)+'.bin';raw=store.get('build/'+name);checked=native(raw,phase,model)
    assert checked['actual_sha256']==item['native_sha256'] and store.get('build/'+name+'.cold.bin')==raw==win.get('builds/'+opt+'/'+name)
    assert item['NumLay']==3 and item['live_MaxNumSoilHo']==2
    for role,digest in item['corruption_refusals'].items():
     poison=store.get('build/'+phase+'-'+str(model)+'-'+role+'.bin')
     assert SHA(poison)==digest and poison==win.get('builds/'+opt+'/'+phase+'-'+str(model)+'-'+role+'.bin')
    results.append(dict(optimization=opt,phase=phase,model=model,complete_native_bytes=checked,actual_Windows_and_Ubuntu_generated_module_and_all_native_bytes_exact=True,all_eight_corruption_roles_exact=True))
   for name in store.names:store.get(name)
  assert seen=={(o,p,m) for o in ['O0','O2'] for p in ['initial','post'] for m in [1,2,3]}
 return dict(status='INDEPENDENT_WINDOWS_UBUNTU_ORIGINAL_WORKSPACE_SOURCE_SDK_CODECS_ALL_NATIVE_AND_NEGATIVE_ROLES_PASS',archive_source=revision,actual_Ubuntu_source=SOURCE,Windows=windows,Ubuntu=results,actual_fresh_cold_contexts_all_platforms=24,actual_corruption_refusals_all_platforms=192,original_physical_source_and_four_codecs_literal=True,physical_tillage_or_host_composition_qualified=False,canonical_admission=False,compiler_executions=0,model_executions=0,functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--revision',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit(a.revision)
 with a.output.open('x',encoding='utf8') as f:f.write(json.dumps(q,indent=2)+'\n')
 print(q['status'],flush=True)
