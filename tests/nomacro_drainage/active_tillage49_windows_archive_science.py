"""Independent actual-Git Windows49 laws, native mutants and public endpoints."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,struct,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage48_host_archives import Layers
from active_tillage47_control_science import source_identity,checkpoint
from active_tillage49_host_science import observe,crc64
R=Path(__file__).resolve().parents[2];DATA='b1a3b786cec246bbc347d2ec7844c8fb215e261e'
W='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600';H=lambda b:hashlib.sha256(b).hexdigest()
STEMS=['TILLAGE49_FIRST_CONTROLLER_ARGUMENT_REFUSAL_AND_TWO_COMPLETED_PREFIXES_RAW_V1','TILLAGE49_WINDOWS_LONG_PATH_REFUSAL_AND_COMPLETED_PARTIAL_ZERO_PREFIXES_RAW_V1','TILLAGE49_WINDOWS_CURRENT_16_CONTEXTS_PAIRED_PREFIX_NATIVE_PUBLIC_SCIENCE_RAW_V1']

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
  assert current.record['sha256']=='9c11ef7c6af6ab656a94d71b258c8327bf0ebd7b81b6361fef4ba84555cd503c'
  inputs=Archive(proof,'TILLAGE49_PREPARED_INPUTS_READER_OBSERVERS_AND_FOCUSED_SEAM_CONTROLLERS_RAW_V1',stack);assert inputs.record['sha256']=='822453f8a4153c6aa536860400c5e7fae3255c1f9bfb70e39399f2f36a7f9ed7'
  def resolve(path):
   value=str(path).replace('\\','/').rstrip('/');prefix=W+'/tillage49-original-depth-inputs-v1/'
   if value.startswith(prefix):return inputs.view('work/tillage49-original-depth-inputs-v1/'+value[len(prefix):])
   for prefix,target in ((W+'/evidence/','evidence/'),(W+'/','work/')):
    if value.startswith(prefix):return layers.view(target+value[len(prefix):])
   raise AssertionError('Unmapped actual Windows49 path '+value)
  for opt in ('O0','O2'):
   root='evidence/tillage49-focused-windows-'+opt+'-v4';batch=json.loads(current.get(root+'/RESULT.json'));assert batch['actual_source']=='c493c3194aa59b49a6b388a0e64ed3ff09184b50' and batch['status'].startswith('FOCUSED_ORIGINAL_DEPTH49_FOUR_PAIRED') and len(batch['contexts'])==8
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
    label=c['actual_short_label'];public=c['public'];pubroot=current.view(root+'/'+label+'p');assert json.loads((pubroot/'RESULT.json').read_bytes())==public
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
   for pair in batch['pairs']:
    rows=lambda path:[json.loads(v) for v in (resolve(path)/'trajectory/daily.jsonl').read_bytes().splitlines()]
    physical=lambda rows:[{k:v for k,v in r.items() if k not in ('column','revision','active_tillage_state')} for r in rows]
    assert physical(rows(pair['legacy_profile']))==physical(rows(pair['new_depth_profile']))
    print('ACTUAL_GIT_WINDOWS49_PAIRED_PHYSICAL_SOURCE_NATIVE_PUBLIC_PASS',opt,pair['seed'],flush=True)
  for store in stores:
   for name in store.names:store.get(name)
 assert len(records)==16 and sum(c['compiled_refusals'] for c in records)==216
 return dict(status='SIXTEEN_WINDOWS49_CURRENT_ORIGINAL_LAWS_48_PRIMARY_DAYS16_COLD_216_NATIVE64_PUBLIC48_EARLY_AND8_PAIRS_INDEPENDENT_GIT_PASS',actual_data=proof.revision,contexts=records,actual_primary_days=48,exact_cold_windows=16,compiled_refusals=216,genuine_compiled=32,public_endpoints=64,early_refusals=48,exact_physical_pairs=8,model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)

def git_source(ref,path):return subprocess.check_output(['git','show',ref+':'+path],cwd=R)
