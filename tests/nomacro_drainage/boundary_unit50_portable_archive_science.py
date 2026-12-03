"""Independent original Ubuntu50 source, physical, native and public byte audit."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,struct,subprocess,zipfile
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage47_control_science import checkpoint,source_identity
from active_tillage49_host_science import observe,crc64
from boundary_unit50_inline_archive_science import same_horizon_mutants
from boundary_unit50_source_snapshot import SCOPES
from historical_tspack_archive_science import ledger
from initial_profile_age_ledger import read as age_ledger
R=Path(__file__).resolve().parents[2];DATA='1915a4142bad78dc1a3fc4428ed7a20037a12992'
SOURCE='13329749b31cbc5ff20c17f9758dd7b21754aaeb';ROOT='/home/runner/work/_temp/boundary50/'
H=lambda raw:hashlib.sha256(raw).hexdigest()
EXPECTED={'O0':'32706a05aa4027c7c975fc9208c8a24135a3c9925a0728900ab755002091672d','O2':'f813f2ba5047009c4f9f23676050efaa43bfe602dd4ba21242e30ea89a8f705f'}
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def indexed_source(store):
 record=json.loads(store.get('source/actual-producer-source-inventory.json'));raw=store.get('source/actual-producer-source.zip')
 assert record['actual_source']==SOURCE and record['actual_tree']==git('rev-parse',SOURCE+'^{tree}').decode().strip()
 assert (record['bytes'],record['sha256'])==(len(raw),H(raw)) and record['network_or_git_archive_executions']==0
 expected={}
 for entry in git('ls-tree','-r','-z',SOURCE,'--',*SCOPES).split(b'\0'):
  if entry:
   header,name=entry.split(b'\t',1);mode,kind,oid=header.decode().split();assert kind=='blob';expected[name.decode()]=(mode,oid)
 assert set(expected)==set(record['files'])
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==len(expected) and set(z.namelist())==set(expected)
  for name,(mode,oid) in expected.items():
   data=z.read(name);item=record['files'][name];assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid
   assert (item['mode'],item['indexed_git_blob'],item['bytes'],item['sha256'])==(mode,oid,len(data),H(data))
 return dict(actual_source=SOURCE,indexed_blobs=len(expected),exact_original_Git_blob_IDs_verified=True,network_or_git_archive_executions=0)


def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[];pairs=[];captures=[]
 physical=lambda rows:[{k:v for k,v in row.items() if k not in ('column','revision')} for row in rows]
 with ExitStack() as stack:
  for opt in ['O0','O2']:
   store=Archive(proof,'TILLAGE50_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1',stack);assert store.record['sha256']==EXPECTED[opt]
   assert store.get('actual-source.txt').decode().strip()==SOURCE and store.get('actual-tree.txt').decode().strip()==git('rev-parse',SOURCE+'^{tree}').decode().strip()
   captures.append(indexed_source(store));portable=json.loads(store.get('PORTABLE.json'));assert portable['status']=='TEN_ACTUAL_PORTABLE_BOUNDARY_UNIT50_CONTEXTS_PHYSICAL_NATIVE_PUBLIC_AND_EARLY_PASS_NOT_ADMITTED' and portable['actual_producer']==SOURCE and portable['optimization']==opt
   assert len(portable['commands'])==2 and all(v['returncode']==0 for v in portable['commands']) and portable['source_only_provider_model_executions']==0
   prepared=store.get('original-provider/PREPARED.json');assert H(prepared)==portable['actual_PREPARED_sha256']
   for name,digest in json.loads(prepared)['provider_files'].items():assert H(store.get('original-provider/'+name))==digest
   workflow='.github/workflows/nomacro-boundary-unit50.yml';assert store.get('actual-workflow-path.txt').decode().strip()==workflow and store.get('actual-workflow.yml')==git('show',SOURCE+':'+workflow)
   def resolve(path):
    value=str(path).replace('\\','/').rstrip('/');assert value.startswith(ROOT),('Unmapped original Ubuntu50 path',value)
    return store.view(value[len(ROOT):])
   def bundle(view,producer,tillage=False):
    raw=(view/'BUILD.json').read_bytes();meta=json.loads(raw);identity=meta['identity']
    if tillage:source_identity(meta,producer)
    else:
     fields=[(identity[key],'app/hybrid_water/'+name) for key,name in [('host','daily_host.py'),('driver','main.f90'),('adapter','donor_adapter.f90')]]+[(digest,name) for name,digest in identity['kernel_sources']]
     for digest,name in fields:
      body=git('show',producer+':'+name);assert digest in (H(body),H(body.replace(b'\n',b'\r\n')))
    for key in ['donor_flags','kernel_flags']:assert all(flag in identity[key] for flag in ['-'+opt,'-ffp-contract=off'])
    for name,digest in identity['donor_generated'].items():assert H((view/name).read_bytes())==digest
    for role,digest in meta['executable_sha256'].items():assert H((view/('day_'+role)).read_bytes())==digest
    return meta,H(raw)
   def public_bytes(pub,full,meta,coupling_id):
    for folder,day in [('external/trial-1',2),('external/trial-2',2),('external',2),('recovered/trial-1',3)]:
     files,manifest=checkpoint((pub/folder/('accepted-column-1-day-'+str(day)+'.zip')).read_bytes());expected,_=checkpoint((full/('accepted-column-1-day-'+str(day)+'.zip')).read_bytes())
     assert all(files[name]==expected[name] for name in ['macro.bin','result.end'])
     assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==meta['binding']
     if folder=='external':assert manifest['binding']['external_daily']['coupling_id']==coupling_id
     else:assert manifest['binding'].get('external_daily') is None
   batch=json.loads(store.get('base-observations/RESULT.json'));assert batch['actual_source']==SOURCE and batch['status']=='BOUNDARY_UNIT50_THREE_BASE_PAIRS_SIX_CURRENT_PREFIXES_AND_OWN_COLD_PASS_NOT_ADMITTED' and len(batch['contexts'])==6
   lookup={}
   for index,c in enumerate(batch['contexts']):
    profile=resolve(c['profile']);qraw=(profile/'RESULT.json').read_bytes();q=json.loads(qraw);build=resolve(c['bundle']);meta,digest=bundle(build,SOURCE)
    assert digest==c['actual_BUILD_sha256']==q['actual_BUILD_sha256'] and H(qraw)==c['profile_RESULT_sha256'] and q['actual_binary_producer_source']==SOURCE
    inputs=resolve(q['input_root']);assert dict(q['input_inventory'])==meta['inputs']
    for name,value in meta['inputs'].items():assert H((inputs/name).read_bytes())==value
    full=profile/'trajectory';_,budgets=ledger((full/'daily.jsonl').read_bytes(),0,3,c['kind']=='cde');assert budgets==q['independent_primary_budget']
    rows=[json.loads(line) for line in (full/'daily.jsonl').read_bytes().splitlines()];cold=[json.loads(line) for line in (profile/'own-1/daily.jsonl').read_bytes().splitlines()];assert physical(cold)==physical(rows[1:]) and len(cold)==2 and len(rows)==3
    extra={}
    if c['kind']=='age':
     stdout=(full/'original/donor.stdout').read_bytes().decode();initial=next(tuple(map(float,line.split()[1:])) for line in stdout.splitlines() if line.startswith('HYBRID_AGE_CUMULATIVE '));extra['independent_AGE']=age_ledger(rows,initial);assert extra['independent_AGE']==q['independent_primary_AGE']
    actual,_=checkpoint((profile/'own-1/accepted-column-1-day-3.zip').read_bytes());warm,_=checkpoint((full/'accepted-column-1-day-3.zip').read_bytes());assert all(actual[name]==warm[name] for name in ['macro.bin','result.end'])
    public=c['public'];pub=store.view('base-observations/'+c['kind']+'-'+str(index%2)+'p');assert json.loads((pub/'RESULT.json').read_bytes())==public
    assert public['exact_discard_replay_accept_disk_recovery'] and public['foreign_actual_input_binding_refused_before_model'] and public['model_launch_attempts_before_refusal']==0
    public_bytes(pub,full,meta,'paired50-input-unit');lookup[(c['kind'],c['mode'])]=rows
    records.append(dict(optimization=opt,family='base',kind=c['kind'],mode=c['mode'],actual_binary_producer=SOURCE,actual_BUILD_sha256=digest,independent_budget=budgets,complete_native_own_cold_and_four_public_endpoints_exact=True,early_binding_refusals=1,**extra))
   for kind in ['water','cde','age']:
    assert physical(lookup[(kind,'bbc')])==physical(lookup[(kind,'inline')]);pairs.append(dict(optimization=opt,kind=kind,days=3,all_physical_fields_exact=True))
   batch=json.loads(store.get('tillage-observations/RESULT.json'));assert batch['actual_source']==SOURCE and batch['status']=='FOUR_CURRENT_INLINE_TILLAGE50_PREFIXES_NATIVE_PUBLIC_EARLY_AND_INDEPENDENT_SCIENCE_PASS_NOT_ADMITTED' and len(batch['contexts'])==4
   for c in batch['contexts']:
    profile=resolve(c['actual_profile']);qraw=(profile/'RESULT.json').read_bytes();q=json.loads(qraw);build=resolve(c['actual_bundle']);meta,digest=bundle(build,SOURCE,True)
    assert digest==c['actual_BUILD_sha256'] and H(qraw)==c['actual_profile_RESULT_sha256'] and q['actual_binary_producer_source']==SOURCE
    science=observe(profile,build,resolve(q['input_root']),resolve);assert science==c['science'] and science['days']==3 and len(science['cold'])==1
    full=profile/'trajectory';original_zip=(full/'accepted-column-1-day-1.zip').read_bytes();genuine,_=checkpoint(original_zip);native=c['compiled'];assert native['actual_original_checkpoint_sha256']==H(original_zip) and native['actual_reader_BUILD_sha256']==digest
    expected=same_horizon_mutants(genuine['macro.bin']);roles=set();negative=positive=0
    for v in native['controls']:
     target=resolve(v['actual_output']);raw=(target/'origin/macro.bin').read_bytes();stdout=(target/'donor.stdout').read_bytes();stderr=(target/'donor.stderr').read_bytes();yes=v['role'].startswith('genuine')
     assert H(raw)==v['sha256'] and v['ready']==yes and b'HYBRID_DAY_RETURN' not in stdout
     footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160
     assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0]
     if yes:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and not stderr and v['returncode']==100 and v['receipt_refusal'] is None;positive+=1
     else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and v['returncode'] not in (0,100) and v['receipt_refusal'];negative+=1
     if v['role'] in expected:assert raw==expected[v['role']];roles.add(v['role'])
    assert roles==set(expected) and positive==2
    label=c['short'];pub=store.view('tillage-observations/'+label+'p');public=c['public'];assert json.loads((pub/'RESULT.json').read_bytes())==public and all(public[k] for k in ['discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact'])
    assert public['actual_public_origin_sha256']==public['original_origin_sha256']==H(original_zip);public_bytes(pub,full,meta,'tillage48-original-output')
    early=c['early'];earlyroot=store.view('tillage-observations/'+label+'e');assert json.loads((earlyroot/'RESULT.json').read_bytes())==early and early['model_process_attempts']==early['model_prepare_attempts']==[] and early['physical_model_days']==0 and early['genuine_initial_reader_accepted']
    assert H(resolve(public['actual_current_reader_checkpoint']).read_bytes())==early['actual_origin_sha256']
    for v in early['controls']:
     raw=(earlyroot/(v['role']+'.zip')).read_bytes();files,_=checkpoint(raw);assert H(raw)==v['forged_zip_sha256'] and H(files['macro.bin'])==v['mutant_native_sha256'] and v['error']
    assert len(early['controls'])==3
    records.append(dict(optimization=opt,family='tillage',case=c['case'],actual_binary_producer=SOURCE,actual_BUILD_sha256=digest,science=science,compiled_refusals=negative,genuine_compiled=positive,public_endpoints=4,early_refusals=3))
   for name in store.names:store.get(name)
   print('TEN_ORIGINAL_UBUNTU50_CURRENT_PHYSICAL_NATIVE_PUBLIC_AND_EARLY_CONTEXTS_INDEPENDENT_GIT_PASS',opt,flush=True)
 assert len(records)==20 and len(pairs)==6 and sum(c.get('compiled_refusals',0) for c in records)==108
 return dict(status='TWENTY_ORIGINAL_UBUNTU50_CONTEXTS_60_PRIMARY_DAYS20_COLD_108_NATIVE80_PUBLIC36_EARLY_AND6_PAIRS_INDEPENDENT_GIT_PASS',actual_data=proof.revision,contexts=records,pairs=pairs,indexed_source_captures=captures,actual_primary_days=60,exact_cold_windows=20,compiled_refusals=108,genuine_compiled=16,public_endpoints=80,early_refusals=36,model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
