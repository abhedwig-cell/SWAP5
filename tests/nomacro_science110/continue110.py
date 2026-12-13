"""Resume exact Ubuntu partial bytes; never replay completed native profiles."""
import argparse,io,json,os,pathlib,subprocess,sys,traceback,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science110 import native_reuse
from tests.nomacro_science110.build import build
from tests.nomacro_science110.application import main as application,native
from tests.nomacro_science110.rollback import main as rollback
from tests.nomacro_science110.bare_rollback import main as bare_rollback
from tests.nomacro_science110.bare_application import main as bare_application
from tests.nomacro_science110.ledger import audit
from tests.nomacro_science105.public_build import build as bare_build

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads((R/'tests/nomacro_science110/SELECT_CONTINUATION110.json').read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science110/SELECT_CONTINUATION110.json']
 for tree in ['app','src','reference']:assert git('rev-parse',actor+':'+tree)==git('rev-parse',s['original_native_source']+':'+tree)
 values=blobs(actor,s['source_sha256'])
 for p,sha in s['source_sha256'].items():assert H(values[p])==sha and (R/p).read_bytes().replace(b'\r\n',b'\n')==values[p].replace(b'\r\n',b'\n'),p
 return actor,s

def materialize(pin,out):
 out.mkdir();parts=blobs(pin['data'],[p['path'] for p in pin['parts']]);bodies=[]
 for row in pin['parts']:
  b=parts[row['path']];assert H(b)==row['sha256'] and len(b)==row['bytes'];bodies.append(b)
 raw=b''.join(bodies);assert H(raw)==pin['sha256'] and len(raw)==pin['bytes'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 rows={}
 for info in z.infolist():
  if info.is_dir():continue
  relative=pathlib.PurePosixPath(info.filename);assert not relative.is_absolute() and '..' not in relative.parts and (info.external_attr>>16)&0o170000!=0o120000
  p=out/pathlib.Path(relative);assert p.resolve().is_relative_to(out.resolve());p.parent.mkdir(parents=True,exist_ok=True);b=z.read(info);p.write_bytes(b);rows[info.filename]=dict(bytes=len(b),sha256=H(b))
 original=json.loads((out/'NATIVE110.json').read_bytes());assert original['actual_source']==pin['original_source'] and original['status']=='NATIVE110_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED'
 return original,rows

def closed(root,name,source):
 folder=root/'O0'/name;old=json.loads((folder/'public/CURRENT110.json').read_bytes());assert old['actual_execution_source']==source and old['status']=='CURRENT_PUBLIC110_LITERAL_PRESERVATION_FULL_DECLARED_PREFIX_ENERGY_LIQUID_DIAGNOSTIC_AND_OWN_NATIVE_COLD_PASS';proof={}
 for kind in ['full','cold']:
  for path in ['energy08-trace.txt','energy22-surface.txt','energy22-original-input.txt']:
   a=(folder/'public/literal'/kind/'original'/path).read_bytes();b=(folder/'public/selected'/kind/'original'/path).read_bytes();assert a==b
  book=audit(folder/'public/selected'/kind/'original');assert book==old['routes']['selected']['books'][kind]
  literal=native(folder/'public/literal'/kind,3,old['routes']['literal']['binding']);selected=native(folder/'public/selected'/kind,3,old['routes']['selected']['binding']);assert literal==selected;proof[kind]=book
 for route in ['literal','selected']:assert native(folder/'public'/route/'full',3,old['routes'][route]['binding'])==native(folder/'public'/route/'cold',3,old['routes'][route]['binding'])
 return dict(original_producer=source,original_report_sha256=H((folder/'public/CURRENT110.json').read_bytes()),books=proof,old_compiles_or_models_reexecuted=0)

def main(out,preflight=False):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();report=dict(status='BEFORE_UBUNTU110_CONTINUATION_SOURCE_CHECK',actual_source=actor,inherited={},current={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical110_admitted=False,excluded_pair_actual_selections=0)
 def save():(out/'CONTINUE110.json').write_text(json.dumps(report,indent=2)+'\n')
 save()
 try:
  actor,s=scope();report.update(status='UBUNTU110_CONTINUATION_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS',original_partial_custody=s['original_ubuntu_partial']);save()
  if preflight:print(report['status']);return
  assert os.name!='nt','Only Ubuntu continuation selected; Windows proof is already complete'
  cache=out.parent/'science110-accepted-partial-cache';original,rows=materialize(s['original_ubuntu_partial'],cache);report['original_snapshot_member_hashes']=rows;save();assert set(original['contexts']['O0'])=={'Braden','Gash'} and 'O2' not in original['contexts']
  provider=cache/'accepted-native104-cache/provider';sys.path.insert(0,str(R/'app/hybrid_water'));import user_prepare
  user_prepare.validate(provider);reader=native_reuse.original_reader();assert reader.custody==original['actual_provider_parent_custody']['custody']
  for opt in ['O0','O2']:
   parent=cache/('accepted-native104-cache/parent-'+opt);meta=json.loads((parent/'BUILD.json').read_bytes());user_prepare.validate_build(provider,meta['identity'])
   for name,pin in meta['identity']['kernel_sources']:assert H((R/name).read_bytes())==pin
   for name,pin in meta['binding']['inputs'].items():assert H((cache/'inputs/bare/case'/name).read_bytes())==pin
   native_reuse.restore_executable(parent/'day_kernel',original['actual_provider_parent_custody']['files']['parent-'+opt+'/day_kernel']['sha256'])
  for name in ['Braden','Gash']:report['inherited']['O0/'+name]=closed(cache,name,s['original_native_source']);save()
  bare=cache/'O0/bare/build';meta=json.loads((bare/'energy/BUILD.json').read_bytes());native_reuse.restore_executable(bare/'energy/day_kernel',meta['kernel_sha256']);native_reuse.restore_executable(bare/'energy/energy08-donor',meta['donor_sha256'])
  rb=json.loads((cache/'O0/bare/rollback/ROLLBACK110.json').read_bytes());assert rb['status']=='CURRENT_PUBLIC110_ACTUAL_BUNDLE_N3_PRIVATE_REFUSAL_RESTORE_OLD_CALLER_LITERAL_PRESERVATION_AND_DIRECT_RETRY_PASS';report['inherited']['O0/bare/rollback']=dict(original_producer=rb['actual_source'],report_sha256=H((cache/'O0/bare/rollback/ROLLBACK110.json').read_bytes()));save()
  public=out/'O0-bare-public';public.mkdir();q=bare_application(bare/'energy',cache/'inputs/bare/case',cache/'inputs/bare/energy16.dat',public,literal_reader=reader,literal_prefix='O0/observation/',literal_custody=reader.custody);report['current']['O0/bare']=dict(status=q['status'],old_compiles_or_driver_processes_reexecuted=0);save()
  root=out/'O2';root.mkdir()
  for law,name in [(1,'Braden'),(2,'Gash')]:
   folder=root/name;folder.mkdir();bundle=folder/'build';bundle.mkdir();case=cache/'inputs'/name/'case';forcing=cache/'inputs'/name/'energy22.dat';build(provider,bundle,'O2',case,forcing);small=folder/'rollback';small.mkdir();rb=rollback(bundle,provider,small,case,law);public=folder/'public';public.mkdir();q=application(bundle,case,forcing,public);report['current']['O2/'+name]=dict(public_status=q['status'],rollback_status=rb['status']);save()
  folder=root/'bare';folder.mkdir();bundle=folder/'build';bundle.mkdir();case=cache/'inputs/bare/case';forcing=cache/'inputs/bare/energy16.dat';bare_build(cache/'accepted-native104-cache/parent-O2',provider,bundle,'O2',case);small=folder/'rollback';small.mkdir();rb=bare_rollback(bundle,provider,small,cache/'accepted-native104-cache/literal-O2',case);public=folder/'public';public.mkdir();q=bare_application(bundle/'energy',case,forcing,public,literal_reader=reader,literal_prefix='O2/observation/',literal_custody=reader.custody);report['current']['O2/bare']=dict(public_status=q['status'],rollback_status=rb['status']);save()
  assert scope()[0]==actor;report.update(status='UBUNTU110_EXACT_ORIGINAL_O0_REUSE_AND_CURRENT_REMAINDER_DECLARED_ENERGY_PRIVATE_AND_NATIVE_COLD_PASS',previously_passed_model_periods_reexecuted=0,original_private_or_model_bytes_rewritten=False);save();print(report['status'])
 except BaseException as e:report.update(status='UBUNTU110_CONTINUATION_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_CONTINUATION_EXCEPTION110.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
