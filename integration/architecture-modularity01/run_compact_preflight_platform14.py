"""Read retained real Linux science and qualify only changed input admission."""
import argparse,hashlib,io,json,subprocess,sys,time,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();a.work.mkdir()
 j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),events=[],full_season_model_days_reexecuted=0)
 def save():(a.work/'PLATFORM_PREFLIGHT14.json').write_text(json.dumps(j,indent=2)+'\n')
 save()
 try:
  index=json.loads((D/'COMPACT14_RAW.json').read_bytes());logical='arch-state14-input-cache/COMPACT_LINUX_'+a.opt+'_ORIGINAL.zip';member=index['members'][logical];obj=index['objects'][member['sha256']];part='integration/architecture-modularity01/'+obj['part'];blob=subprocess.check_output(['git','rev-parse','HEAD:'+part],cwd=R,text=True).strip();body=subprocess.check_output(['git','cat-file','blob',blob],cwd=R);assert H(body)==index['parts'][obj['part']]['sha256']
  with zipfile.ZipFile(io.BytesIO(body))as z:artifact=z.read(obj['member'])
  assert H(artifact)==member['sha256'];descriptor=next(x for x in json.loads((D/'COMPACT14_CI_ARTIFACT_DESCRIPTORS.json').read_bytes())['artifacts']if x['name']=='arch-compact14-'+a.opt);assert descriptor['digest']=='sha256:'+H(artifact)
  j['retained_science_origin']=dict(index='COMPACT14_RAW.json',ref=j['head'],part=part,blob=blob,part_sha256=H(body),member=obj['member'],original_artifact_sha256=H(artifact),artifact_descriptor=descriptor)
  with zipfile.ZipFile(io.BytesIO(artifact))as old:
   platform=json.loads(old.read('compact14/PLATFORM14.json'));assert platform['status']=='ACTUAL_COMPACT_ANNUAL_COLD_ROLLBACK_REFERENCE_AND_MEMORY_PASS';assert platform['head']=='0fa5033536705c4b456194a575e739e9a94316b3';baseline=old.read('compact14/compact-bundle/BUILD.json');meta=json.loads(baseline)
   assert json.loads(old.read('compact14/focused/CONTINUATION14.json'))['BUILD_sha256']==H(baseline)
   for name,sha in meta['identity']['donor_generated'].items():assert H(old.read('compact14/compact-bundle/'+name))==sha
   path=a.work/'retained-BUILD.json';path.write_bytes(baseline);target=a.work/'preflight';case=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth';argv=[sys.executable,'-B',D/'qualify_compact_preflight14.py','--provider',a.provider,'--case',case,'--baseline-build',path,'--baseline-sha256',H(baseline),'--opt',a.opt,'--output',target,'--build-candidate'];tick=time.monotonic();save()
   with(a.work/'preflight.stdout').open('wb')as so,(a.work/'preflight.stderr').open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,timeout=300)
   j['events'].append(dict(argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick));save();assert q.returncode==0
   with zipfile.ZipFile(io.BytesIO(old.read('compact14/focused/direct3/accepted-column-1-day-3.zip')))as origin,zipfile.ZipFile(target/'focused/direct3/accepted-column-1-day-3.zip')as current:
    for name in('result.end','macro.bin'):assert origin.read(name)==current.read(name),name
   j.update(status='ACTUAL_STRICTER_PREFLIGHT_CURRENT_BUILD_AND_NATIVE_COLD_PASS_SEASONS_INHERITED_LITERAL',all_actual_generated_compile_inputs_literal=True,new_three_day_native_members_exact_to_retained_actor=True,original_full_season_actor=platform['head'],original_full_season_run=50049697593,scope='Current source has stricter pre-emission input refusal only. Fresh current public build and own cold run; no new annual model PASS or metadata rebind.')
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
