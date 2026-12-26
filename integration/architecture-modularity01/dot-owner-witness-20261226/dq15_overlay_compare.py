import json,pathlib,hashlib,sys
if len(sys.argv)!=8:raise SystemExit('usage: script BASE_REPO CANDIDATE_REPO BASE_RENDER_DIR CANDIDATE_RENDER_DIR BASE_JSON CANDIDATE_JSON OUTPUT_JSON')
brepo,crepo,bout,cout,bjson,cjson,dest=map(pathlib.Path,sys.argv[1:]);b=json.loads(bjson.read_text());c=json.loads(cjson.read_text())
assert all(x['status']=='RENDERED_STATIC_ONLY' for x in b['stages']+c['stages']) and len(b['stages'])==len(c['stages'])==7
checks=[]
for x,y in zip(b['stages'],c['stages']):
 a=x['source_map'];r=y['source_map'];assert set(a)==set(r)
 checks.append({'stage':x['stage'],'shadow_paths':len(a),'changed_original':[k for k in a if a[k]['original_sha256']!=r[k]['original_sha256']],'changed_rendered':[k for k in a if a[k]['rendered_sha256']!=r[k]['rendered_sha256']]})
report={'scope':'STATIC_PRIVATE_RESEARCH_RENDER_ONLY_NO_COMPILER_NO_NATIVE_NO_ADMISSION','both_rendered_all_stages':True,'same_materialized_research_builder_inputs':b['input_blobs']==c['input_blobs'],'stages':checks,'baseline':b,'candidate':c}
paths={'border':['src/solver/mod_reference_linear_solver.f90','src/solver/mod_reference_bordered_solver.f90','tests/dataqual15/joint_entry_bordered_driver.f90'],'rate':['src/runtime/mod_macropore_continuation_state.f90','src/process/macropore/mod_ppa_wu05a6_sorptivity_rate.f90','src/process/macropore/mod_ppa_wu05a6_unsat_absorption_rate.f90','src/process/macropore/mod_ppa_wu05a6_sorptivity_history.f90','tests/dataqual15/joint_entry_rate_driver.f90']}
paths['perched']=paths['rate'][:-1]+['tests/dataqual15/joint_contact_rate_driver.f90'];paths['ordinary']=paths['perched'];paths['bottom']=paths['rate'][:-1]+['tests/dataqual15/joint_bottom_contact_driver.f90'];paths['saturation']=['src/process/macropore/mod_ppa_wu05a6_saturated_exchange_rate.f90','tests/dataqual15/joint_saturation_contact_driver.f90']
for label,repo,out in (('baseline',brepo,bout/'V7'),('candidate',crepo,cout/'V7')):
 shadow=report[label]['stages'][-1]['source_map'];report[label]['effective_original_component_inputs']={}
 for case,ps in paths.items():
  rows=[]
  for p in ps:
   f=out/p if p in shadow else repo/p;assert f.is_file()
   rows.append({'path':p,'source':'rendered' if p in shadow else 'direct','sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
  report[label]['effective_original_component_inputs'][case]=rows
report['component_comparison']={}
for case in paths:
 a=report['baseline']['effective_original_component_inputs'][case];b=report['candidate']['effective_original_component_inputs'][case]
 diff=[x['path'] for x,y in zip(a,b) if x!=y]
 report['component_comparison'][case]={'paths':len(a),'changed_effective':diff};print(case,diff)
dest.write_text(json.dumps(report,indent=2)+'\n')
