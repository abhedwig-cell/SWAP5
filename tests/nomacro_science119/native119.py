"""One current coupled driver per host/optimization; exact retained old products."""
import argparse,io,json,os,shutil,traceback,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,blobs,RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science119.run import run
R=Path(__file__).resolve().parents[2]
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads((R/'tests/nomacro_science119/SELECT_NATIVE119.json').read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
 assert [r.split()[1] for r in git('cat-file','commit',actor).decode().splitlines() if r.startswith('parent ')]==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science119/SELECT_NATIVE119.json']
 def tree(ref):return {p:v for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
 old,now=tree(s['baseline']),tree(actor);assert all(now.get(p)==v for p,v in old.items())
 changed=git('diff','--name-only',s['baseline'],actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science119/','integration/nomacro-science119/')) or p in ['src/process/mod_soil_tissue_energy119.f90','.github/workflows/nomacro-science119.yml'] for p in changed)
 for p,b in blobs(actor,sorted(s['source_sha256'])).items():assert H(b)==s['source_sha256'][p] and (R/p).read_bytes().replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n')
 local=RetainedArchive(s['local119']);assert local.manifest['positive_controls']==20 and local.manifest['refusal_controls']==28 and local.manifest['late_refusals_after_actual_soil']==18
 return actor,s
def prepare_native(cache):
 host='Windows' if os.name=='nt' else 'Ubuntu';pins=json.loads(git('show','dbbfe8b696502173d14b0ee0f746b1da3172c6b9:integration/nomacro-science118/CURRENT_CUSTODY_V1.json'));pin=pins['native118'];a=RetainedArchive(pin);custody=a.manifest['independent_native_read']['original_custody']
 picked=[r for r in custody['original_HTTPs'] if ('windows' in r['name'])==(host=='Windows')];assert len(picked)==1;row=picked[0];logical='original-http/'+str(row['artifact'])+'.zip';body=a.read(logical);assert H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 previous=json.loads(z.read('NATIVE118.json'));assert previous['host']==host and previous['actual_source']==custody['actual_source'];binding=previous['reused_input_binding'];compiler=Path(shutil.which('gfortran')).resolve();compiler_sha=H(compiler.read_bytes());assert compiler_sha==binding['compiler']['sha256']
 oldpin=binding['materialized']['O0/mod_dry_canopy_energy19.o']['pin'];oldlogical='original-http/'+str(oldpin['original_artifact_id'])+'.zip';oldbody=Archive(oldpin).read(oldlogical);assert H(oldbody)==oldpin['original_HTTP_sha256'];oldzip=zipfile.ZipFile(io.BytesIO(oldbody));assert oldzip.testzip() is None
 seen=set();ars={};rows={}
 def equal(ref,path):
  if os.environ.get('GITHUB_ACTIONS')=='true' and ref not in seen:git('fetch','--no-tags','--filter=blob:none','origin',ref);seen.add(ref)
  assert git('show',ref+':'+path)==git('show','HEAD:'+path),(ref,path)
 def put(opt,n,b,p,logical,member,origin):
  (cache/opt/n).write_bytes(b);rows[opt+'/'+n]=dict(pin=p,archive_logical=logical,member=member,bytes=len(b),sha256=H(b),origin=origin)
 paths={'mod_linear_mixture_sensible_storage':'src/process/mod_linear_mixture_sensible_storage.f90','mod_reference_linear_solver':'src/solver/mod_reference_linear_solver.f90','mod_soil_energy08':'src/process/mod_soil_energy08.f90','mod_bare_surface_energy15':'src/process/mod_bare_surface_energy15.f90','mod_pmdirect_swetr0_process':'src/process/mod_pmdirect_swetr0_process.f90','mod_soil_canopy_energy20':'src/process/mod_soil_canopy_energy20.f90','mod_dry_canopy_energy19':'src/process/mod_dry_canopy_energy19.f90'}
 for opt in ['O0','O2']:
  (cache/opt).mkdir();build=json.loads(oldzip.read(opt+'/build/selected/BUILD.json'));assert build['compiler_sha256']==compiler_sha and build['optimization']==opt
  for name,path in paths.items():
   equal(build['actual_source'],path)
   for ext in ['.o','.mod']:
    n=name+ext;member=opt+'/build/selected/'+n;b=oldzip.read(member)
    assert H(b)==build['reused_objects_and_modules'][n]
    put(opt,n,b,oldpin,oldlogical,member,dict(actual_source=build['actual_source'],source_path=path,source_sha256=H(git('show','HEAD:'+path)),original_BUILD=build))
  for ext in ['.o','.mod']:
   n='mod_finite_canopy_tissue117'+ext;old=binding['materialized'][opt+'/'+n];key=old['pin']['data']
   if key not in ars:ars[key]=RetainedArchive(old['pin'])
   oldraw=ars[key].read(old['archive_logical']);assert H(oldraw)==old['original_HTTP_sha256'];oldz=zipfile.ZipFile(io.BytesIO(oldraw));assert oldz.testzip() is None;b=oldz.read(old['member']);assert H(b)==old['sha256'];equal(old['actual_source'],'src/process/mod_finite_canopy_tissue117.f90');put(opt,n,b,old['pin'],old['archive_logical'],old['member'],old)
  execution=json.loads(z.read('work/science118-local-private-state-fixed-raw-v1/EXECUTION_'+opt+'118.json'));assert execution['compiler']['sha256']==compiler_sha and execution['actual_source']==previous['actual_source'];equal(execution['actual_source'],'src/process/mod_finite_tissue_state118.f90')
  for ext in ['.o','.mod']:
   n='mod_finite_tissue_state118'+ext;member='work/science118-state-'+opt+'-v1/'+n;put(opt,n,z.read(member),pin,logical,member,dict(actual_source=execution['actual_source'],generation_event=execution['events'][0],compiler_sha256=compiler_sha))
 q=dict(status='EXACT_ORIGINAL_NATIVE112_AND117_118_PRODUCTS_RECOVERED_NO_PHYSICS_COMPILE',host=host,actual_source=git('rev-parse','HEAD').decode().strip(),compiler=dict(path=str(compiler),sha256=compiler_sha),materialized=rows,compiler_executions=0,model_executions=0)
 (cache/'PREPARED119.json').write_text(json.dumps(q,indent=2)+'\n');return q
def main(out,preflight=False):
 assert out.is_dir() and not list(out.iterdir());actor,s=scope();q=dict(status='NATIVE119_SOURCE_PREFLIGHT_PASS_NO_MODEL_OR_COMPILER',actual_source=actor,baseline=s['baseline'],local119=s['local119'],unchanged_physics_compiles=0,old_original_periods_reexecuted=0,whole_SWAP_energy_qualified=False,joint_native_publication_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'NATIVE119.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 if preflight:print(q['status']);return q
 try:
  work=out/'work';work.mkdir();cache=work/'science119-retained-soil-tissue-inputs-v1';cache.mkdir();q['reused_input_binding']=prepare_native(cache);save();reports={}
  for opt in ['O0','O2']:
   root=work/('science119-coupled-'+opt+'-v1');root.mkdir();reports[opt]=run(root,cache,opt)
  q.update(status='NATIVE119_ACTUAL_COUPLED_SOIL_SKIN_TISSUE_AND_FULL_EXTERNAL_ENERGY_PASS',host=q['reused_input_binding']['host'],reports=reports,positive_controls=20,refusal_controls=28,late_refusals_after_actual_soil=18,new_production_unit_compiles=2,neutral_caller_compiles=2,links=2)
  assert scope()[0]==actor;save();print(q['status']);return q
 except BaseException:q.update(status='NATIVE119_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=traceback.format_exc());save();raise
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
