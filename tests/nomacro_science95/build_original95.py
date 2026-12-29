"""Fresh full original63/TTUTIL build; never execute a model here."""
import argparse,hashlib,io,json,os,shutil,subprocess,sys,time,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tools.vq import b0_source_runner as b0
H=lambda b:hashlib.sha256(b).hexdigest()
def build(source_cache,input_cache,out,opt):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 c=json.loads((R/'tests/nomacro_science95/PROSPECTIVE_ORIGINAL_WATER_HEAT95_V1.json').read_bytes());source=source_cache/'source';files={p.name:p.read_bytes() for p in source.iterdir() if p.is_file()};manifest=''.join(f'{H(v)}  {len(v):8d}  SWAP/{k}\n' for k,v in sorted(files.items())).encode()
 assert len(files)==63 and H(manifest)==c['source63_manifest_sha256'] and set(files)==set(b0.SWAP_ORDER)
 tt=(input_cache/'TTUTIL.ZIP').read_bytes();assert H(tt)==c['TTUTIL_zip_sha256'];assert out.is_dir() and not any(out.iterdir())
 root=out/'source-input';folder=root/'tools/SWAP/source';folder.mkdir(parents=True)
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
  for name,body in sorted(files.items()):z.writestr('SWAP/'+name,body)
 (folder/'SWAP.ZIP').write_bytes(buf.getvalue());(folder/'TTUTIL.ZIP').write_bytes(tt)
 fc=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffp-contract=off','-fcheck=all'];events=[]
 r=dict(stage='BEFORE_ORIGINAL95_FULL_SOURCE_COMPILE',actual_source=head,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=subprocess.check_output([str(fc),'--version'],text=True),effective_optimization=opt,extra_flags=flags,original63_manifest_sha256=H(manifest),original63={k:H(v) for k,v in files.items()},TTUTIL_sha256=H(tt),source_helper_sha256=H((R/'tools/vq/b0_source_runner.py').read_bytes()),observer_sha256=H((R/'tests/nomacro_science95/original_heat_observer95.f90').read_bytes()),events=events,actual_compiles=0,actual_links=0,actual_archive_calls=0,actual_model_processes=0,compiler_identity_queries=1,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(out/'BUILD95.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(cmd,cwd):
  start=time.monotonic();q=subprocess.run(list(map(str,cmd)),cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60);label=f'command{len(events):03d}';(out/(label+'.stdout')).write_text(q.stdout);events.append(dict(argv=list(map(str,cmd)),cwd=str(cwd),returncode=q.returncode,seconds=time.monotonic()-start,stdout=label+'.stdout'));r['actual_compiles']+=int('-c' in cmd);r['actual_links']+=int('-o' in cmd and '-c' not in cmd);r['actual_archive_calls']+=int(Path(cmd[0]).stem=='ar');persist();return q
 persist();original_run=b0.run;b0.run=command
 try:plain,logs=b0.build_gfortran(root,out/'build',extra_flags=tuple(flags))
 except Exception as e:r.update(stage='ORIGINAL95_BUILD_REFUSED_NO_MODELS',error_type=type(e).__name__,error=str(e));persist();raise
 finally:b0.run=original_run
 if not plain.exists():plain=Path(str(plain)+'.exe')
 assert plain.is_file();selected=out/'build/swap-selected';assert {p.name:H(p.read_bytes()) for p in selected.iterdir()}=={k:H(b0.select_dec_branches(v.decode('cp1252')).encode('cp1252')) for k,v in files.items()}
 observer=out/'observer95.f90';observer.write_bytes((R/'tests/nomacro_science95/original_heat_observer95.f90').read_bytes());obj=out/'observer95.o';swap=out/'build/swap-obj';ttobj=out/'build/ttutil-obj';temperature_before=H((swap/'temperature.o').read_bytes())
 q=command([str(fc),*flags,'-ffree-line-length-none','-I',str(swap),'-I',str(ttobj),'-c',str(observer),'-o',str(obj)],out);assert q.returncode==0,q.stdout[-3000:]
 wrapped=out/'original95-observed.exe';q=command([str(fc),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(wrapped),*[str(p) for p in sorted(swap.glob('*.o'))],str(obj),str(ttobj/'libttutil.a')],out);assert q.returncode==0,q.stdout[-3000:]
 assert H((swap/'temperature.o').read_bytes())==temperature_before and head==subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 r.update(stage='FRESH_ORIGINAL95_FULL_BUILD_COMPLETE_NO_MODEL_EXECUTED',plain_executable=str(plain),plain_executable_sha256=H(plain.read_bytes()),observed_executable=str(wrapped),observed_executable_sha256=H(wrapped.read_bytes()),literal_original_temperature_object_sha256=temperature_before,selected_source={p.name:H(p.read_bytes()) for p in selected.iterdir()},compiled_objects={p.relative_to(out).as_posix():H(p.read_bytes()) for p in out.rglob('*.o')},modules={p.relative_to(out).as_posix():H(p.read_bytes()) for p in out.rglob('*.mod')});persist();print(json.dumps({k:r[k] for k in ['stage','actual_source','actual_compiles','actual_links','actual_archive_calls','actual_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source-cache',type=Path,required=True);p.add_argument('--input-cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.source_cache,a.input_cache,a.output,a.opt)
