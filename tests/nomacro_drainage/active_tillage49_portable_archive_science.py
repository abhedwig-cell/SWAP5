"""Independent original Ubuntu49 artifact observations; no physical extraction."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,struct,subprocess,zipfile
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage47_control_science import source_identity,checkpoint
from active_tillage49_host_science import observe,crc64
from active_tillage49_windows_archive_science import same_horizon_mutants
R=Path(__file__).resolve().parents[2];SOURCE='c2e8bc68b70e76372edb44d7e7e05596e7658be1';A='/home/runner/work/_temp/tillage49';H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES={'O2':SOURCE,'O0':'fb3bd57c2cd10398853bb500b7dca6fc72cbf302'}

def indexed_source_capture(store,source):
 from active_tillage49_source_snapshot import SCOPES
 record=json.loads(store.get('source/actual-producer-source-inventory.json'))
 raw=store.get('source/actual-producer-source.zip')
 assert record['actual_source']==source and record['actual_tree']==git('rev-parse',source+'^{tree}').decode().strip()
 assert (record['bytes'],record['sha256'])==(len(raw),H(raw))
 assert record['network_or_git_archive_executions']==record['model_executions']==record['compiler_executions']==0
 expected={}
 for entry in git('ls-tree','-r','-z',source,'--',*SCOPES).split(b'\0'):
  if entry:
   header,name=entry.split(b'\t',1);mode,kind,oid=header.decode().split();assert kind=='blob';expected[name.decode()]=(mode,oid)
 assert set(expected)==set(record['files'])
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==len(expected) and set(z.namelist())==set(expected)
  for name,(mode,oid) in expected.items():
   data=z.read(name);item=record['files'][name]
   assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid
   assert (item['mode'],item['indexed_git_blob'],item['bytes'],item['sha256'])==(mode,oid,len(data),H(data))
 return dict(actual_source=source,indexed_blobs=len(expected),exact_original_Git_blob_IDs_verified=True,network_or_git_archive_executions=0)

def audit(proof,optimizations=('O0','O2')):
 records=[]
 with ExitStack() as stack:
  for opt in optimizations:
   source=SOURCES[opt]
   store=Archive(proof,'TILLAGE49_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1',stack);batch=json.loads(store.get('observations/RESULT.json'));portable=json.loads(store.get('PORTABLE.json'));prepared_raw=store.get('original-provider/PREPARED.json');prepared=json.loads(prepared_raw)
   assert batch['actual_source']==portable['actual_producer']==source and store.get('actual-source.txt').decode().strip()==source
   assert store.get('actual-tree.txt').decode().strip()==git('rev-parse',source+'^{tree}').decode().strip()
   assert not git('diff','--name-only',SOURCE,source,'--','app','src','tools','reference')
   workflow=store.get('actual-workflow-path.txt').decode().strip() if 'actual-workflow-path.txt' in store.names else '.github/workflows/nomacro-tillage49-focused.yml'
   assert workflow==('.github/workflows/nomacro-tillage49-resume-O0.yml' if opt=='O0' else '.github/workflows/nomacro-tillage49-focused.yml')
   assert store.get('actual-workflow.yml').replace(b'\r\n',b'\n')==git('show',source+':'+workflow).replace(b'\r\n',b'\n')
   if opt=='O0':indexed_source_capture(store,source)
   assert portable['optimization']==opt and portable['returncode']==0 and portable['actual_PREPARED_sha256']==H(prepared_raw) and portable['source_only_provider_model_executions']==0
   assert batch['status'].startswith('FOCUSED_ORIGINAL_DEPTH49_FOUR_PAIRED') and len(batch['contexts'])==8 and len(batch['pairs'])==4 and not batch['old_qualified_full_periods_reexecuted'] and not batch['new_full35day_periods_selected']
   for name,digest in prepared['provider_files'].items():assert H(store.get('original-provider/'+name))==digest
   def resolve(path):
    value=str(path).replace('\\','/').rstrip('/');assert value.startswith(A+'/'),('Changed original absolute artifact path',value)
    return store.view(value[len(A)+1:])
   for c in batch['contexts']:
    case=c['case'];profile=resolve(c['actual_profile']) if 'actual_profile' in c else store.view('observations/'+case+'-three-day');qraw=(profile/'RESULT.json').read_bytes();q=json.loads(qraw);bundle=resolve(q['build_root']);meta_raw=(bundle/'BUILD.json').read_bytes();meta=json.loads(meta_raw)
    assert H(qraw)==c['actual_profile_RESULT_sha256'] and H(meta_raw)==c['actual_BUILD_sha256'] and q['actual_binary_producer_source']==source;source_identity(meta,source)
    assert meta['identity']['compiler_sha256']==prepared['toolchain']['gfortran']['sha256']
    for key in ('donor_flags','kernel_flags'):assert all(v in meta['identity'][key] for v in ('-'+opt,'-ffp-contract=off','-march=x86-64','-mtune=generic'))
    for name,digest in meta['executable_sha256'].items():assert H((bundle/('day_'+name)).read_bytes())==digest
    science=observe(profile,bundle,resolve(q['input_root']),resolve);assert science==c['science'] and science['days']==3 and len(science['cold'])==1
    original_zip=(profile/'trajectory/accepted-column-1-day-1.zip').read_bytes();genuine,_=checkpoint(original_zip);native=c['compiled'];assert native['actual_original_checkpoint_sha256']==H(original_zip) and native['actual_reader_BUILD_sha256']==H(meta_raw)
    expected=same_horizon_mutants(genuine['macro.bin']);roles=set();refusals=positive=0
    for v in native['controls']:
     target=resolve(v['actual_output']) if 'actual_output' in v else store.view('observations/'+case+'-native-guards/'+v['role']);raw=(target/'origin/macro.bin').read_bytes();stdout=(target/'donor.stdout').read_bytes();stderr=(target/'donor.stderr').read_bytes();yes=v['role'].startswith('genuine')
     assert H(raw)==v['sha256'] and v['ready']==yes and b'HYBRID_DAY_RETURN' not in stdout
     footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160
     assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0]
     if yes:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and not stderr and v['returncode']==100 and v['receipt_refusal'] is None;positive+=1
     else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and v['returncode'] not in (0,100) and v['receipt_refusal'];refusals+=1
     if v['role'] in expected:assert raw==expected[v['role']];roles.add(v['role'])
    assert roles==set(expected) and positive==2
    public=c['public'];pubroot=store.view('observations/'+(c['actual_short_label']+'p' if 'actual_short_label' in c else case+'-public'));assert json.loads((pubroot/'RESULT.json').read_bytes())==public
    assert all(public[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact')) and public['public_endpoints']==4 and public['origin_day']==1
    assert public['actual_public_origin_sha256']==public['original_origin_sha256']==H(original_zip)
    for folder,day in (('external/trial-1',2),('external/trial-2',2),('external',2),('recovered/trial-1',3)):
     filename=f'accepted-column-1-day-{day}.zip';actual,manifest=checkpoint((pubroot/folder/filename).read_bytes());warm,_=checkpoint((profile/'trajectory'/filename).read_bytes())
     assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==meta['binding'];coupling=manifest['binding'].get('external_daily')
     if folder=='external':
      body=git('show',source+':app/hybrid_water/daily_coupling.py');assert {k:v for k,v in coupling.items() if k!='source_sha256'}==dict(version=1,coupling_id='tillage48-original-output',forcing='original-project') and coupling['source_sha256'] in (H(body),H(body.replace(b'\n',b'\r\n')))
     else:assert coupling is None
     assert all(actual[k]==warm[k] for k in ('macro.bin','result.end'))
    early=c['early'];earlyroot=store.view('observations/'+(c['actual_short_label']+'e' if 'actual_short_label' in c else case+'-early'));assert json.loads((earlyroot/'RESULT.json').read_bytes())==early and early['model_process_attempts']==early['model_prepare_attempts']==[] and early['physical_model_days']==0 and early['genuine_initial_reader_accepted']
    assert H(resolve(public['actual_current_reader_checkpoint']).read_bytes())==early['actual_origin_sha256']
    for v in early['controls']:
     data=(earlyroot/(v['role']+'.zip')).read_bytes();files,_=checkpoint(data);assert H(data)==v['forged_zip_sha256'] and H(files['macro.bin'])==v['mutant_native_sha256'] and v['error']
    assert len(early['controls'])==3
    records.append(dict(optimization=opt,case=case,actual_model_producer=source,actual_control_observer=source,science=science,compiled_refusals=refusals,genuine_compiled=positive,new_same_horizon_and_compartment_mutants_exact=True,public_endpoints=4,early_refusals=3))
   for pair in batch['pairs']:
    rows=lambda path:[json.loads(v) for v in (resolve(path)/'trajectory/daily.jsonl').read_bytes().splitlines()]
    physical=lambda rows:[{k:v for k,v in r.items() if k not in ('column','revision','active_tillage_state')} for r in rows]
    assert physical(rows(pair['legacy_profile']))==physical(rows(pair['new_depth_profile']))
    print('ACTUAL_GIT_UBUNTU49_PAIRED_PHYSICAL_SOURCE_NATIVE_PUBLIC_PASS',opt,pair['seed'],flush=True)
   for name in store.names:store.get(name)
 assert len(records)==8*len(optimizations) and sum(c['compiled_refusals'] for c in records)==108*len(optimizations)
 return dict(status='SELECTED_UBUNTU49_ORIGINAL_LAWS_CURRENT_NATIVE_PUBLIC_EARLY_AND_PAIRED_PREFIXES_INDEPENDENT_GIT_PASS',actual_data=proof.revision,selected=list(optimizations),contexts=records,actual_primary_days=24*len(optimizations),exact_cold_windows=8*len(optimizations),compiled_refusals=108*len(optimizations),genuine_compiled=16*len(optimizations),public_endpoints=32*len(optimizations),early_refusals=24*len(optimizations),exact_physical_pairs=4*len(optimizations),model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)

def git(*args):return subprocess.check_output(['git',*args],cwd=R)
