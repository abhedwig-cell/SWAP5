"""Link genuine original root/integral consumers without revalidating old identity.

accepted-files is an independently retained archive/source/compiled-object map,
not a permission to manufacture new hashes for an old bundle. No model run is
inherited. The observer stops after its process-only alternatives.
"""
import argparse,hashlib,json,os,shutil,subprocess,time,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for key in ('provider','bundle','case','output','accepted-files'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--projected',action='store_true');p.add_argument('--day',type=int,default=150)
 p.add_argument('--native-seed',type=Path,required=True,help='independently accepted native ZIP, or explicitly authorized representation-only v2 seed')
 a=p.parse_args();a.output=a.output.resolve();a.output.mkdir()
 accepted=json.loads(a.accepted_files.read_text());bindings=accepted['files']
 def authenticate(path):
  path=path.resolve();key=str(path)
  assert key in bindings,('Missing independent accepted binding',key)
  assert H(path)==bindings[key],('Accepted input changed',key)
  return path
 authenticate(a.bundle/'BUILD.json');meta=json.loads((a.bundle/'BUILD.json').read_text());identity=meta['identity']
 authenticate(a.native_seed)
 if a.projected:
  transformation=a.native_seed.with_suffix('.TRANSFORM16.json');authenticate(transformation)
  proof=json.loads(transformation.read_text())
  assert proof['role']=='MANUFACTURED_TEST_ONLY_LOSSLESS_ROOT_REPRESENTATION_SEED_NOT_PUBLIC_RESTART'
  assert proof['output_sha256']==H(a.native_seed)
  assert proof['new_BUILD_sha256']==H(a.bundle/'BUILD.json')
  assert proof['BUILD_or_input_identity_rewritten']is False and proof['public_restart_admission']is False
  assert proof['checkpoint_json_literal']is True and proof['all_other_zip_members_literal']is True
  lineage=accepted['representation_seed_lineage']
  authenticate(Path(lineage['old_bindings']));authenticate(Path(lineage['old_probe']))
  assert proof['old_bindings_sha256']==H(lineage['old_bindings'])
  assert proof['old_probe_sha256']==H(lineage['old_probe'])
 for name,digest in meta['inputs'].items():
  assert H(a.case/name)==digest,('Actual case differs from accepted original input',name)
 compiler=Path(shutil.which('gfortran'));assert H(compiler)==identity['compiler_sha256']
 originals=sorted((a.provider/'build/swap-obj').glob('*.o'))
 replacements={p.name:p for p in a.bundle.glob('*.o')}
 objects=[replacements.get(p.name,p)for p in originals]
 objects +=[p for name,p in replacements.items()if name not in{x.name for x in originals}]
 for path in objects:authenticate(path)
 library=authenticate(a.provider/'build/ttutil-obj/libttutil.a')
 for name,digest in identity['donor_generated'].items():assert H(a.bundle/name)==digest
 module_providers={}
 for directory in (a.provider/'build/ttutil-obj',a.provider/'build/swap-obj',a.bundle):
  for module in directory.glob('*.mod'):module_providers[module.name]=module
 for name,module in module_providers.items():authenticate(module);shutil.copyfile(module,a.output/name)
 report=dict(status='RUNNING',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),accepted_manifest_sha256=H(a.accepted_files),authority=accepted.get('authority'),BUILD_sha256=H(a.bundle/'BUILD.json'),objects={str(p):H(p)for p in objects},modules={name:dict(path=str(p),sha256=H(p))for name,p in module_providers.items()},events=[],scope='Actual original root/integral processes on evolved original Grass state. Manufactured drought alternatives; no new whole-model physical/profile admission.')
 def save():(a.output/'PROBE16.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(label,argv,cwd,stdin=None,native=False,expected=None):
  start=time.monotonic();limit=20 if native else 60;censored=False
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,input=stdin,capture_output=True,timeout=limit)
  except subprocess.TimeoutExpired as e:q=subprocess.CompletedProcess(argv,124,e.stdout or b'',e.stderr or b'');censored=True
  (a.output/(label+'.stdout')).write_bytes(q.stdout);(a.output/(label+'.stderr')).write_bytes(q.stderr)
  report['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,censored=censored,seconds=time.monotonic()-start,limit_seconds=limit));save()
  assert not censored and q.returncode==((100 if native else 0)if expected is None else expected),label
 flags=[str(compiler),*identity['donor_flags'],'-I'+str(a.output),'-J'+str(a.output)]
 if a.projected:flags+=['-DSHARED_SLICE16']
 save()
 observer=R/'integration/architecture-modularity01/shared_slice16_probe.f90'
 run('observer',[*flags,'-c',observer,'-o',a.output/'observer.o'],a.output)
 source=(a.bundle/'swap_main.f90').read_text(encoding='cp1252')
 anchor='use hybrid_day_window, only: return_at_day_end';assert source.count(anchor)==1
 source=source.replace(anchor,'use shared_slice16_probe,only:observe16,seed_gate16\n'+anchor)
 anchor='   tend_in = 0.0d0\n   if (iCaller == 0) call swap(iCaller, iTask, tstart_in, tend_in)';assert source.count(anchor)==1
 source=source.replace(anchor,anchor+'\n   call seed_gate16()\n   call observe16()')
 main=a.output/'swap_main.f90';main.write_text(source,encoding='cp1252')
 run('main',[*flags,'-c',main,'-o',a.output/'swap_main.o'],a.output)
 rss_source=R/'integration/architecture-modularity01/compact_rss14.c'
 ccompiler=compiler.with_name('gcc'+compiler.suffix)
 run('rss',[ccompiler,'-O2','-c',rss_source,'-o',a.output/'rss.o'],a.output)
 report['rss_support']=dict(source_sha256=H(rss_source),compiler_sha256=H(ccompiler),object_sha256=H(a.output/'rss.o'))
 objects=[a.output/'swap_main.o'if p.name=='swap_main.o'else p for p in objects]
 exe=a.output/('shared_slice16.exe'if os.name=='nt'else'shared_slice16')
 response=a.output/'link.rsp';response.write_text('\n'.join('"'+str(v).replace('\\','/')+'"'for v in [*objects,a.output/'observer.o',a.output/'rss.o',library,*(['-lpsapi']if os.name=='nt'else[]),'-o',exe]))
 run('link',[compiler,'@'+str(response)],a.output)
 seed=a.output/'seed';seed.mkdir()
 with zipfile.ZipFile(a.native_seed)as z:
  for name in ('result.end','macro.bin'):(seed/name).write_bytes(z.read(name))
 raw=(seed/'macro.bin').read_bytes();magic=b'S5PVT016'if a.projected else b'S5PVT014'
 assert raw.count(magic)==1 and raw.endswith(b'S5PVEND1'),'unambiguous retained private owner segment required'
 private=raw[raw.index(magic):]
 sys.path.insert(0,str(R/'app/hybrid_water'))
 from daily_host import prepare_column,ColumnStart
 from experimental_project import load
 work=a.output/'run';prepare_column(a.case,work,ColumnStart(day=a.day,origin=seed),True,True,load(a.case,original_output=True))
 (work/'seed-private16.bin').write_bytes(private)
 report['seed']=dict(path=str(a.native_seed),sha256=H(a.native_seed),private_sha256=hashlib.sha256(private).hexdigest(),phase='test-only explicit private_apply after native task1 staging; no TimeControl/Meteo or warm prefix; stop after observer',public_restart_admission=False);save()
 run('native',[exe],work,stdin=b'',native=True)
 text=(a.output/'native.stdout').read_text(errors='replace')
 assert 'SHARED_SLICE16_REAL_ROOT_HISTORY_ROLLBACK_CONSUMERS_PASS'in text
 cold_source=R/'integration/architecture-modularity01/shared_slice16_probe_cold.f90'
 run('cold-compile',[*flags,'-c',cold_source,'-o',a.output/'cold.o'],a.output)
 cold=a.output/('cold16.exe'if os.name=='nt'else'cold16')
 response=a.output/'cold-link.rsp';response.write_text('\n'.join('"'+str(v).replace('\\','/')+'"'for v in [*[p for p in objects if p.name!='swap_main.o'],a.output/'cold.o',library,'-o',cold]))
 run('cold-link',[compiler,'@'+str(response)],a.output)
 run('cold-native',[cold,work/'root-owner16.bin'],work,native=True,expected=0)
 report.update(status='ACTUAL_ROOT_PROCESS_HISTORY_AND_INTEGRAL_CONSUMERS_PASS',observations=[line.strip()for line in text.splitlines()if'SHARED_SLICE16'in line],executable_sha256=H(exe));save();print(report['status'])
if __name__=='__main__':main()
