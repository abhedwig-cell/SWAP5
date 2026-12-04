"""Read original Linux57 artifact/source custody and independently check math."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,math,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from coefficient57_host_science import observe_archive,SOURCE
H=lambda raw:hashlib.sha256(raw).hexdigest()
RUN=47318241811


def components(archive,prepared,opt):
 result=[]
 for index,expected in [(0,0),(1,100)]:
  prefix='component-'+str(index);raw=archive.get(prefix+'/RESULT.json');q=json.loads(raw)
  assert q['status']=='REAL_COMPILED_COEFFICIENT_DERIVATIVE_AND_STATIC_INPUT_WITNESS_COMPONENT_PASS_NOT_FULL_RUNTIME_ADMISSION'
  assert q['actual_source']==SOURCE and q['optimization']==opt and q['original_provider_sha256']==H(prepared)
  assert q['expected_controlled_age_days']==expected and q['actual_original_AGE_initialized'] and not q['full_native_model_restart_claimed'] and q['model_days']==0
  exe=archive.get('component-build-'+str(index)+'/coefficient57-age-native.exe')
  assert exe.startswith(b'\x7fELF') and H(exe)==q['executable_sha256']
  native=archive.get(prefix+'/positive-write/component-native.bin');words=6*1000*5+12*113
  assert len(native)==16*words+236 and native[:8*words]==native[8*words:16*words]
  footer=struct.unpack('<8s20i64s64sddi',native[-236:]);assert footer[0]==b'S5CFXA57' and footer[1]==5701 and footer[1:11]==footer[11:21]
  values=struct.unpack('<'+str(words)+'d',native[:8*words]);assert all(map(math.isfinite,values))
  positives=refusals=derivatives=0;initial=[]
  for item in q['compiler_and_link_commands']+q['contexts']:
   out=archive.get(prefix+'/'+item['stdout']);err=archive.get(prefix+'/'+item['stderr'])
   assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256']
   if 'expected_refusal' not in item:assert item['returncode']==0;continue
   assert item['actual_outcome_matches']
   if item['expected_refusal'] is not None:
    assert item['returncode']!=0 and item['expected_refusal'].encode() in out+err;refusals+=1;continue
   assert item['returncode']==0 and b'PROCESS57_ORIGINAL_AGE_INITIALIZER_AND_INPUT_COMPONENT_PASS' in out;positives+=1
   for line in out.decode().splitlines():
    fields=line.split()
    if not fields:continue
    if fields[0]=='PROCESS57_ORIGINAL_AGE_INITIALIZED':
     n=int(fields[1]);low,high,stock=map(float,fields[2:]);assert n==113 and low==high==expected and stock>=0 and (stock==0 if expected==0 else stock>0);initial.append(stock)
    if fields[0]=='COEFFICIENT55_CORRECTED_DERIVATIVE':
     layer,j=map(int,fields[1:3]);head,w,c,k,dk,fd=map(float,fields[3:]);x=abs(head);at=1+int(100*x) if head>-1 else 101+int(100*math.log10(x))
     assert dk==-values[5*5000+(layer-1)*1000+at-1] and abs(dk-fd)<=1e-7*max(1.,abs(dk));derivatives+=1
  assert positives==q['positive_components']==2 and refusals==q['genuine_compiled_refusals']==16 and derivatives==30 and len(initial)==2 and initial[0]==initial[1]
  result.append(dict(report_sha256=H(raw),native_sha256=H(native),actual_initial_AGE_days=expected,initial_native_AGE_stock_cm_day=initial,exact_derivatives=derivatives,compiled_refusals=refusals,positive_calls=positives))
 return result


def observe(evidence,opt,work,api_archive=None):
 with ExitStack() as stack:
  archive=Archive(evidence,'COEFFICIENT57_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1',stack);record=archive.record
  assert record['actual_workflow_source']==record['actual_observed_producer_source']==SOURCE and record['original_run_id']==RUN
  assert record['original_HTTP_archive_bytes_claimed'] and not record['archive_or_original_SOURCE_BUILD_native_metadata_rewritten']
  api_raw=api_archive.get(record['original_API_index']) if api_archive else (evidence/record['original_API_index']).read_bytes()
  assert H(api_raw)==record['original_API_index_sha256'];item=next(v for v in json.loads(api_raw)['artifacts'] if v['id']==record['artifact_id'])
  assert item['digest']=='sha256:'+record['sha256'] and item['size_in_bytes']==record['bytes'] and item['workflow_run']['head_sha']==SOURCE and item['workflow_run']['id']==RUN
  for name in archive.names:archive.get(name)
  q=json.loads(archive.get('PORTABLE.json'));assert q['status']=='FRESH_PORTABLE_PROCESS57_SEVEN_FULL35_AND_NATIVE_PUBLIC_QUALIFICATION_PASS_NOT_ADMITTED' and q['actual_source']==SOURCE and q['optimization']==opt and q['old_qualified_full_periods_reexecuted']==0
  assert archive.get('actual-source.txt').decode().strip()==SOURCE
  workflow='.github/workflows/nomacro-external-coefficient57.yml'
  assert archive.get('actual-workflow.yml')==subprocess.check_output(['git','show',SOURCE+':'+workflow],cwd=R)
  snapshot=json.loads(archive.get('source/actual-producer-source-inventory.json'))
  tree=subprocess.check_output(['git','rev-parse',SOURCE+'^{tree}'],cwd=R).decode().strip();assert snapshot['actual_source']==SOURCE and snapshot['actual_tree']==tree
  entries=subprocess.check_output(['git','ls-tree','-r','-z',SOURCE,'--','app','src','tools','tests',workflow],cwd=R).split(b'\0')
  indexed={name.decode():header.decode().split()[2] for entry in entries if entry for header,name in [entry.split(b'\t',1)]};assert indexed.keys()==snapshot['files'].keys()
  source_zip=archive.get('source/actual-producer-source.zip');assert H(source_zip)==snapshot['sha256']
  with zipfile.ZipFile(io.BytesIO(source_zip)) as z:
   assert z.testzip() is None and set(z.namelist())==set(indexed)
   for name,item in snapshot['files'].items():
    raw=z.read(name);assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==indexed[name]==item['indexed_git_blob']
  prepared=archive.get('original-provider/PREPARED.json');prep=json.loads(prepared)
  assert H(prepared)==q['actual_PREPARED_sha256'] and prep['original_model_executions']==prep['active_macro_executions']==0
  for name,digest in prep['provider_files'].items():assert H(archive.get('original-provider/'+name))==digest
  for name,digest in prep['preparation_sources'].items():assert digest==snapshot['files'][name]['actual_working_bytes_sha256']
  assert H(archive.get('inputs/SOURCE.json'))==q['actual_original_input_manifest_sha256']
  result=observe_archive(archive,archive,opt,work,host='Linux')
  result.update(original_artifact_sha256=record['sha256'],original_API_digest_verified=True,all_artifact_member_SHA_and_CRC_checked=True,complete_source_snapshot_indexed_bytes_verified=True,original_workflow_exact=True,original_source_only_provider_model_executions=0,original_AGE_components=components(archive,prepared,opt))
  return result
