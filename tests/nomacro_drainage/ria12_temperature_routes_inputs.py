"""Original constant/analytical RIA compositions with literal selector inverses."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,subprocess
import ria12_active_inputs as original
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()


def transform(raw,values):
 after=raw;edits=[]
 for key,value in values:
  matches=list(re.finditer(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',after));assert len(matches)==1,key
  m=matches[0];before=m[1];token=value.encode()
  if key in ['HeatOn','VaporCond']:assert before.upper() in [b'.FALSE.',b'FALSE',b'.F.',b'F']
  elif key=='SWKIMPL':assert before in [b'0',b'1']
  elif key=='SWKMEAN':assert before==b'1'
  else:assert key=='SWCALT' and before==b'2'
  if before==token:continue
  after=after[:m.start(1)]+token+after[m.end(1):]
  edits.append(dict(key=key,offset=m.start(1),before_hex=before.hex(),after_hex=token.hex()))
 inverse=after
 for edit in reversed(edits):
  at=edit['offset'];old=bytes.fromhex(edit['before_hex']);new=bytes.fromhex(edit['after_hex']);assert inverse[at:at+len(new)]==new
  inverse=inverse[:at]+old+inverse[at+len(new):]
 assert inverse==raw
 return after,edits


def materialize(output):
 output=Path(output);output.mkdir();records=[]
 with ExitStack() as stack:
  source=GitArchiveSource(R,original.BASE)
  noheat=Archive(source,'RIA12_CORRECTED_KSAT_INPUTS_V1',stack);assert noheat.record['sha256']==original.NOHEAT_SHA
  thermal=Archive(source,'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack);assert thermal.record['sha256']==original.THERMAL_SHA
  plan=[]
  for case in ['water-d1-b6','cde-d0-b6']:
   for mean in [2,6]:
    for implicit in [0,1]:
     for heat,vapor in [(True,False),(True,True)]:plan.append(('constant',case,mean,implicit,heat,vapor,noheat,case+'/'))
  for case in original.THERMAL:
   for implicit in [0,1]:
    for heat,vapor in [(True,False),(False,True),(True,True)]:plan.append(('analytical',case,2 if implicit==0 else 6,implicit,heat,vapor,thermal,'observations/implicit-ria12-state20-inputs-v1/'+case+'/'))
  assert len(plan)==40
  for family,original_case,mean,implicit,heat,vapor,archive,prefix in plan:
   case=f'{family}-{original_case}-mean{mean}-i{implicit}-h{int(heat)}-v{int(vapor)}';target=output/case;target.mkdir();files={};edits=[]
   for member in sorted(v for v in archive.names if v.startswith(prefix)):
    name=member[len(prefix):];assert name and '/' not in name
    before=archive.get(member);after=before
    if name=='swap.swp':
     values=[('SWKIMPL',str(implicit)),('SWKMEAN',str(mean)),('HeatOn','.TRUE.' if heat else '.FALSE.'),('VaporCond','.TRUE.' if vapor else '.FALSE.')]
     if family=='analytical':values.append(('SWCALT','1'))
     after,edits=transform(before,values)
    (target/name).write_bytes(after);files[name]=dict(original_member=member,original_sha256=SHA(before),actual_sha256=SHA(after),changed=before!=after)
   assert sum(v['changed'] for v in files.values())==1
   records.append(dict(case=case,family=family,original_case=original_case,mean=mean,implicit=implicit,HeatOn=heat,VaporCond=vapor,declared_time_policy='original-adaptive-event-closure-v1' if implicit and original_case=='cde-snow1' else 'original-adaptive-day-seed-v1',accepted_original_archive_sha256=archive.record['sha256'],literal_selector_edits=edits,files=files))
 q=dict(status='FORTY_LITERAL_ORIGINAL_TEMPERATURE_COMPOSITIONS_RUNTIME_PENDING',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),accepted_input_source=original.BASE,accepted_original_NoHeat_archive_sha256=original.NOHEAT_SHA,accepted_original_thermal_archive_sha256=original.THERMAL_SHA,original_period='2002-01-01 through2002-02-04 inclusive',records=records,dates_or_other_physical_input_bytes_changed=False,original_default_temperature_not_replaced=True,analytical_parameters_not_invented=True,automatic_fallback=False,runtime_qualification=False,canonical_admission=False)
 (output/'SOURCE.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());return q


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(materialize(a.output)['status'])
