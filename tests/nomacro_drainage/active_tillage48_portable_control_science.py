"""Independent actual Git bytes for42 current Ubuntu native/public seams."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,struct,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage47_control_science import checkpoint,source_identity
from active_tillage48_host_science import crc64
R=Path(__file__).resolve().parents[2]
DATA='f61667cefbb814c1ff91da037c9be78ce0b4e765'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def portable_controls(proof=None):
 proof=proof or GitArchiveSource(R,DATA);official=json.loads((proof/'TILLAGE48_CURRENT_CONTROLS_ARTIFACTS_ORIGINAL_API_V1.json').read_bytes())['artifacts'];assert len(official)==14
 report=dict(status='RUNNING_GENUINE_ACTUAL_GIT_CURRENT_NATIVE_PUBLIC_CONTROLS',actual_data=proof.revision,actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),cohorts=[],model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
 def save():pass
 for artifact in official:
  with ExitStack() as stack:
   stem=f"TILLAGE48_UBUNTU_CURRENT_CONTROLS_{artifact['id']}_ORIGINAL_ARTIFACT_V1";ctl=Archive(proof,stem,stack);summary=json.loads(ctl.get('RESULT.json'));host=Archive(proof,summary['artifact']['stem'],stack);assert ctl.record['sha256']==artifact['digest'].removeprefix('sha256:') and ctl.record['bytes']==artifact['size_in_bytes']
   assert summary['actual_observer_source']==ctl.get('actual-source.txt').decode().strip()=='c8e258394b2535ca6b9af3703fdefabfdd23024e';assert summary['full_qualified_periods_reexecuted']==0
   assert ctl.get('actual-tree.txt').decode().strip()==subprocess.check_output(['git','rev-parse',summary['actual_observer_source']+'^{tree}'],cwd=R,text=True).strip()
   assert not subprocess.check_output(['git','diff','--name-only',summary['original_producer'],summary['actual_observer_source'],'--','app','src','tools','reference'],cwd=R)
   batch=json.loads(host.get('observations/RESULT.json'));assert batch['passed']==15 and batch['refused_or_censored']==0
   def resolve(p,prefix):
    p=str(p).replace('\\','/');assert p.startswith(prefix),p;return p[len(prefix):]
   old=lambda p:resolve(p,'/home/runner/work/_temp/tillage48/');new=lambda p:resolve(p,'/home/runner/work/_temp/tillage48-controls/')
   cohort=dict(artifact_id=artifact['id'],seed=summary['seed'],optimization=summary['optimization'],contexts=[]);report['cohorts'].append(cohort)
   for index,c in enumerate(summary['contexts']):
    case=c['case'];day=c['origin_day'];entry=next(v for v in batch['contexts'] if v['case']==case);runtime=old(entry['profiles'][-1]['actual_profile']);prior=json.loads(host.get(runtime+'/RESULT.json'));before_raw=host.get(old(prior['build_root'])+'/BUILD.json');after_raw=ctl.get('current-readers/'+case+'/bundle/BUILD.json');before=json.loads(before_raw);after=json.loads(after_raw)
    source_identity(before,prior['actual_binary_producer_source']);source_identity(after,summary['actual_observer_source']);assert before['identity']==after['identity'] and before['project']==after['project'] and before['inputs']==after['inputs'] and before['binding']==after['binding']
    for name,digest in before['identity']['donor_generated'].items():assert SHA(host.get(old(prior['build_root'])+'/'+name))==digest and ctl.get('current-readers/'+case+'/bundle/'+name)==host.get(old(prior['build_root'])+'/'+name)
    for role,digest in after['executable_sha256'].items():assert SHA(ctl.get('current-readers/'+case+'/bundle/day_'+role))==digest
    warm=runtime+'/trajectory/';original_zip=host.get(warm+f'accepted-column-1-day-{day}.zip');genuine,_=checkpoint(original_zip)
    root=f'{index:02d}-b{c["bottom"]}-d{day}';native=json.loads(ctl.get(root+'-native/RESULT.json'));assert native==c['compiled'];assert native['actual_original_checkpoint_sha256']==SHA(original_zip) and native['physical_model_days']==0
    assert len(native['controls'])==(9 if native['phase']==1 else 15)
    for v in native['controls']:
     p=root+'-native/'+v['role'];raw=ctl.get(p+'/origin/macro.bin');stdout=ctl.get(p+'/donor.stdout');stderr=ctl.get(p+'/donor.stderr');positive=v['role'].startswith('genuine');assert SHA(raw)==v['sha256'] and v['ready']==positive and b'HYBRID_DAY_RETURN' not in stdout
     footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160;assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0]
     if positive:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and not stderr and v['returncode']==100 and v['receipt_refusal'] is None
     else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and v['returncode'] not in (0,100) and v['receipt_refusal']
    public=json.loads(ctl.get(root+'-public/RESULT.json'));assert public==c['public'];assert public['actual_current_reader_BUILD_sha256']==SHA(after_raw) and public['actual_original_comparison_BUILD_sha256']==SHA(before_raw) and public['original_origin_sha256']==SHA(original_zip) and public['actual_public_origin_sha256']==SHA(original_zip)
    assert all(public[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact')) and public['full_qualified_periods_reexecuted']==0 and public['public_endpoints']==4
    for folder,target_day in [('external/trial-1',day+1),('external/trial-2',day+1),('external',day+1),('recovered/trial-1',day+2)]:
     n=f'accepted-column-1-day-{target_day}.zip';actual,manifest=checkpoint(ctl.get(root+'-public/'+folder+'/'+n));expected,_=checkpoint(host.get(warm+n));assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==after['binding']; assert (manifest['binding'].get('external_daily')==dict(version=1,source_sha256=SHA(subprocess.check_output(['git','show',summary['actual_observer_source']+':app/hybrid_water/daily_coupling.py'],cwd=R)),coupling_id='tillage48-original-output',forcing='original-project') if folder=='external' else 'external_daily' not in manifest['binding'])
     for key in ('macro.bin','result.end'):assert actual[key]==expected[key],(case,folder,key)
    early=json.loads(ctl.get(root+'-preflight/RESULT.json'));assert early==c['preflight'];assert early['model_process_attempts']==early['model_prepare_attempts']==[] and early['physical_model_days']==0 and early['genuine_initial_reader_accepted'] and len(early['controls'])==3
    accepted=ctl.get(new(public['actual_current_reader_checkpoint']));assert SHA(accepted)==early['actual_origin_sha256']
    for v in early['controls']:
     forged=ctl.get(root+'-preflight/'+v['role']+'.zip');files,_=checkpoint(forged);assert SHA(forged)==v['forged_zip_sha256'] and SHA(files['macro.bin'])==v['mutant_native_sha256'] and v['error']
    cohort['contexts'].append(dict(case=case,day=day,phase=native['phase'],compiled_refusals=len(native['controls'])-2,genuine_compiled=2,public_endpoints=4,early_refusals=3));save()
   print('INDEPENDENT_ACTUAL_GIT_CURRENT_NATIVE_PUBLIC_CONTROLS_PASS',summary['optimization'],summary['seed'],len(cohort['contexts']),flush=True)
 contexts=[c for cohort in report['cohorts'] for c in cohort['contexts']];assert len(contexts)==42
 counts={k:sum(c[k] for c in contexts) for k in ('compiled_refusals','genuine_compiled','public_endpoints','early_refusals')};assert counts==dict(compiled_refusals=522,genuine_compiled=84,public_endpoints=168,early_refusals=126)
 report.update(status='ALL42_GENUINE_UBUNTU_CURRENT_COMPILED_NATIVE_PUBLIC_AND_EARLY_REFUSALS_INDEPENDENT_ACTUAL_GIT_PASS',contexts=42,counts=counts);save()
 return report
