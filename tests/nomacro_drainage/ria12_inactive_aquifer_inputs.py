"""Literal inactive-card variants; requires actual M25 canonical admission first."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_inactive_aquifer_accepted_prefixes import capsule,original as original_archive
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()
PARENT='b574e1b677ceead5a80ccafb0bf28c3d9b571a4c'
CASES={
 'HYDRAULIC24_WINDOWS_O0_FULL54_RAW_V1':[
  'noheat-water-d0-b8-mean6-i1-h0-v1',
  'noheat-water-d1-b6-mean1-i1-h0-v1',
  'thermal-water-snow0-mean6-i1-h1-v1',
  'thermal-water-snow1-mean6-i0-h0-v1',
  'thermal-water-snow1-mean1-i1-h1-v0',
  'thermal-water-snow0-mean1-i0-h1-v1'],
 'HYDRAULIC25_WINDOWS_O0_FULL40_RAW_V1':[
  'constant-water-d1-b6-mean2-i0-h1-v0',
  'constant-water-d1-b6-mean6-i1-h1-v1',
  'analytical-water-snow0-mean2-i0-h1-v0',
  'analytical-water-snow0-mean6-i1-h0-v1',
  'analytical-water-snow1-mean2-i0-h1-v1',
  'analytical-water-snow1-mean6-i1-h1-v1']}
EXPECTED={
 'HYDRAULIC24_WINDOWS_O0_FULL54_RAW_V1':'7b37689229c5ca9e0d209da1c12311e1c2f33e49c4417d8d4e357bdb23cdeae7',
 'HYDRAULIC25_WINDOWS_O0_FULL40_RAW_V1':'8c3be070c7d7e401a12e87de33baef6eca82f6c90fa395c460abdea11dcfb49a'}


def transform(raw,variant):
 assert variant in ['SWBR1','ABSENT']
 assert len(re.findall(rb'(?mi)^[ \t]*SWSOLU[ \t]*=[ \t]*0[ \t]*(?:!.*)?\r?$',raw))==1
 matches=list(re.finditer(rb'(?mi)^[ \t]*SWBR[ \t]*=[ \t]*([^\s!]+)',raw));assert len(matches)==1 and matches[0][1]==b'0'
 if variant=='SWBR1':
  match=matches[0];offset=match.start(1);before=b'0';after=b'1'
 else:
  lines=list(re.finditer(rb'(?mi)^[ \t]*SWBR[ \t]*=[^\r\n]*(?:\r?\n|$)',raw));assert len(lines)==1
  match=lines[0];offset=match.start();before=match[0];after=b''
 changed=raw[:offset]+after+raw[offset+len(before):]
 assert changed[:offset]+before+changed[offset+len(after):]==raw
 return changed,dict(offset=offset,before_hex=before.hex(),after_hex=after.hex(),whole_literal_inverse_exact=True)


def materialize(output,admission_source,baseline_source=None):
 git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 receipt=json.loads(git('show',admission_source+':integration/f-ci/nomacro-complete01/HYDRAULIC25_MERGE_RECEIPT_V1.json'))
 assert receipt['actual_merge']==PARENT and receipt['canonical_admission'] is True and receipt['coadmission']['contexts']==1900
 output=Path(output);output.mkdir();records=[]
 with ExitStack() as stack:
  proof=GitArchiveSource(R,PARENT)
  transport=capsule(baseline_source,stack)
  for stem,cases in CASES.items():
   with ExitStack() as current:
    store=original_archive(proof,stem,current,transport);assert store.record['sha256']==EXPECTED[stem]
    source_raw=store.get('inputs/SOURCE.json');source=json.loads(source_raw);items={v['case']:v for v in source['records']}
    assert set(cases)<=items.keys()
    for index,case in enumerate(cases):
     original=items[case];assert '-water-' in case
     for variant in ['SWBR1','ABSENT']:
      target=output/variant/case;target.mkdir(parents=True);files={};edit=None
      for name,record in original['files'].items():
       raw=store.get('inputs/'+case+'/'+name);assert SHA(raw)==record['actual_sha256']
       changed=raw
       if name=='swap.swp':changed,edit=transform(raw,variant)
       (target/name).write_bytes(changed);files[name]=dict(original_member='inputs/'+case+'/'+name,original_sha256=SHA(raw),actual_sha256=SHA(changed),changed=changed!=raw)
      assert edit and sum(v['changed'] for v in files.values())==1
      records.append(dict(case=case,variant=variant,selected_short_native_discriminator=variant==('SWBR1' if index%2==0 else 'ABSENT'),declared_time_policy=original['declared_time_policy'],actual_immutable_input_archive=stem,actual_immutable_input_archive_sha256=store.record['sha256'],actual_original_SOURCE_sha256=SHA(source_raw),unchanged_original_input_record=original,literal_inactive_card_edit=edit,files=files))
 assert len(records)==24 and sum(v['selected_short_native_discriminator'] for v in records)==12
 q=dict(status='TWENTY_FOUR_LITERAL_INACTIVE_AQUIFER_CARD_VARIANTS_TWELVE_SHORT_DISCRIMINATORS_SELECTED_NOT_QUALIFIED',actual_observer=head,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_admitted_parent=PARENT,actual_parent_admission_source=admission_source,records=records,original_physical_equations_or_parameters_changed=False,original_dates_changed=False,actual_source_BUILD_or_checkpoint_rebound=False,new_original_field_dataset_claimed=False,new_full35_period_selected=False,compiler_executions=0,model_executions=0,canonical_admission=False)
 (output/'SOURCE.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());return q


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--admission-source',required=True);p.add_argument('--baseline-source');a=p.parse_args();print(materialize(a.output,a.admission_source,a.baseline_source)['status'])
