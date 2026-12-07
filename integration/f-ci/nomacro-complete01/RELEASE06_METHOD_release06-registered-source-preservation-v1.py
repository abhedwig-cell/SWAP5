from pathlib import Path
import hashlib,json,subprocess,sys
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R/'app/hybrid_water'));import daily_host as host
H=lambda b:hashlib.sha256(b).hexdigest();original=subprocess.Popen;blocked=[]
def only_git(cmd,*a,**kw):
 if not isinstance(cmd,(tuple,list)) or Path(str(cmd[0])).stem.lower()!='git':blocked.append(str(cmd));raise AssertionError('Compiler/model forbidden in source preservation')
 return original(cmd,*a,**kw)
subprocess.Popen=only_git;rows=[]
try:
 for name,p in [('grass',host.GRASSGROWTH),('hupsel',host.HUPSEL),('saltfarm',host.SALTFARM)]:
  old=W/f'release06-clean-{name}-O2-v1/bundle';before=json.loads((old/'BUILD.json').read_bytes());out=W/'release06-registered-source-preservation-v1'/name;out.mkdir()
  q=host.build(W/'release06-clean-provider-O2-v1/provider',out,budget_retry=p.solute,runtime_checkpoint=True,kernel_opt='O2',donor_opt='O2',project=p,source_only=True)
  assert q['compiler_executions']==q['model_executions']==0
  for n,pin in before['identity']['donor_generated'].items():assert H((out/n).read_bytes())==pin
  rows.append(dict(project=name,original_BUILD_sha256=H((old/'BUILD.json').read_bytes()),actual_source=q['actual_head'],all_original_generated_source_hashes_exact=True,generated_sources=len(before['identity']['donor_generated']),actual_emission=q))
finally:subprocess.Popen=original
assert not blocked
q=dict(status='THREE_REGISTERED_CANONICAL_PHYSICAL_SOURCE_POSTIMAGES_EXACT_AFTER_INACTIVE_OUTPUT_GUARD_FIX',contexts=rows,compiler_executions=0,model_executions=0,original_qualified_model_periods_reexecuted=0,general_release_qualified=False)
(E/'RELEASE06_REGISTERED_SOURCE_PRESERVATION_V1.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status'])
