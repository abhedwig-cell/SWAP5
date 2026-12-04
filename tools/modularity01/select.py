"""Conservative research test selector; never an admission or proof-inheritance gate."""
import argparse,fnmatch,itertools,json
OWNERS={
 'hydraulics':['src/solver/*','app/hybrid_water/*hydraulic*','app/hybrid_water/*conductivity*','app/hybrid_water/*polish*'],
 'crop':['src/crop/*','src/process/root*','app/hybrid_water/*root*','app/hybrid_water/*crop*'],
 'evaporation':['src/process/*evap*','app/hybrid_water/*evap*'],
 'heat':['src/process/*temperature*','app/hybrid_water/*thermal*','app/hybrid_water/heat*'],
 'snow':['app/hybrid_water/*snow*','src/process/*snow*'],
 'frost':['app/hybrid_water/*frost*','src/process/*frost*'],
 'drainage':['src/process/*drain*','src/drainage/*','app/hybrid_water/*drainage*'],
 'bottom':['app/hybrid_water/*boundary*','app/hybrid_water/*groundwater*','app/hybrid_water/*aquifer*'],
 'pond':['app/hybrid_water/*pond*','app/hybrid_water/*surface*'],
 'tillage':['app/hybrid_water/*tillage*'],
 'transport':['src/process/*solute*','app/hybrid_water/*cde*','app/hybrid_water/*age*','app/hybrid_water/*solute*','app/hybrid_water/*coefficient*'],
 'time':['app/hybrid_water/*time*','src/transaction/*'],
 'restart':['app/hybrid_water/*native*','app/hybrid_water/*checkpoint*','src/kernel/*persistence*'],
}
COMMON=['app/hybrid_water/daily_host.py','app/hybrid_water/daily_coupling.py','app/hybrid_water/experimental_project.py','app/hybrid_water/donor_adapter.f90','src/kernel/mod_kernel_transactions.f90','reference/swap-4.3.1/source-archives/*']
DOCS=['docs/*','integration/nomacro-modularity01/*','tools/modularity01/*']
def select(changed,active):
 unknown_modules=set(active)-set(OWNERS)
 unknown=[];touched=set()
 for path in changed:
  if path.startswith(('/','\\')) or '..' in path.split('/'):unknown.append(path);continue
  if any(fnmatch.fnmatchcase(path,p) for p in COMMON):touched.update(OWNERS);continue
  matches={k for k,patterns in OWNERS.items() if any(fnmatch.fnmatchcase(path,p) for p in patterns)}
  if matches:touched.update(matches)
  elif not any(fnmatch.fnmatchcase(path,p) for p in DOCS):unknown.append(path)
 pairs=list(itertools.combinations(sorted(set(active)),2))
 return dict(status='BLOCK_UNMAPPED_DEPENDENCY' if unknown or unknown_modules else 'REVIEW_SELECTION_ONLY',
  unknown_paths=unknown,unknown_modules=sorted(unknown_modules),
  A_recheck_modules=sorted(touched&set(active)),A_reuse_candidates=sorted(set(active)-touched),
  B_joint_interfaces=[list(v) for v in pairs],
  higher_order_joint_required=len(active)>=3,
  C_representative='tillage35+native-event-rain' if set(active)<=set(['tillage','hydraulics','drainage','pond','time','restart']) else 'Hupsel1096+active-crop-thermal-native' if set(active)<=set(['crop','hydraulics','heat','transport','time','restart']) else 'OWNER_MUST_SELECT_UNCOVERED_REPRESENTATIVE',
  inherited_proof_authorized=False,warning='Candidates require unchanged equations, dependency/input-domain/numerical/state/schema/toolchain contracts and verified immutable evidence. Pairwise never replaces shared-state triple qualification. No production guard is removed.')
def selftest():
 q=select(['app/hybrid_water/active_tillage43.py'],['tillage','hydraulics','drainage'])
 assert q['A_recheck_modules']==['tillage'] and len(q['B_joint_interfaces'])==3 and q['higher_order_joint_required']
 assert not q['inherited_proof_authorized']
 assert select(['src/new_unknown.f90'],['crop'])['status']=='BLOCK_UNMAPPED_DEPENDENCY'
 assert select([],['mystery'])['status']=='BLOCK_UNMAPPED_DEPENDENCY'
 assert len(select(['app/hybrid_water/daily_host.py'],list(OWNERS))['A_recheck_modules'])==len(OWNERS)
 assert select(['../outside'],['crop'])['status']=='BLOCK_UNMAPPED_DEPENDENCY'
 assert select(['docs/example.md'],['crop'])['A_recheck_modules']==[]
 return dict(actual_controls=7,status='PASS',negative_unknown_path_and_module_and_escape=True,shared_state_triples_retained=True,no_admission_permission=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--changed',action='append',default=[]);p.add_argument('--modules',default='tillage,hydraulics,drainage');p.add_argument('--selftest',action='store_true');a=p.parse_args()
 print(json.dumps(selftest() if a.selftest else select(a.changed,a.modules.split(',')),indent=2))
