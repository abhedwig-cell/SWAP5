"""Affected original mean6 cases and selected missing mean/state compositions."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,subprocess
import ria12_active_inputs as original
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()


def materialize(output):
 output=Path(output);output.mkdir();records=[]
 with ExitStack() as stack:
  source=GitArchiveSource(R,original.BASE)
  noheat=Archive(source,'RIA12_CORRECTED_KSAT_INPUTS_V1',stack);assert noheat.record['sha256']==original.NOHEAT_SHA
  thermal=Archive(source,'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack);assert thermal.record['sha256']==original.THERMAL_SHA
  plan=[]
  for case,mean in original.NOHEAT:
   if mean==6:
    for implicit in [0,1]:plan.append(('existing-mean6-requalification','noheat',case,mean,implicit,False,True,noheat,case+'/'))
  for case in original.THERMAL:
   for implicit in [0,1]:
    for heat,vapor in [(True,False),(False,True),(True,True)]:plan.append(('existing-mean6-requalification','thermal',case,6,implicit,heat,vapor,thermal,'observations/implicit-ria12-state20-inputs-v1/'+case+'/'))
  for mean in [1,3,4,5]:
   for family,case,implicit,heat,vapor in [('noheat','water-d1-b6',1,False,True),('noheat','cde-d0-b6',0,False,True),('thermal','water-snow1',1,True,False),('thermal','cde-snow0',0,False,True),('thermal','cde-snow1',1,True,True),('thermal','water-snow0',0,True,True)]:
    archive=noheat if family=='noheat' else thermal;prefix=case+'/' if family=='noheat' else 'observations/implicit-ria12-state20-inputs-v1/'+case+'/'
    plan.append(('new-representative-mean-composition',family,case,mean,implicit,heat,vapor,archive,prefix))
  assert len(plan)==54 and sum(v[0]=='existing-mean6-requalification' for v in plan)==30
  for role,family,original_case,mean,implicit,heat,vapor,archive,prefix in plan:
   case=f'{family}-{original_case}-mean{mean}-i{implicit}-h{int(heat)}-v{int(vapor)}';target=output/case;target.mkdir();files={};edits=[]
   for member in sorted(v for v in archive.names if v.startswith(prefix)):
    name=member[len(prefix):];assert name and '/' not in name
    before=archive.get(member);after=before
    if name=='swap.swp':after,edits=original.transform(before,[('SWKIMPL',str(implicit)),('SWKMEAN',str(mean)),('HeatOn','.TRUE.' if heat else '.FALSE.'),('VaporCond','.TRUE.' if vapor else '.FALSE.')])
    (target/name).write_bytes(after);files[name]=dict(original_member=member,original_sha256=sha(before),actual_sha256=sha(after),changed=before!=after)
   assert sum(v['changed'] for v in files.values())==1
   records.append(dict(case=case,role=role,family=family,original_case=original_case,mean=mean,implicit=implicit,HeatOn=heat,VaporCond=vapor,declared_time_policy='original-adaptive-event-closure-v1' if implicit and original_case=='cde-snow1' else 'original-adaptive-day-seed-v1',accepted_original_archive_sha256=archive.record['sha256'],literal_selector_edits=edits,files=files))
 assert len({v['case'] for v in records})==54
 q=dict(status='54_LITERAL_ORIGINAL_MEAN_LIMIT_INPUTS_BOUND_30_AFFECTED_EXISTING_24_NEW_REPRESENTATIVES_RUNTIME_PENDING',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),accepted_input_source=original.BASE,accepted_original_NoHeat_archive_sha256=original.NOHEAT_SHA,accepted_original_thermal_archive_sha256=original.THERMAL_SHA,original_period='2002-01-01 through2002-02-04 inclusive',records=records,affected_existing_M23_cases=30,new_representative_cases=24,unchanged_M23_mean2_cases_not_selected_for_replay=30,dates_or_other_input_bytes_changed=False,original_default_failures_preserved=True,automatic_fallback=False,runtime_qualification=False,large_cross_product_selected=False)
 (output/'SOURCE.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(materialize(a.output)['status'],flush=True)
