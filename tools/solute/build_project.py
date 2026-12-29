#!/usr/bin/env python3
"""Build the ordinary native project bundle; reuse verified current providers."""
import argparse,hashlib,json,os,re,shlex,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def project_providers(roots,reused):
 """Strict closure of the selected application on top of verified physical objects.

 Reused sources already have compiled module interfaces and link objects. New
 providers can live in src or either native application directory. No module is
 compiled twice and an unresolved or ambiguous provider fails before linking.
 """
 mapping={}
 sources=set((ROOT/'src').rglob('*.f90'))|set((ROOT/'app/solute_column').glob('*.f90'))|set((ROOT/'app/solute_project').glob('*.f90'))
 sources|={p for p in reused if p.suffix.lower()=='.f90'}
 for source in sorted(sources):
  for name in re.findall(r'^\s*module\s+(\w+)\s*$',source.read_text(),re.M|re.I):
   key=name.lower()
   if key in mapping:raise ValueError(f'duplicate project module {key}: {source} / {mapping[key]}')
   mapping[key]=source
 ordered=[];seen=set(reused);active=set()
 intrinsic={'iso_fortran_env','iso_c_binding','ieee_arithmetic','ieee_exceptions','omp_lib'}
 def visit(source):
  if source in seen:return
  if source in active:raise ValueError(f'project provider cycle at {source}')
  active.add(source)
  for name in re.findall(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?(\w+)',source.read_text(),re.M|re.I):
   key=name.lower()
   if key in intrinsic:continue
   if key not in mapping:raise ValueError(f'unresolved project module {key} used by {source}')
   provider=mapping[key]
   if provider!=source:visit(provider)
  active.remove(source);seen.add(source);ordered.append(source)
 for root in roots:visit(root)
 return ordered

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--fallow-reader',action='store_true');ap.add_argument('--native-water',action='store_true');ap.add_argument('--output',type=Path,required=True)
 ap.add_argument('--optimization',choices=['O0','O2'],required=True)
 ap.add_argument('--physical-build',type=Path);ap.add_argument('--crop-reader',type=Path);ap.add_argument('--root-reader',type=Path)
 a=ap.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 candidate=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 events=[]
 def run(cmd,cwd,category):
  cmd=list(map(str,cmd));start=time.perf_counter();r=subprocess.run(cmd,cwd=cwd,capture_output=True);i=len(events)
  for stream in ['stdout','stderr']:(out/f'{i:04d}.{stream}').write_bytes(getattr(r,stream))
  events.append(dict(command=cmd,category=category,seconds=time.perf_counter()-start,returncode=r.returncode));save()
  if r.returncode:raise RuntimeError(r.stdout.decode(errors='replace')+r.stderr.decode(errors='replace'))
 def save():(out/'events.json').write_text(json.dumps(events,indent=2)+'\n')
 base=a.physical_build.resolve() if a.physical_build else out/'shared'
 if a.physical_build is None:
  run([sys.executable,ROOT/'tools/solute/build_crop_column.py','--output',base,'--optimization',a.optimization],ROOT,'cold_physical_build')
 physical=json.loads((base/'build-complete.json').read_text())
 assert physical['status']=='BUILT' and physical['provider_count']>1
 assert '-'+a.optimization in physical['flags'] and '-fcheck=all' in physical['flags']
 assert sha(base/'swap5_solute_column')==physical['executable_sha256']
 assert all(sha(ROOT/p)==h for p,h in physical['input_sha256'].items())
 assert all(sha(base/p)==h for p,h in physical['generated_input_sha256'].items())
 crop_driver=ROOT/'app/solute_crop/main.f90'
 reused={Path(e['command'][-3]).resolve():Path(e['command'][-1]).resolve()
         for e in physical['events'] if e['category']=='compile' and Path(e['command'][-3]).resolve()!=crop_driver}
 objects=list(reused.values())
 assert len(objects)==physical['provider_count']-1
 artifacts={str(p):sha(p)for p in objects+[base/'libttutil.a']+list(base.glob('*.mod'))}
 flags=[f for f in physical['flags']if not f.startswith('-J')]+['-I'+str(base)]
 fc=physical['compiler_command'];assert subprocess.check_output(fc+['--version'],text=True).splitlines()[0]==physical['compiler']
 common=[ROOT/'tools/solute/build_project.py',ROOT/'integration/audits/evidence/SWAP431_B111_AUTHORITY.tar.gz.b64',ROOT/'integration/audits/evidence/SWAP431_TTUTIL_AUTHORITY.zip.b64']
 def native(name,sources,marker):
  folder=out/name;folder.mkdir();exe=folder/('swap5_'+name)
  run(fc+flags+['-J'+str(folder),*sources,base/'libttutil.a','-o',exe],folder,'native_compile_link')
  meta=dict(status='BUILT',candidate=candidate,compiler_command=fc,compiler=physical['compiler'],flags=flags+['-J'+str(folder)],
    input_sha256={str(p.relative_to(ROOT)):sha(p)for p in sources+common},generated_input_sha256={},
    application_providers=len(sources),original_input_providers=153,executable_sha256=sha(exe),
    source_build=physical,reused_archive_sha256=artifacts[str(base/'libttutil.a')],marker=marker)
  (folder/'build-complete.json').write_text(json.dumps(meta,indent=2)+'\n');return exe
 project_reader=native('read_project',[ROOT/'src/crop/mod_crop_rotation_calendar.f90',ROOT/'app/solute_crop/read_swp_project.f90'],'SWP_NATIVE_PROJECT_PREPARED')
 crop=a.crop_reader.resolve()if a.crop_reader else native('read_crop',[ROOT/p for p in [
  'src/crop/mod_crop_fixed_phenology.f90','src/crop/mod_crop_rotation_calendar.f90','src/crop/mod_wofost_rate_table.f90',
  'src/crop/mod_crop_et_canopy_view_provider.f90','src/crop/mod_crop_root_depth_dvs.f90','src/process/mod_reference_et_demand_process.f90',
  'app/solute_crop/read_swp_crop.f90']],'SWP_NATIVE_SIMPLE_CROP_PREPARED')
 root=a.root_reader.resolve()if a.root_reader else native('read_root',[ROOT/'app/solute_crop/read_swp_root.f90'],'SWP_NATIVE_ROOT_IMPORTED')
 for exe in [crop,root]:
  meta=json.loads((exe.parent/'build-complete.json').read_text());assert meta['status']=='BUILT' and sha(exe)==meta['executable_sha256']
  assert all(sha(ROOT/p)==h for p,h in meta['input_sha256'].items())
 column=out/'column';column.mkdir();exe=column/'swap5_solute_project';driver=ROOT/('app/solute_project/main_water.f90'if a.native_water else'app/solute_project/main.f90')
 heat_reader=ROOT/'app/solute_column/read_swp_heat.f90'
 extra=[ROOT/p for p in ['app/solute_column/read_swp_macro_geometry.f90','app/solute_column/read_swp_macro_initial.f90','app/solute_column/read_swp_macro_configuration.f90','app/solute_column/macro_water_restart.f90']]if a.native_water else[]
 additions=project_providers([*extra,heat_reader,driver],reused)
 project_objects=[]
 project_flags=flags+['-J'+str(column),'-I'+str(column)]
 for index,source in enumerate(additions):
  obj=column/f'project-{index:04d}.o'
  # The existing original-germination adapter uses GNU's RENAME intrinsic.
  # Preserve its established compiler behavior (the dedicated Hupsel builder
  # does not use -std=f2008) without weakening flags for other providers.
  # A separate portable publication-owner migration needs actual restart tests.
  selected_flags=project_flags+(['-fall-intrinsics'] if source==ROOT/'app/solute_project/hupsel_germination.f90' else [])
  run(fc+selected_flags+['-c',source,'-o',obj],column,'project_provider_compile')
  project_objects.append(obj)
 publication=ROOT/'app/support/restart_publish.c'
 if publication not in reused and any(any(symbol in s.read_text() for symbol in ('swap5_restart_publish','swap5_generation_publish')) for s in additions):
  cc=subprocess.check_output(fc+['-print-prog-name=gcc'],text=True).strip()
  obj=column/'restart_publish.o'
  run([cc,'-'+a.optimization,'-std=c11','-c',publication,'-o',obj],column,'project_publication_compile')
  additions.append(publication);project_objects.append(obj)
 run(fc+project_flags+[*project_objects,*objects,base/'libttutil.a','-o',exe],column,'project_compile_link')
 if a.native_water:
  if len(fc)!=1:raise ValueError('native source reader requires a compiler executable wrapper')
  macro_build=out/'read_macro'
  run([sys.executable,ROOT/'tools/solute/build_macro_geometry_reader.py','--initial-state','--fc',fc[0],
    '--input-build',base,'--optimization',a.optimization,'--output',macro_build],ROOT,'native_macro_reader')
 inputs={p:h for p,h in physical['input_sha256'].items()if p!='app/solute_crop/main.f90'}
 inputs.update({str(p.relative_to(ROOT)):sha(p)for p in [*additions,*common]})
 meta=dict(status='BUILT',candidate=candidate,compiler_command=fc,compiler=physical['compiler'],flags=flags+['-J'+str(column)],
  provider_count=len(objects)+len(project_objects),reused_provider_objects=len(objects),new_project_providers=[str(p.relative_to(ROOT))for p in additions],input_sha256=inputs,generated_input_sha256={},
  source_build=physical,reused_artifact_sha256=artifacts,executable_sha256=sha(exe),events=events)
 assert all(sha(ROOT/p)==h for p,h in inputs.items())and all(sha(Path(p))==h for p,h in artifacts.items())
 (column/'build-complete.json').write_text(json.dumps(meta,indent=2)+'\n')
 bundle=dict(schema=1,status='BUILT',optimization=a.optimization,project_reader=str(project_reader),crop_reader=str(crop),root_reader=str(root),exe=str(exe),
  executable_sha256={str(p):sha(p)for p in [project_reader,crop,root,exe]},physical_build=physical)
 if a.native_water:
  bundle['native_water']=True;bundle['macro_reader']=str(macro_build/'swap5_read_macro_initial')
  bundle['executable_sha256'][bundle['macro_reader']]=sha(Path(bundle['macro_reader']))
 if a.fallow_reader:
  bundle['fallow_reader']=str(native('read_fallow',[ROOT/'src/process/mod_pmdirect_swetr0_process.f90',ROOT/'app/solute_project/read_fallow_project.f90'],'ORIGINAL_PM_FALLOW_PREFIX_PREPARED'))
  bundle['executable_sha256'][bundle['fallow_reader']]=sha(Path(bundle['fallow_reader']))
 (out/'bundle.json').write_text(json.dumps(bundle,indent=2)+'\n');print(json.dumps(dict(status='BUILT',reused_providers=len(objects))))
if __name__=='__main__':main()
