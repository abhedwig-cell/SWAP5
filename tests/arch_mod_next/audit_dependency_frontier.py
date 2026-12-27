"""Conservative file-level USE dependency frontier for a pinned materialized SWAP source tree."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import subprocess

MODULE=re.compile(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)\s*(?:!.*)?$',re.I|re.M)
USE=re.compile(r'^\s*use\b\s*(?:,\s*(intrinsic|non_intrinsic)\s*::\s*|::\s*)?([a-z]\w*)',re.I|re.M)
INTRINSIC={'iso_fortran_env','iso_c_binding','ieee_arithmetic','ieee_exceptions','ieee_features','omp_lib'}
REF='mod_fmr_serialized_reference_backend'
TRACE='mod_fmr_water_flux_trace_contract'
FRONTIER_PATHS=['src/runtime/'+name+'.f90' for name in ['mod_b111_surface_age_trace_bridge','mod_fmr_b111_age_route','mod_fmr_b111_mineral_route','mod_fmr_b111_reactive_n_route','mod_fmr_b111_surface_solute_route']]
TRACE_ONLY=re.compile(r'^\s*use\s+mod_fmr_serialized_reference_backend\s*,\s*only\s*:\s*fmr_water_flux_substep_trace_t\s*(?:!.*)?$',re.I|re.M)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def uses(s):return {name.lower()for sp,name in USE.findall(s)if sp.lower()!='intrinsic' and name.lower()not in INTRINSIC}
def audit(root):
 roots={kind:sorted(p for p in (root/kind).rglob('*')if p.is_file()and p.suffix.lower()=='.f90')for kind in ['src','app']}
 tracked=subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD'],cwd=root,text=True).splitlines()
 for kind,paths in roots.items():
  actual={p.relative_to(root).as_posix()for p in paths};expected={p for p in tracked if p.startswith(kind+'/')and p.lower().endswith('.f90')}
  assert actual==expected,(kind,sorted(expected-actual),sorted(actual-expected))
 source={p.relative_to(root).as_posix():p.read_text(errors='replace')for p in roots['src']}
 app={p.relative_to(root).as_posix():p.read_text(errors='replace')for p in roots['app']}
 providers=collections.defaultdict(list); declared={}; own_uses={p:uses(s)for p,s in source.items()}
 for p,s in source.items():
  declared[p]=sorted({m.lower()for m in MODULE.findall(s)})
  for m in declared[p]:providers[m].append(p)
 ambiguous={m:p for m,p in providers.items()if len(p)>1}
 unique={m:p[0]for m,p in providers.items()if len(p)==1}
 def edges(usetable):return {p:{unique[u]for u in us if u in unique and unique[u]!=p}for p,us in usetable.items()}
 edge=edges(own_uses)
 def reach(p,e):
  seen=set();todo=list(e[p]);
  while todo:
   q=todo.pop()
   if q in seen or q==p:continue
   seen.add(q);todo.extend(e[q]-seen)
  return seen
 incoming=collections.Counter(q for deps in edge.values()for q in deps)
 app_uses={p:uses(s)for p,s in app.items()}; app_edges=edges(app_uses); app_incoming=collections.Counter(q for deps in app_edges.values()for q in deps)
 nodes=[]
 for p in source:
  if not declared[p]:continue
  nodes.append(dict(path=p,modules=declared[p],direct_source_imports=len(edge[p]),direct_src_consumer_files=incoming[p],direct_app_consumer_files=app_incoming[p],transitive_source_dependencies=len(reach(p,edge)),unresolved_imports=sorted(own_uses[p]-set(unique)),lines=len(source[p].splitlines())))
 nodes.sort(key=lambda r:(r['direct_src_consumer_files']+r['direct_app_consumer_files'],r['direct_source_imports']),reverse=True)
 trace_only=[p for p,s in source.items()if len(TRACE_ONLY.findall(s))==1 and sum(1 for _,m in USE.findall(s)if m.lower()==REF)==1]
 hypothetical={p:set(u)for p,u in own_uses.items()}
 for p in trace_only:hypothetical[p].remove(REF);hypothetical[p].add(TRACE)
 h=edges(hypothetical)
 trace_rows=[]
 for p in sorted(trace_only):
  before,after=reach(p,edge),reach(p,h)
  trace_rows.append(dict(path=p,previous_transitive_files=len(before),hypothetical_transitive_files=len(after),removed_transitive_files=len(before-after),added_transitive_files=len(after-before),reference_backend_removed=unique[REF]not in after,previous_unknown_imports=sorted({u for q in before|{p}for u in own_uses[q]if u not in unique}),hypothetical_unknown_imports=sorted({u for q in after|{p}for u in hypothetical[q]if u not in unique})))
 frontier_actual=[dict(path=p,transitive_source_dependencies=len(reach(p,edge)),reference_backend_reachable=unique[REF]in reach(p,edge),direct_imports=sorted(own_uses[p]))for p in FRONTIER_PATHS]
 frontier_union=set(FRONTIER_PATHS).union(*(reach(p,edge)for p in FRONTIER_PATHS))
 hypothetical_union=set(FRONTIER_PATHS).union(*(reach(p,h)for p in FRONTIER_PATHS))
 reference_consumers=sorted(p for p,u in {**own_uses,**app_uses}.items()if REF in u)
 special=[r for r in nodes if any(m in r['modules']for m in [REF,'mod_fmr_production_application_bootstrap','mod_kernel_transactions','mod_crop_soil_n_day','mod_fmr_serialized_multiswap_runtime',TRACE])]
 return dict(head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),src_file_count=len(source),app_file_count=len(app),module_provider_count=len(providers),ambiguous_providers=ambiguous,source_file_dependency_edge_count=sum(map(len,edge.values())),unresolved_imports=sorted({u for us in own_uses.values()for u in us if u not in unique}),top_fan_in=nodes[:20],top_fan_out=sorted(nodes,key=lambda r:r['direct_source_imports'],reverse=True)[:20],named_frontier=special,reference_backend_consumer_count=len(reference_consumers),reference_backend_consumer_paths=reference_consumers,trace_only_frontier=trace_rows,frontier_actual=frontier_actual,frontier_union_source_files=len(frontier_union),hypothetical_union_source_files=len(hypothetical_union),frontier_union_reference_backend=unique[REF]in frontier_union,source_sha256={p:sha(root/p)for p in source})

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();d=audit(a.root.resolve());a.output.write_text(json.dumps(d,indent=2)+'\n');print({k:d[k]for k in ['head','src_file_count','app_file_count','module_provider_count','source_file_dependency_edge_count','reference_backend_consumer_count']});print('Ambiguous',d['ambiguous_providers']);print('Unresolved',d['unresolved_imports']);print('Named frontier',d['named_frontier']);print('Trace-only frontier',d['trace_only_frontier'])
if __name__=='__main__':main()
