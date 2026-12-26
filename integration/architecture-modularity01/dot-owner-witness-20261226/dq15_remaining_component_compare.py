import json,sys
from pathlib import Path
if len(sys.argv)!=4:raise SystemExit('usage: script BASE_JSON CANDIDATE_JSON OUTPUT_JSON')
b=json.loads(Path(sys.argv[1]).read_text());c=json.loads(Path(sys.argv[2]).read_text());res={'scope':'STATIC_REMAINING_ORIGINAL_COMPONENT_INPUTS_NO_COMPILER_NO_NATIVE','baseline':b,'candidate':c,'runners_exact':b['runner_inputs']==c['runner_inputs'],'comparison':{}}
for k in b['lanes']:
 x=b['lanes'][k];y=c['lanes'][k];a={i['path']:i for i in x.get('ordered_inputs',[])};r={i['path']:i for i in y.get('ordered_inputs',[])}
 row={'baseline_status':x['status'],'candidate_status':y['status'],'baseline_input_count':len(a),'candidate_input_count':len(r),'changed':sorted(p for p in set(a)&set(r)if a[p]!=r[p]),'added':sorted(set(r)-set(a)),'removed':sorted(set(a)-set(r)),'same_ordered_input_map':x==y};res['comparison'][k]=row;print(k,row)
res['V8_same_exact_render_refusal']=b['render']==c['render']
Path(sys.argv[3]).write_text(json.dumps(res,indent=2)+'\n')
