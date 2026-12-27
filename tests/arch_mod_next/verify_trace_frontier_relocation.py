"""Verify the measured source frontier and actual independent receipt-consumer native evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
BASE='bc6708b3a99f271bff1737d67f1b6e662720bd5b'
PRIOR='b892c8252f7c869ddb07b5d47fcea2c424ea2fa8'
CAND='c00e9b0c89b430b88bdd0b029ea507fbc6a55751'
REF='src/runtime/mod_fmr_serialized_reference_backend.f90'
TRACE='src/runtime/mod_fmr_water_flux_trace_contract.f90'
CHANGED={'src/runtime/'+name+'.f90' for name in ['mod_b111_surface_age_trace_bridge','mod_fmr_b111_age_route','mod_fmr_b111_mineral_route','mod_fmr_b111_reactive_n_route','mod_fmr_b111_surface_solute_route']}
DRIVERS=[('frontier_age_bridge','test_surface_age_trace_bridge'),('frontier_age_route','test_surface_age_route_trial'),('test_trace_frontier_receipts','test_trace_frontier_receipts')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args();d=args.root.resolve()
 bg=d/'SWAP5_DEPENDENCY_FRONTIER_BASELINE.json';cg=d/'SWAP5_DEPENDENCY_FRONTIER_CANDIDATE.json';b,c=read(bg),read(cg)
 assert b['head']==BASE and c['head']==CAND and b['src_file_count']==c['src_file_count']==606 and b['app_file_count']==c['app_file_count']==123
 assert b['module_provider_count']==c['module_provider_count']==599 and not b['ambiguous_providers']and not c['ambiguous_providers']
 assert b['source_file_dependency_edge_count']==c['source_file_dependency_edge_count']==2416
 assert b['reference_backend_consumer_count']==100 and c['reference_backend_consumer_count']==95
 assert b['frontier_union_source_files']==199 and c['frontier_union_source_files']==b['hypothetical_union_source_files']==45
 assert b['frontier_union_reference_backend']and not c['frontier_union_reference_backend']
 assert set(b['source_sha256'])==set(c['source_sha256']) and {x for x in b['source_sha256']if b['source_sha256'][x]!=c['source_sha256'][x]}==CHANGED
 rows={x['path']:x for x in b['trace_only_frontier']};actual={x['path']:x for x in c['frontier_actual']};assert set(rows)==set(actual)==CHANGED
 assert sum(x['removed_transitive_files']for x in rows.values())==802 and all(not x['hypothetical_unknown_imports']and x['reference_backend_removed']for x in rows.values())
 for name,x in actual.items():assert x['transitive_source_dependencies']==rows[name]['hypothetical_transitive_files'] and not x['reference_backend_reachable']
 refusal=d/'frontier-independent-baseline-refusal.log';assert 'ValueError: unresolved provider mod_grid in ' in refusal.read_text()and 'src/adapter/mod_reference_richards_legacy_binding.f90' in refusal.read_text()
 f=d/'frontier-independent-final';r=read(f/'REPORT.json');assert r['status']=='TRACE_FRONTIER_INDEPENDENT_NATIVE_PASS' and r['source_head']==CAND and '14.2.0' in r['compiler']
 assert r['provider_count']==45 and REF not in r['sources'] and TRACE in r['sources'] and all('/legacy/'not in p for p in r['sources'])
 assert all(c['source_sha256'][p]==h for p,h in r['sources'].items())
 baseline={};candidate={}
 for opt in ['O0','O2']:
  old=d/('zone-macro-'+opt);previous=read(old/'REPORT.json');assert previous['source_head']==PRIOR and previous['status']=='ALL_PASS'
  assert all(b['source_sha256'].get(p,h)==h for p,h in previous['source_sha256'].items())
  run=r['runs'][opt];assert len([e for e in run['events']if e['label'].startswith('compile:')])==45 and all(e['returncode']==0 for e in run['events'])
  for oldname,newname in DRIVERS:
   x=old/('ADDITIONAL_frontier_baseline_'+oldname+'.json');a=read(x);assert a['source_head']==BASE and a['link']['returncode']==0 and a['run']['returncode']==0
   assert a['source_dependencies_rechecked']==previous['source_sha256'] and a['object_dependencies_rechecked']==previous['object_sha256']
   assert all(b['source_sha256'][q['path']]==q['source_sha256']and q['command']['returncode']==0 for q in a['additional_compiles'])
   assert a['driver_source_sha256']==r['driver_hashes'][newname+'.f90']
   p=f/opt/(newname+'.stdout');q=f/opt/(newname+'.stderr')
   assert p.read_bytes()==a['run']['stdout'].encode() and q.read_bytes()==a['run']['stderr'].encode(),(opt,newname)
   assert p.read_bytes()==(f/'O0'/(newname+'.stdout')).read_bytes()and q.read_bytes()==(f/'O0'/(newname+'.stderr')).read_bytes()
   assert run['drivers'][newname+'.f90']['stdout_sha256']==sha(p)and run['drivers'][newname+'.f90']['stderr_sha256']==sha(q)
   baseline[opt+'-'+newname]={'report_sha256':sha(x),'reused_objects':a['compiled_modules_reused'],'additional_compiles':len(a['additional_compiles'])}
   candidate[opt+'-'+newname]={'stdout_sha256':sha(p),'stderr_sha256':sha(q)}
 numbers={}
 for line in (f/'O0/test_trace_frontier_receipts.stdout').read_text().splitlines()[:-1]:
  label,*encoded=line.split();numbers[label]=[struct.unpack('>d',bytes.fromhex(x))[0]for x in encoded]
 assert numbers['MINERAL_CARRIER']==[.002,.001,.33] and abs(numbers['MINERAL_MASS'][-1])<1e-12 and abs(numbers['REACTIVE_MASS'][-1])<1e-12
 assert numbers['SURFACE_SOLUTE_MASS'][0]==.0125 and abs(numbers['SURFACE_SOLUTE_MASS'][2])<1e-12
 out={'status':'BOUNDED_RECEIPT_FRONTIER_EXACT','baseline':BASE,'baseline_native_source':PRIOR,'candidate':CAND,
      'baseline_graph_sha256':sha(bg),'candidate_graph_sha256':sha(cg),'baseline_consumer_union_source_files':199,'candidate_consumer_union_source_files':45,
      'summed_per_consumer_exposures_removed':802,'global_source_edges_before_after':[2416,2416],'reference_consumer_files_before_after':[100,95],
      'per_consumer_delta':rows,'baseline_standalone_resolver_refusal_sha256':sha(refusal),'baseline_native':baseline,'candidate_native':candidate,
      'candidate_independent_report_sha256':sha(f/'REPORT.json'),'actual_science_values':numbers,'scope_note':'Exact source-only type import retargeting. Original no-legacy resolver refusal is dependency acquisition only, not a model failure; original linked tests all pass. Candidate 45-provider independent actual test. No broader historical owner admission.'}
 args.output.write_text(json.dumps(out,indent=2)+'\n');print(out['status'])
if __name__=='__main__':main()
