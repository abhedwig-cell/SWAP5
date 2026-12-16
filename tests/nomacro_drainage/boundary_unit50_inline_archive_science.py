"""Independent actual-Git inline50 laws, native mutants and public endpoints."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,struct,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage48_host_archives import Layers
from active_tillage47_control_science import source_identity,checkpoint
from active_tillage49_host_science import observe,crc64
R=Path(__file__).resolve().parents[2];DATA='3de031ee49df49d2d426f008ed97c7d9b3fadd73'
W='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600';H=lambda b:hashlib.sha256(b).hexdigest()
STEMS=['TILLAGE50_WINDOWS_EIGHT_INLINE_CONTEXTS_NATIVE_PUBLIC_AND_TWELVE_BASE_PUBLIC_SEAMS_RAW_V1']

def same_horizon_mutants(original):
 total=struct.unpack_from('<q',original,len(original)-8)[0];footer=len(original)-total;payload=footer+160
 _,_,nl,nn,nc=struct.unpack_from('<5i',original,payload+136);at=payload+164
 for kind,n in [('i',nn),('i',nl),('d',nn),('d',nn),('d',nn),('d',nl),('d',nc*nl),('d',nc*nn),('d',nn),('d',nn),('d',nn),('d',nn),('d',nl),('d',nl)]:at+=(4 if kind=='i' else 8)*n
 private=at+8;_,nt,_,nr,_,_,_,_=struct.unpack_from('<8i',original,private+136)
 zpos=private+176+4*(nt+nr+nt+nt)+8*(nt+1)
 values=struct.unpack_from('<'+str(nt)+'d',original,zpos);maximum=struct.unpack_from('<d',original,private+168)[0];assert max(values)==maximum
 def edit(changes):
  raw=bytearray(original)
  for pos,value in changes:struct.pack_into('<d',raw,pos,value)
  struct.pack_into('<Q',raw,len(raw)-40,crc64(raw[payload+136:-40]));struct.pack_into('<Q',raw,len(raw)-16,crc64(raw[footer:-16]));return bytes(raw)
 first=values[0];other=(.5 if first==0 else first+.25 if first<1 else first-.01)
 return {'immutable-same-horizon-individual-depth':edit([(zpos,other)]),'immutable-same-compartment-maximum-and-table':edit([(private+168,maximum-.01)]+[(zpos+8*j,maximum-.01) for j,z in enumerate(values) if z==maximum])}

def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[]
 with ExitStack() as stack:
  stores=[Archive(proof,stem,stack) for stem in STEMS];current=stores[-1];layers=Layers(stores)
  assert current.record['sha256']=='c3aeaee6d726fc6021945a7dae8e365f67ab8e0d0a85a486946289e6050b74f9'
  def resolve(path):
   value=str(path).replace('\\','/').rstrip('/')
   for prefix,target in ((W+'/evidence/','evidence/'),(W+'/','work/')):
    if value.startswith(prefix):return layers.view(target+value[len(prefix):])
   raise AssertionError('Unmapped actual Windows50 path '+value)
  for opt in ('O0','O2'):
   root='evidence/tillage50-inline-tillage-'+opt+'-v1';batch=json.loads(current.get(root+'/RESULT.json'));assert batch['actual_source']=='d256fac6c083b2959f57739e2d88b39c913d7e60' and batch['status']=='FOUR_CURRENT_INLINE_TILLAGE50_PREFIXES_NATIVE_PUBLIC_EARLY_AND_INDEPENDENT_SCIENCE_PASS_NOT_ADMITTED' and len(batch['contexts'])==4
   for c in batch['contexts']:
    profile=resolve(c['actual_profile']);qraw=(profile/'RESULT.json').read_bytes();q=json.loads(qraw);bundle=resolve(c['actual_bundle']);meta_raw=(bundle/'BUILD.json').read_bytes();meta=json.loads(meta_raw)
    assert H(qraw)==c['actual_profile_RESULT_sha256'] and H(meta_raw)==c['actual_BUILD_sha256'];source_identity(meta,q['actual_binary_producer_source'])
    assert meta['identity']['compiler_sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
    for key in ('donor_flags','kernel_flags'):assert all(v in meta['identity'][key] for v in ('-'+opt,'-ffp-contract=off','-march=x86-64','-mtune=generic'))
    for name,digest in meta['executable_sha256'].items():assert H((bundle/('day_'+name+'.exe')).read_bytes())==digest
    science=observe(profile,bundle,resolve(q['input_root']),resolve);assert science==c['science'] and science['days']==3 and len(science['cold'])==1
    original_zip=(profile/'trajectory/accepted-column-1-day-1.zip').read_bytes();genuine,_=checkpoint(original_zip);native=c['compiled'];assert native['actual_original_checkpoint_sha256']==H(original_zip) and native['actual_reader_BUILD_sha256']==H(meta_raw)
    expected=same_horizon_mutants(genuine['macro.bin']);roles=set();refusals=positive=0
    for v in native['controls']:
     target=resolve(v['actual_output']);raw=(target/'origin/macro.bin').read_bytes();stdout=(target/'donor.stdout').read_bytes();stderr=(target/'donor.stderr').read_bytes();yes=v['role'].startswith('genuine')
     assert H(raw)==v['sha256'] and v['ready']==yes and b'HYBRID_DAY_RETURN' not in stdout
     footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160
     assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0]
     if yes:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and not stderr and v['returncode']==100 and v['receipt_refusal'] is None;positive+=1
     else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and v['returncode'] not in (0,100) and v['receipt_refusal'];refusals+=1
     if v['role'] in expected:assert raw==expected[v['role']];roles.add(v['role'])
    assert roles==set(expected) and positive==2
    label=c['short'];public=c['public'];pubroot=current.view(root+'/'+label+'p');assert json.loads((pubroot/'RESULT.json').read_bytes())==public
    assert all(public[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact')) and public['public_endpoints']==4 and public['origin_day']==1
    assert public['actual_public_origin_sha256']==public['original_origin_sha256']==H(original_zip)
    for folder,day in (('external/trial-1',2),('external/trial-2',2),('external',2),('recovered/trial-1',3)):
     filename=f'accepted-column-1-day-{day}.zip';actual,manifest=checkpoint((pubroot/folder/filename).read_bytes());warm,_=checkpoint((profile/'trajectory'/filename).read_bytes())
     assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==meta['binding']
     coupling=manifest['binding'].get('external_daily')
     if folder=='external':
      body=git_source(batch['actual_source'],'app/hybrid_water/daily_coupling.py');assert {k:v for k,v in coupling.items() if k!='source_sha256'}==dict(version=1,coupling_id='tillage48-original-output',forcing='original-project') and coupling['source_sha256'] in (H(body),H(body.replace(b'\n',b'\r\n')))
     else:assert coupling is None
     assert all(actual[k]==warm[k] for k in ('macro.bin','result.end'))
    early=c['early'];earlyroot=current.view(root+'/'+label+'e');assert json.loads((earlyroot/'RESULT.json').read_bytes())==early and early['model_process_attempts']==early['model_prepare_attempts']==[] and early['physical_model_days']==0 and early['genuine_initial_reader_accepted']
    assert H(resolve(public['actual_current_reader_checkpoint']).read_bytes())==early['actual_origin_sha256']
    for v in early['controls']:
     data=(earlyroot/(v['role']+'.zip')).read_bytes();files,_=checkpoint(data);assert H(data)==v['forged_zip_sha256'] and H(files['macro.bin'])==v['mutant_native_sha256'] and v['error']
    assert len(early['controls'])==3
    records.append(dict(optimization=opt,case=c['case'],actual_model_producer=q['actual_binary_producer_source'],actual_control_observer=batch['actual_source'],science=science,compiled_refusals=refusals,genuine_compiled=positive,new_same_horizon_and_compartment_mutants_exact=True,public_endpoints=4,early_refusals=3))
   print('ACTUAL_GIT_WINDOWS50_INLINE_PHYSICAL_SOURCE_NATIVE_PUBLIC_PASS',opt,flush=True)
  for store in stores:
   for name in store.names:store.get(name)
 assert len(records)==8 and sum(c['compiled_refusals'] for c in records)==108
 return dict(status='EIGHT_WINDOWS50_INLINE_ORIGINAL_LAWS_24_PRIMARY_DAYS8_COLD_108_NATIVE32_PUBLIC24_EARLY_INDEPENDENT_GIT_PASS',actual_data=proof.revision,contexts=records,actual_primary_days=24,exact_cold_windows=8,compiled_refusals=108,genuine_compiled=16,public_endpoints=32,early_refusals=24,model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)

def git_source(ref,path):return subprocess.check_output(['git','show',ref+':'+path],cwd=R)
