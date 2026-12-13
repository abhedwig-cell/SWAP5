"""Original four-native finite-canopy prefix books, without models or compilers."""
import argparse,io,json,pathlib,struct,sys,traceback,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H,blobs
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_science106.ledger import accepted,render,audit,CONTROLS,D

def main(out):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 prospect=json.loads((R/'tests/nomacro_science106/PROSPECTIVE_PREFIX106_V1.json').read_bytes());pin=prospect['original_energy24'];body,inverse=render();original,periods,endpoint=accepted()
 r=dict(status='BEFORE_ORIGINAL_NATIVE_PREFIX106_READ',actual_reader_source=actor,original_scientific_source=pin['actual_scientific_source'],original_raw_custody=pin,accepted_period_endpoint=endpoint,observer_inverse=inverse,contexts={},controls={},original_profile_current_runtime_qualified=False,private_E24_B1_rollback_qualified=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_executions=0,compiler_executions=0,unchanged_native_periods_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
 def save():(out/'PREFIX106.json').write_text(json.dumps(r,indent=2)+'\n')
 save();(out/'PREFIX_OBSERVER106.py').write_bytes(body);(out/'ACCEPTED_PERIOD_OBSERVER_FUNCTION.py').write_bytes(original)
 try:
  raw=git('cat-file','blob',pin['data']+':'+pin['path']);assert H(raw)==pin['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;m=json.loads(z.read('MANIFEST.json'))
  assert m['actual_science']==pin['actual_scientific_source'] and m['scientific_run']==pin['original_run']
  expected={q['artifact_id']:q for q in periods['reports']};assert set(expected)==set(pin['original_HTTPs']);source_cache={};context_failures=[];control_failures=[];members=0
  for aid in pin['original_HTTPs']:
   logical='audit/'+str(aid)+'.zip';row=m['files'][logical];http=z.read(logical);assert len(http)==row['bytes'] and H(http)==row['sha256'];a=zipfile.ZipFile(io.BytesIO(http));assert a.testzip() is None
   # Independently read every original regular member and its complete hash.
   index={}
   for info in a.infolist():
    if info.is_dir():continue
    b=a.read(info);index[info.filename]=dict(bytes=len(b),sha256=H(b));members+=1
   (out/(str(aid)+'-ORIGINAL_MEMBERS106.json')).write_text(json.dumps(index,indent=2)+'\n')
   result=json.loads(a.read('RESULT.json'));build=json.loads(a.read('native/energy/BUILD.json'));source=json.loads(a.read('SOURCE.json'));native=json.loads(a.read('native/NATIVE_RESULT.json'))
   assert result['actual_source']==source['actual_head']==build['actual_source']==native['actual_binary_source']==pin['actual_scientific_source']
   assert build['optimization']==result['optimization']==expected[aid]['optimization'];compiler=build['compiler_sha256'];assert compiler==result['compiler_sha256']
   paths=tuple(sorted({**build['sources'],**build['runtime_sources']}))
   if paths not in source_cache:source_cache[paths]=blobs(pin['actual_scientific_source'],paths)
   for path,sha in {**build['sources'],**build['runtime_sources']}.items():
    b=source_cache[paths][path];lf=b.replace(b'\r\n',b'\n');assert sha in {H(b),H(lf),H(lf.replace(b'\n',b'\r\n'))},('Unbound actual original source',path)
   host=expected[aid]['host'];opt=expected[aid]['optimization'];suffix='.exe' if host=='Windows' else ''
   for key,name in [('donor_sha256','energy24-donor'),('kernel_sha256','day_kernel')]:assert H(a.read('native/energy/'+name+suffix))==build[key]
   binding=json.loads(a.read('native/full/BINDING.json'));roles=json.loads(a.read('native/INPUT_ROLES.json'));assert roles['excluded_pair_actual_selections']==0
   for name,sha in binding['inputs'].items():assert H(a.read('native/case/'+name))==sha
   def endpoint_files(kind,day):
    with zipfile.ZipFile(io.BytesIO(a.read('native/'+kind+'/accepted-column-1-day-'+str(day)+'.zip'))) as c:
     assert c.testzip() is None;meta=json.loads(c.read('checkpoint.json'));files={n:c.read(n) for n in ['result.end','macro.bin']};assert meta['binding']==binding and meta['receipt']['committed'] and meta['receipt']['day']==day and meta['files']=={n:H(b) for n,b in files.items()};return files
   assert endpoint_files('full',3)==endpoint_files('cold',3)
   fork=endpoint_files('full',2);assert fork['macro.bin'][:8]==b'S5FW2401';cold_temperature=struct.unpack('=d',fork['macro.bin'][-8:])[0];cold_wet=list(map(float,a.read('native/cold/original/energy24-surface.txt').decode().splitlines()[3].split()));assert cold_wet[8]==cold_temperature==native['restored_temperature'] and native['positive_original_canopy_stock_cm']>0
   for kind in ['full','cold']:
    name=host+'-'+opt+'-'+kind;path=LogicalPath(a.read,'native/'+kind+'/original');r['controls'][name]={};save();print('Reading '+name,flush=True)
    try:
     book=audit(path,keep=True);prefix=book['prefix106'];before={k:v for k,v in book.items() if k!='prefix106'};assert before==expected[aid][kind],('Changed accepted original full-period endpoint book',name)
     (out/(name+'-BOOK106.json')).write_text(json.dumps(book,indent=2)+'\n')
     r['contexts'][name]=dict(status=prefix['status'],artifact_id=aid,original_HTTP_sha256=H(http),original_profile_host=host,optimization=opt,compiler_sha256=compiler,actual_original_source=pin['actual_scientific_source'],old_period_endpoint_result_exact=before,maximum_absolute_prefix_residual_J_cm2=prefix['maximum_absolute_prefix_residual_J_cm2'],maximum_absolute_local_residual_J_cm2=prefix['maximum_absolute_local_residual_J_cm2'],prefix_count=prefix['prefix_count'],global_liquid_diagnostic=prefix['global_liquid_diagnostic'],own_complete_native_cold_exact=True,original_restored_canopy_temperature=cold_temperature if kind=='cold' else None,actual_original_compiled_and_runtime_source_files=len(paths),current_runtime_qualified=False)
    except BaseException as e:
     r['contexts'][name]=dict(status='ORIGINAL_FIXED_ORIGIN_PREFIX106_ENERGY_REFUSAL_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));context_failures.append(name);(out/(name+'-ORIGINAL_EXCEPTION.txt')).write_text(traceback.format_exc());save();continue
    for control in CONTROLS:
     try:audit(path,control)
     except AssertionError as e:
      reason=e.args[0] if e.args else str(e)
      if control=='prefix-drift':assert isinstance(reason,tuple) and reason[:2]==('prefix106','prefix-drift') and D(reason[-1])<=D('1e-9'),('Cumulative drift did not remain locally valid',name,reason)
      r['controls'][name][control]=dict(status='INTERPRETATION_REFUSED',exception='AssertionError',reason=reason,model_or_raw_trace_changed=False)
     else:r['controls'][name][control]=dict(status='NOT_DISCRIMINATING_IN_THIS_ORIGINAL_CONTEXT');control_failures.append((name,control))
     save()
    save()
  r.update(original_regular_HTTP_members_independently_read_and_hashed=members,energy_context_failures=context_failures,control_non_discriminating_contexts=control_failures,independent_reader_controls=sum(len(v) for v in r['controls'].values()),strict_global_liquid_diagnostic_qualified_contexts=[k for k,v in r['contexts'].items() if v.get('global_liquid_diagnostic',{}).get('qualified') is True],strict_global_liquid_diagnostic_unqualified_contexts=[k for k,v in r['contexts'].items() if v.get('global_liquid_diagnostic',{}).get('qualified') is False])
  assert len(r['contexts'])==8
  r['status']='ORIGINAL_FOUR_NATIVE_PREFIX106_FULL_DECLARED_FINITE_CANOPY_ENERGY_AND_CONTROL_READ_PASS' if not context_failures and not control_failures else 'ORIGINAL_PREFIX106_READ_FAILURE_OR_NONDISCRIMINATING_CONTROL_PRESERVED_NOT_QUALIFIED';save()
  assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');print(json.dumps({k:v for k,v in r.items() if k not in ['contexts','controls','observer_inverse']}));return r
 except BaseException as e:
  r.update(status='ORIGINAL_PREFIX106_READER_EXCEPTION_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_READER_EXCEPTION.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.output.resolve())
