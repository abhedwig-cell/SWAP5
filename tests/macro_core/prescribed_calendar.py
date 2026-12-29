"""Selected prescribed calendar against original component recurrence and dates."""
import argparse,datetime,importlib.util,json,re,struct,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha
from crop_mapping import prepare_original_fixed_crop

def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=['O0','O2'],required=True)
 for key in ('initial','oracle','original-case','build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();build=a.build_dir.resolve();out=a.result_dir.resolve()
 build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 initial=json.loads(a.initial.read_text());oracle=json.loads(a.oracle.read_text());assert initial['complete'] and oracle['complete']
 assert oracle['fixed_crop_history']['completed_days']==[65,66,232]
 fixtures=[prepare_original_fixed_crop(a.original_case,out/(name+'.bin'),name+'.crp') for name in ('wintcer1','wintcer2')]
 text=(a.original_case/'swap.swp').read_text();rows=re.findall(r"^\s*(\d{4}-\d{2}-\d{2})\s+(\d{4}-\d{2}-\d{2})\s+'([^']+)'\s+(\d+)\s*$",text,re.M)
 assert [r[2:] for r in rows]==[('wintcer1','1'),('wintcer2','1')]
 dates=[datetime.date.fromisoformat(d).toordinal() for row in rows for d in row[:2]]
 (out/'calendar.bin').write_bytes(struct.pack('<4q',*dates))
 packet=a.initial.parent/'initial-context.bin';assert sha(packet)==initial['payload_sha256'];body=packet.read_bytes();fields={x['name']:x for x in initial['schema']}
 (out/'grid.bin').write_bytes(struct.pack('<q',112)+b''.join(body[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']] for k in ('z','dz')))
 history=a.oracle.parent/'fixed-crop-history.bin';assert sha(history)==oracle['fixed_crop_history']['sha256']
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py');dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
 dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
 probe='tests/macro_core/prescribed_calendar_case.f90';ordered,_=dep.strict_closure(ROOT,[probe],[probe,'tests/macro_core/original_fixed_crop_forcing.f90'])
 flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-I'+str(build),'-J'+str(build)]
 if a.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
 result=dict(scope='Typed read-only prescribed crop calendar: original65/66component recurrence, inclusive harvest dates, bare interval and secondcropLCC. No original hydrological day65/66or full-period claim.',optimization=a.opt,compiler_sha256=sha(FC),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
  original_swp_sha256=sha(a.original_case/'swap.swp'),oracle_sha256=sha(a.oracle),fixtures=fixtures,compile=[],runs={},complete=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 objects=[]
 for i,source in enumerate(ordered):
  snapshot=build/source.name;snapshot.write_bytes(source.read_bytes());obj=build/(str(i)+'.o')
  c=command([FC,*flags,'-c',snapshot,'-o',obj],build,20);result['compile'].append(dict(source=source.relative_to(ROOT).as_posix(),snapshot=str(snapshot),source_sha256=sha(snapshot),command=c));persist();assert c['returncode']==0,c;objects.append(obj)
 exe=build/'calendar.exe';c=command([FC,*flags,*objects,'-o',exe],build,20);result['link']=c;persist();assert c['returncode']==0,c
 c=command([exe,out/'wintcer1.bin',out/'wintcer2.bin',out/'calendar.bin',out/'grid.bin',history,a.original_case/'andelst_meteo',out/'physical-view.bin'],out,20)
 result['runs']['calendar']=c;persist();assert c['returncode']==0,c
 result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')});persist();print(a.opt,'ORIGINAL_PRESCRIBED_CALENDAR_PASS')
if __name__=='__main__':main()
