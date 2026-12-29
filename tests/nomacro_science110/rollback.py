"""Actual public bundle objects:3-node late refusals/private shape and retry."""
import argparse,json,os,pathlib,re,shutil,struct,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science110.driver_source import render
PUBLIC=['DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt','REFUSAL_PHYSICAL_BEFORE.bin','REFUSAL_PHYSICAL_AFTER.bin','REFUSAL_INPUT_BEFORE.bin','REFUSAL_INPUT_AFTER.bin','UNWRAPPED_ORIGINAL_MUTATED.bin','RETRY_STATE.bin','energy08-trace.txt','energy22-surface.txt','REFUSAL.txt']
from app.soil_energy22.original_project import SOURCE_PATHS
from app.soil_energy110.backend import validate

def main(build,provider,out,table_case=None,interception_law=1):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');a=json.loads((build/'literal/BUILD.json').read_bytes());b=json.loads((build/'selected/BUILD.json').read_bytes());assert a['sources']==b['sources'] and a['compiler_sha256']==b['compiler_sha256'];validate(build/'selected',b['private_B1_rollback']);fc=pathlib.Path(shutil.which('gfortran')).resolve();assert H(fc.read_bytes())==b['compiler_sha256'];opt=b['optimization'];flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];legacy=provider/'build/swap-obj';tt=provider/'build/ttutil-obj'
 r=dict(interception_law=interception_law,status='BEFORE_CURRENT_PUBLIC110_N3_CALLBACK_ROLLBACK',actual_source=actor,actual_public_bundle_sources={k:v['actual_source'] for k,v in [('literal',a),('selected',b)]},actual_public_BUILD_sha256={k:H((build/k/'BUILD.json').read_bytes()) for k in ['literal','selected']},optimization=opt,compiler_sha256=H(fc.read_bytes()),neutral_caller_compiles=0,actual_links=0,thermal_driver_processes=0,production_component_compiles=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',events=[],contexts={})
 def save():(out/'ROLLBACK110.json').write_text(json.dumps(r,indent=2)+'\n')
 def execute(argv,cwd,label,kind,env=None):
  e=dict(argv=list(map(str,argv)),cwd=str(cwd),kind=kind,status='BEFORE_CHILD');r['events'].append(e);r[kind]+=1;save();q=subprocess.run(e['argv'],cwd=cwd,capture_output=True,env=env,timeout=60)
  for field in ['stdout','stderr']:raw=getattr(q,field);p=cwd/(label+'.'+field);p.write_bytes(raw);e[field]=dict(path=p.relative_to(out).as_posix(),bytes=len(raw),sha256=H(raw))
  e.update(returncode=q.returncode,status='CHILD_RETURNED');save()
  if q.returncode:raise RuntimeError(label+': '+q.stdout.decode(errors='replace')[-1000:]+'\n'+q.stderr.decode(errors='replace')[-2400:])
 save()
 try:
  body,inverse=render(allocated_table=table_case is not None,interception_law=interception_law);caller=out/'driver.f90';caller.write_bytes(body);r['driver_inverse']=inverse;save()
  for name,defs,route in [('old',[],'literal'),('private',['-DPRIVATE105'],'selected')]:execute([fc,*flags,'-cpp',*defs,'-I',build/route,'-I',legacy,'-I',tt,'-J',out,'-c',caller,'-o',out/(name+'.o')],out,'caller-'+name,'neutral_caller_compiles')
  original=sorted(legacy.glob('*.o'));nm=fc.with_name('nm.exe' if os.name=='nt' else 'nm');q=subprocess.run([nm,'-A','--defined-only',*map(str,original)],capture_output=True,check=True,timeout=30);(out/'PROVIDER_SYMBOLS110.txt').write_bytes(q.stdout);mains={line.rsplit(':',1)[0] for line in q.stdout.decode(errors='replace').splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1;original=[p for p in original if str(p) not in mains and p.name not in ['temperature.o','meteo.o','MOD_meteo.o']]
  cfg=out/'forcing.dat';cfg.write_text('ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n');env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY22='1',SWAP5_ENERGY17='0',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(cfg),OMP_NUM_THREADS='1',OMP_DYNAMIC='false');labels=['refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership']
  for name,main,route in [('literal-original','old','literal'),('selected-old-caller','old','selected'),('selected-private','private','selected')]:
   folder=out/name;folder.mkdir();bundle=build/route;objects=[bundle/(pathlib.Path(p).stem+'.o') for p in SOURCE_PATHS]+[bundle/'energy22_temperature.o',bundle/'MOD_meteo.o'];thermal=bundle/'private_b1_temperature.o' if route=='selected' else legacy/'temperature.o';exe=folder/('callback.exe' if os.name=='nt' else 'callback');execute([fc,*flags,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature',out/(main+'.o'),thermal,*objects,*original,tt/'libttutil.a','-o',exe],folder,'link','actual_links')
   for label in labels:
    d=folder/label;d.mkdir()
    if table_case:
     raw=(table_case/'swap.swp').read_bytes();(d/'original.swp').write_bytes(raw);assert H((d/'original.swp').read_bytes())==H(raw)
    execute([exe,'checked','1','1',label,'1','original.swp' if table_case else ''],d,'run','thermal_driver_processes',env)
  for label in labels:
   base=out/'literal-original'/label;checks={}
   for name in ['selected-old-caller','selected-private']:
    checks[name]={}
    for file in PUBLIC:raw=(base/file).read_bytes();assert (out/name/label/file).read_bytes()==raw,(label,name,file);checks[name][file]=H(raw)
   d=out/'selected-private'/label;before=(d/'PRIVATE_BEFORE.bin').read_bytes();after=(d/'PRIVATE_AFTER_REFUSAL.bin').read_bytes();direct=(d/'PRIVATE_DIRECT.bin').read_bytes();retry=(d/'PRIVATE_RETRY.bin').read_bytes();assert before==after and direct==retry;header=struct.unpack_from('<13q',before);assert header[3]==header[5]==3 and header[4]==(8 if table_case else -1)
   r['contexts'][label]=dict(public_results_inputs_traces_exact_to_literal=checks,complete_private_snapshot_bytes=len(before),private_header=list(header),dynamic_fAir_count=3,allocated_TSOILTB_count=header[4],original_table_case=str(table_case) if table_case else None,managed_refusal_private_changed_bytes=0,private_direct_retry_exact=True,invalid_header_and_payload_import_controls=2,no_external_restore_between_managed_refusal_and_retry=True);save()
  assert r['neutral_caller_compiles']==2 and r['actual_links']==3 and r['thermal_driver_processes']==9;assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');r.update(status='CURRENT_PUBLIC110_ACTUAL_BUNDLE_N3_PRIVATE_REFUSAL_RESTORE_OLD_CALLER_LITERAL_PRESERVATION_AND_DIRECT_RETRY_PASS',qualified_scope='Manufactured3-node initialized shape, one real accepted warm callback and three real post-B1 refusals; public bundle objects and exact dynamic private payload, not a field period');save();print(json.dumps({k:r[k] for k in ['status','optimization','neutral_caller_compiles','actual_links','thermal_driver_processes']}));return r
 except BaseException as e:r.update(status='CURRENT_PUBLIC110_N3_ORIGINAL_CALLBACK_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION110.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--provider',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--table-case',type=pathlib.Path);p.add_argument('--law',type=int,choices=[1,2],default=1);a=p.parse_args();main(a.build.resolve(),a.provider.resolve(),a.output.resolve(),a.table_case.resolve() if a.table_case else None,a.law)
