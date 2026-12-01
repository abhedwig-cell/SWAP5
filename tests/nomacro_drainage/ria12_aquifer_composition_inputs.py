"""Original retained CDE input compositions; no reservoir value or date invention."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_inactive_aquifer_inputs import EXPECTED
R=Path(__file__).resolve().parents[2]
PARENT='306589fea3353cde0fe61d04d018d3bf93cef759'
ADMISSION='5c36dcb34d33e99c6f99b24cef0e132084649b4c'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def switches(raw):
 text=raw.decode('cp1252')
 from experimental_project import switches as original_switches
 return original_switches(text)


def replace_token(raw,key,expected,new):
 matches=list(re.finditer(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',raw))
 assert len(matches)==1 and matches[0][1].upper()==expected.upper()
 m=matches[0];changed=raw[:m.start(1)]+new+raw[m.end(1):]
 assert changed[:m.start(1)]+m[1]+changed[m.start(1)+len(new):]==raw
 return changed,dict(key=key,offset=m.start(1),before_hex=m[1].hex(),after_hex=new.hex(),whole_literal_inverse_exact=True)


def materialize(output):
 git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 receipt=json.loads(git('show',ADMISSION+':integration/f-ci/nomacro-complete01/INACTIVE_AQUIFER26_MERGE_RECEIPT_V1.json'))
 assert receipt['actual_merge']==PARENT and receipt['canonical_admission'] is True
 output=Path(output);output.mkdir();records=[]
 with ExitStack() as stack:
  for stem,expected in EXPECTED.items():
   with ExitStack() as current:
    store=Archive(GitArchiveSource(R,PARENT),stem,current);assert store.record['sha256']==expected
    source_raw=store.get('inputs/SOURCE.json');source=json.loads(source_raw)
    for original in source['records']:
     case=original['case'];raw=store.get('inputs/'+case+'/swap.swp');s=switches(raw)
     if not (s.get('SWSOLU')==1 and s.get('SWDRA')==1 and s.get('SWSNOW')==0):continue
     variants=[('original-flags',None)]
     if s['SWHEA']==0:variants += [('constant-h1-v0',(b'.TRUE.',b'.FALSE.')),('constant-h1-v1',(b'.TRUE.',b'.TRUE.'))]
     for variant,flags in variants:
      name=case+'-aquifer-'+variant;target=output/name;target.mkdir();files={};edits=[]
      for filename,item in original['files'].items():
       before=store.get('inputs/'+case+'/'+filename);assert SHA(before)==item['actual_sha256'];after=before
       if filename=='swap.swp':
        after,edit=replace_token(after,'SWBR',b'0',b'1');edits.append(edit)
        if flags:
         for key,value in zip(['HeatOn','VaporCond'],flags):
          m=re.findall(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',after);assert len(m)==1
          if m[0].upper()!=value:after,edit=replace_token(after,key,m[0],value);edits.append(edit)
        assert switches(after)['SWSOLU']==1 and switches(after)['SWBR']==1
        for key in ['DAQUIF','POROS','KFSAT','DECSAT','CDRAINI']:
         matches=re.findall(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',before)
         assert len(matches)==1 and re.findall(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',after)==matches
        inverse=after
        for edit in reversed(edits):
         offset=edit['offset'];old=bytes.fromhex(edit['before_hex']);new=bytes.fromhex(edit['after_hex']);assert inverse[offset:offset+len(new)]==new;inverse=inverse[:offset]+old+inverse[offset+len(new):]
        assert inverse==before
       path=target/filename;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(after)
       files[filename]=dict(original_member='inputs/'+case+'/'+filename,original_sha256=SHA(before),actual_sha256=SHA(after),changed=before!=after)
      assert sum(v['changed'] for v in files.values())==1
      records.append(dict(case=name,variant=variant,actual_original_case=case,actual_original_input_archive=stem,actual_original_input_archive_sha256=expected,actual_original_SOURCE_sha256=SHA(source_raw),unchanged_original_input_record=original,declared_time_policy=original['declared_time_policy'],literal_edits=edits,files=files,original_reservoir_parameters_dates_geometry_and_soil_values_unchanged=True,scientific_role='CONTROLLED_ORIGINAL_PARAMETER_COMPOSITION_NOT_A_NEW_FIELD_SOIL_DATASET'))
 assert len(records)==22
 q=dict(status='TWENTY_TWO_ORIGINAL_PARAMETER_AQUIFER_CDE_COMPOSITIONS_MATERIALIZED_NOT_QUALIFIED',actual_source=head,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_admitted_parent=PARENT,actual_parent_admission_source=ADMISSION,records=records,original_reservoir_values_invented=False,original_dates_pressure_or_counters_normalized=False,old_SOURCE_BUILD_or_checkpoint_envelopes_rebound=False,new_full_periods_selected=False,compiler_executions=0,model_executions=0,canonical_admission=False)
 (output/'SOURCE.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());return q


if __name__=='__main__':
 import sys
 sys.path.insert(0,str(R/'app/hybrid_water'))
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(materialize(a.output)['status'],flush=True)
