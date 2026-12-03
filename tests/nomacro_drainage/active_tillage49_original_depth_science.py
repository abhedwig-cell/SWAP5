"""Compare current geometry with genuine original initialization/density bytes."""
from contextlib import ExitStack
from pathlib import Path,PureWindowsPath
import hashlib,json,subprocess,sys
from optional_selector33_archives import Archive
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
from active_tillage43 import table
from active_tillage49_depths import depths
H=lambda b:hashlib.sha256(b).hexdigest()
INSTALLED='7af4d6ffd6afde21c8dcb4bec4ff4e942be36464'

def audit(proof):
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 assert not git('diff','--name-only',INSTALLED,'HEAD','--','app','src','tools','reference')
 records=[];density=0
 with ExitStack() as stack:
  first=Archive(proof,'TILLAGE49_REAL_ORIGINAL_INTERIOR_DEPTH_COMPONENT_DISCOVERY_RAW_V1',stack)
  edge=Archive(proof,'TILLAGE49_ORIGINAL_ZERO_FIRST_COMPARTMENT_AND_REVISED_READER_DRAFT_RAW_V1',stack)
  witness=Archive(proof,'TILLAGE49_INSTALLED_ORIGINAL_READER_AND_CLOSED_WINDOWS_FROST_COPIES_CUSTODY_RAW_V1',stack)
  installed=json.loads(witness.get('TILLAGE49_ACTUAL_INSTALLED_READER_ORIGINAL_ARCHIVES_V1.json'))
  assert installed['actual_installed_source']==INSTALLED and len(installed['original_contexts'])==10 and len(installed['prior_input_forms'])==21
  assert installed['model_executions']==installed['compiler_executions']==0 and not installed['old_SOURCE_BUILD_or_native_rebound']
  p=json.loads(first.get('evidence/tillage49-original-depth-discovery-v1/RESULT_V2.json'))
  original=json.loads(first.get('evidence/tillage49-original-depth-discovery-v1/RESULT.json'))
  e=json.loads(edge.get('evidence/tillage49-original-zero-and-first-compartment-v1/RESULT.json'))
  for context in p['contexts']+e['contexts']:
   opt,role=context['optimization'],context['role'];store=edge if role in ('zero_individual_event','maximum_first_compartment') else first
   prefix='work/tillage49-original-depth-discovery-'+opt+'-v1/'+role+'/'
   for name,digest in context['input_inventory'].items():assert H(store.get(prefix+name))==digest
   body=store.get(prefix+'swap.swp').decode('cp1252');events=table(body,'DATE_TILLAGE')
   expected=context.get('expected_original_admission',context.get('original_initialization_accepted'));error=None;mapping=None
   try:mapping=depths(table(body,'ISUBLAY'),events)
   except ValueError as exc:error=str(exc)
   assert expected==(error is None),(opt,role,error)
   checks=0
   if expected:
    if store is edge:stdout=edge.get('evidence/tillage49-original-zero-and-first-compartment-v1/'+context['stdout'])
    else:
     commands=original['commands'] if opt=='O0' else p['commands']
     command=next(v for v in commands if v['role']=='original_initialization_and_direct_density_update' and PureWindowsPath(v['cwd']).name==role)
     stdout=first.get('evidence/tillage49-original-depth-discovery-v1/'+command['stdout'])
    lines=[v.split() for v in stdout.decode().splitlines()];init=next(v for v in lines if v and v[0]=='DEPTH49_INITIALIZED')
    assert (int(init[1]),int(init[2]),float(init[4]))==(mapping['maximum_horizon'],mapping['maximum_compartment'],mapping['maximum_depth'])
    observed=[v for v in lines if v and v[0]=='DEPTH49_GRID'];assert len(observed)==len(mapping['cells'])
    for row,(_,bottom,horizon) in zip(observed,mapping['cells']):assert int(row[2])==horizon and float(row[3])==-bottom
    event=-1
    for row in lines:
     if not row:continue
     if row[0]=='DEPTH49_EVENT':event=int(row[1])-1
     elif row[0]=='DEPTH49_DENSITY':
      horizon=int(row[1]);before,target,after=map(float,row[2:]);intensity=float(events[event]['I_TILLAGE'])
      wanted=before-intensity*(before-target) if horizon<=mapping['event_horizons'][event] else before
      assert abs(after-wanted)<1e-12;checks+=1
    assert checks==35;density+=checks
   else:assert b'Bottom of soil horizon does not coincide with tillage depth(s)' in store.get(prefix+'swap.err')
   actual=next(v for v in installed['original_contexts'] if v['optimization']==opt and v['role']==role)
   assert actual['actual_installed_reader_admission']==actual['actual_original_admission']==expected and actual['original_density_checks']==checks
   records.append(dict(optimization=opt,role=role,original_admission=expected,current_geometry_admission=error is None,density_checks=checks))
  assert len(records)==10 and density==210
  prior=Archive(proof,'TILLAGE47_WINDOWS_O2_HOST_COHORT_RAW_V1',stack)
  for item in installed['prior_input_forms']:
   assert item['actual_M48_and_installed49_admissions_exact']
   for name,digest in item['actual_original_input_inventory'].items():assert H(prior.get('work/tillage47-inputs-v1/'+item['case']+'/'+name))==digest
  for store in (first,edge,witness):
   for name in store.names:store.get(name)
 return dict(status='TEN_REAL_ORIGINAL_INITIALIZATIONS_210_DENSITIES_CURRENT_GEOMETRY_AND_UNCHANGED_INSTALLED21_READER_FORMS_PASS',contexts=records,original_density_observations=density,prior_literal_input_forms=21,actual_original_installed_reader_source=INSTALLED,current_complete_program_dependency_bridge_exact=True,old_frozen_owner_executed=False,model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
