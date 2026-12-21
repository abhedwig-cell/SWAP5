"""Compare actual linked old/new root observers; no compilation/model execution."""
import argparse,hashlib,json,re,shutil
from pathlib import Path
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def observations(report,marker):
 rows=[x.split(marker,1)[1].split()for x in report['observations']if marker in x]
 assert rows,marker
 return rows
def compare(old,new):
 before=json.loads((old/'PROBE16.json').read_text());after=json.loads((new/'PROBE16.json').read_text())
 assert before['status']==after['status']=='ACTUAL_ROOT_PROCESS_HISTORY_AND_INTEGRAL_CONSUMERS_PASS'
 logical={}
 for name in ('root-owner16.bin.logical','root-next16.bin.logical'):
  left=old/'run'/name;right=new/'run'/name
  assert left.read_bytes()==right.read_bytes(),('All21 logical fields differ',name)
  logical[name]=dict(sha256=H(left),bytes=left.stat().st_size)
 def consumers(report):
  rows=observations(report,'SHARED_SLICE16_ORIGINAL_CONSUMER ')
  return {row[0]:[float(x).hex()for x in row[1:]]for row in rows}
 a,b=consumers(before),consumers(after);assert a==b
 assert a['nonemerged-retained'][2]!=a['nonemerged-zeroed-negative'][2]
 for label in ('zero-demand','no-roots'):assert a[label+'-retained']!=a[label+'-zeroed-negative']
 def metrics(report):
  private,offset,root,n=map(int,observations(report,'SHARED_SLICE16_AUTHENTIC_PRIVATE_AND_ROOT_OFFSET')[0])
  count,owner,total,rss0,rss1=map(int,observations(report,'SHARED_SLICE16_OWNER_POPULATION_BYTES_RSS')[0])
  assert count*owner==total
  native={e['label']:e['seconds']for e in report['events']if e['label']in ('native','cold-native')}
  assert set(native)=={'native','cold-native'}
  assert all(not e['censored']and e['seconds']<=e['limit_seconds']for e in report['events'])
  return dict(numnod=n,private_wire_bytes=private,root_offset=offset,root_wire_bytes=root,owner_bytes=owner,population=count,population_owner_bytes=total,rss_before=rss0,rss_after=rss1,rss_delta=rss1-rss0,native_seconds=native)
 previous,current=metrics(before),metrics(after)
 assert previous['numnod']==current['numnod']==113
 assert previous['population']==current['population']
 assert previous['private_wire_bytes']-current['private_wire_bytes']==previous['root_wire_bytes']-current['root_wire_bytes']
 cold=(new/'cold-native.stdout').read_text(errors='replace');assert'SHARED_SLICE16_FRESH_PROCESS_ROOT_CODEC_EXACT_PASS'in cold
 return dict(status='ACTUAL_ALL21_ROOT_FIELDS_CONSUMERS_ROLLBACK_COLD_AND_STORAGE_COMPARISON_PASS',old_report_sha256=H(old/'PROBE16.json'),new_report_sha256=H(new/'PROBE16.json'),logical=logical,original_consumers_hex=a,old=previous,new=current,observed_owner_byte_reduction=previous['owner_bytes']-current['owner_bytes'],observed_wire_byte_reduction=previous['root_wire_bytes']-current['root_wire_bytes'],scope='Root-owner records and actual process-only experiments. Manufactured fixed integrationduration and stress alternatives; fresh rootcodec process only. No ordinary public restart waiver, warm150 replay, whole-column population throughput or thread-safety claim.',controller_sha256=H(__file__))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);p.add_argument('--suffix',default='v1',choices=('v1','v2','v3'));p.add_argument('--opt',choices=('O0','O2'));a=p.parse_args();results=[];opts=(a.opt,)if a.opt else('O0','O2')
 for opt in opts:
  root=a.work/('shared-slice16-'+opt);result=compare(root/('reference-'+a.suffix),root/('projected-'+a.suffix));result['optimization']=opt;results.append(result)
  if a.suffix in ('v2','v3'):
   for label in ('reference-'+a.suffix,'projected-'+a.suffix):
    report=json.loads((root/label/'PROBE16.json').read_text())
    assert any('SHARED_SLICE16_GLOBAL_CAPTURE_DIRTY_ROLLBACK_EXACT_PASS'in row for row in report['observations'])
   report=json.loads((root/('projected-'+a.suffix)/'PROBE16.json').read_text())
   for operation in ('apply','rollback'):
    event=next(e for e in report['events']if e['label']=='global-root-extent-'+operation)
    assert event['returncode']==1 and not event['censored']
   values=result['original_consumers_hex']
   assert values['zero-demand-retained'][0]!=values['zero-demand-only-wet-zero'][0]
   assert values['zero-demand-retained'][1]!=values['zero-demand-only-dry-zero'][1]
   result['global_fullprivate_rollback_and_before_first_owner_refusals']=True
   if a.suffix=='v3':
    gates=[]
    for label in ('reference-v3','projected-v3'):
     report=json.loads((root/label/'PROBE16.json').read_text())
     original,manufactured=map(int,observations(report,'SHARED_SLICE16_MANUFACTURED_CROP_HISTORY_GATE')[0])
     restored=int(observations(report,'SHARED_SLICE16_RESTORED_ORIGINAL_CROP_HISTORY_GATE')[0][0])
     assert original!=2 and manufactured==2 and restored==original
     gates.append(original)
    assert gates[0]==gates[1]
    result['manufactured_process_crop_history_gate']=dict(original=gates[0],experiment=2,restored_before_next_process=True,input_identity_changed=False,new_profile_admission=False)
 if len(results)==2:
  assert results[0]['logical']==results[1]['logical'],'cross-opt logical state differs'
  assert results[0]['original_consumers_hex']==results[1]['original_consumers_hex'],'cross-opt original consumers differ'
 for opt,result in zip(opts,results):
  out=a.work/('shared-slice16-'+opt)/('projected-'+a.suffix);result['cross_opt_all21_logical_and_consumer_exact']=len(results)==2
  (out/'COMPARISON16.json').write_text(json.dumps(result,indent=2)+'\n');shutil.copyfile(__file__,out/'shared_slice16_compare.py')
  print(opt,result['status'],result['old']['owner_bytes'],result['new']['owner_bytes'])
if __name__=='__main__':main()
