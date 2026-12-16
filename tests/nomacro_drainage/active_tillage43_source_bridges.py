"""Literal current-to-original source-only bridges without old producer identity adoption."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from analytical_hydraulic_archives import Archive
from ria12_detailed_weather42_archive_science import ReferencedEvidence
R=Path(__file__).resolve().parents[2];SHA=lambda b:hashlib.sha256(b).hexdigest()

def audit(proof):
 current_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();source_cache={}
 def source_bytes(ref,path):
  key=(ref,path)
  if key not in source_cache:source_cache[key]=subprocess.check_output(['git','show',ref+':'+path],cwd=R)
  return source_cache[key]
 with ExitStack() as stack:
  store=Archive(proof,'TILLAGE43_PUBLIC_TRANSACTIONS_SOURCE_BRIDGES_AND_PREFLIGHT_DISCOVERY_RAW_V1',stack);records=[]
  for family,name,count in [('weather42','TILLAGE43_WEATHER42_SOURCE_BRIDGE_V1.json',12),('aquifer40','TILLAGE43_AQUIFER40_SOURCE_BRIDGE_V1.json',4)]:
   q=json.loads(store.get('custody/'+name));assert len(q['contexts'])==count and q['compiler_executions']==q['model_executions']==0
   old={}
   for item in q['contexts']:
    opt,case=item['optimization'],item['case']
    if family=='weather42':
     if opt not in old:old[opt]=ReferencedEvidence(proof,'RIA12_DETAILED_WEATHER42_WINDOWS_'+opt+'_COHORT_RAW_V1',stack)
     previous=old[opt];prefix='builds/'+case+'/bundle/';root='work/tillage43-weather42-source-bridge-v1/'+case+'-'+opt+'/'
    else:
     stem='AQUIFER_STOCK_PRECISION40_V2_'+('BOX_' if case=='box-release' else '')+'WINDOWS_HOST_RAW_V1'
     if stem not in old:old[stem]=Archive(proof,stem,stack)
     previous=old[stem];prefix='build/'+opt+'/bundle/';root='work/tillage43-aquifer40-source-bridge-v1/'+case+'-'+opt+'/'
    build_raw=previous.get(prefix+'BUILD.json');meta=json.loads(build_raw);b=meta['identity'];emission=item['actual_emission'];assert item['actual_qualified_BUILD_sha256']==SHA(build_raw)
    assert emission['actual_head']==item['current_source'] and emission['compiler_executions']==emission['model_executions']==0 and emission['generated']==b['donor_generated']
    for name,digest in emission['generated'].items():
     raw=store.get(root+name);assert SHA(raw)==digest and raw==previous.get(prefix+name)
    for current,prior in [('donor_flags','donor_flags'),('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert emission[current]==b[prior]
    kernels=[]
    for path,digest in b['kernel_sources']:
     producer=source_bytes(item['current_source'],path);current=source_bytes(current_head,path);working=(R/path).read_bytes()
     assert current==producer,'Changed actual indexed kernel source: '+path
     assert digest in (SHA(producer),SHA(producer.replace(b'\n',b'\r\n'))),'Changed original raw kernel source identity: '+path
     assert working.replace(b'\r\n',b'\n')==current.replace(b'\r\n',b'\n'),'Changed materialized kernel source: '+path
     kernels.append(dict(path=path,actual_original_compiled_source_raw_sha256=digest,actual_producer_Git_blob_sha256=SHA(producer),actual_current_Git_blob_sha256=SHA(current),actual_current_working_raw_sha256=SHA(working),original_raw_identity_rewritten=False))
    records.append(dict(family=family,case=case,optimization=opt,actual_source_only_emitter=item['current_source'],actual_original_BUILD_sha256=SHA(build_raw),literal_generated_sources=len(emission['generated']),actual_compiler_and_provider_dependencies_exact=True,kernel_source_identities=kernels))
  assert len(records)==16
  return dict(status='TWELVE_WEATHER42_AND_FOUR_AQUIFER40_CURRENT_LITERAL_SOURCE_FLAGS_PROVIDER_KERNEL_BRIDGES_INDEPENDENT_PASS',contexts=records,compiler_executions=0,model_executions=0,old_SOURCE_BUILD_or_native_rebound=False)
