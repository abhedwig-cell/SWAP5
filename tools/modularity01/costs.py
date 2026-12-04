"""Read measured timings from three exact retained campaign archives."""
from contextlib import ExitStack
from pathlib import Path
import gc,json,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
PIN='33000391f7a654756ba63d07b06fd9730536bb08'
stems=['HYDRAULIC24_WINDOWS_O0_FULL54_RAW_V1','TILLAGE54_WINDOWS_CONSTANT_PULSED_ROOT_NATIVE_PUBLIC_RAW_V3','COEFFICIENT56_WINDOWS_FULL35_NATIVE_CONSTITUTIVE_PUBLIC_FAILURES_AND_PRESERVATION_RAW_V4']
reports=[]
class ObjectSource(GitArchiveSource):
 def git(self,*args):
  if args[0]=='show':return super().git('cat-file','blob',args[1])
  return super().git(*args)
for stem in stems:
 with ExitStack() as stack:
  a=Archive(ObjectSource(R,PIN),stem,stack);rows=[]
  # Retain exact result objects and hierarchical paths. Do NOT sum nested timings.
  def collect(value,path):
   if isinstance(value,dict):
    for k,v in value.items():
     if isinstance(v,(int,float)) and not isinstance(v,bool) and any(t in k.lower() for t in ('seconds','elapsed','duration')):
      rows.append(dict(field=path+'/'+k,value=v))
     elif isinstance(v,(dict,list)):collect(v,path+'/'+k)
   elif isinstance(value,list):
    for i,v in enumerate(value):collect(v,path+'/'+str(i))
  members=[n for n in a.names if n.endswith('/RESULT.json') or n.endswith('_SUMMARY_V1.json')]
  selected=[]
  for name in members:
   if len(selected)>=8:break
   raw=a.get(name)
   try:q=json.loads(raw)
   except ValueError:continue
   previous=len(rows);collect(q,name)
   if len(rows)>previous:selected.append(dict(member=name,sha256=__import__('hashlib').sha256(raw).hexdigest(),result=q))
  reports.append(dict(archive=stem,pin=PIN,manifest_sha256=a.manifest_sha256,archive_bytes=a.record['bytes'],selected_result_members=selected,timings=rows,selection='First eight timing-bearing RESULT/summary members in immutable manifest order; not whole-campaign totals'))
  print(stem,len(selected),len(rows),flush=True)
 del a;gc.collect()
out=R/'integration/nomacro-modularity01/COST_EVIDENCE.json';out.write_text(json.dumps(dict(records=reports,implementation_labour_time='NOT_RECORDED',warning='Nested compile/model/cold/total times overlap; timestamps are wall intervals, never engineer labour.'),indent=2)+'\n')
