"""Independent caller exercises actual public external accept/discard API."""
import argparse,hashlib,json,sys,zipfile
from pathlib import Path
SHA=lambda b:hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser()
 for n in ['source','work','evidence']:ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();source=a.source.resolve();work=a.work.resolve();a.evidence.mkdir(exist_ok=True,parents=True)
 sys.path.insert(0,str(source/'app/hybrid_water'))
 import daily_host as h
 from daily_coupling import CoupledDailyColumn
 results=[]
 def native(column):
  with zipfile.ZipFile(column._candidate[3]) as z:return {n:SHA(z.read(n)) for n in ['result.end','macro.bin']}
 for name,project in [('grass',h.GRASSGROWTH),('hupsel',h.HUPSEL),('saltfarm',h.SALTFARM)]:
  cols=[CoupledDailyColumn(work/(name+'-build'),work/'rc3-provider',work/(name+'-audit-'+v),project,'independent-audit-'+name+'-'+v) for v in ['a','b']]
  x,y=cols;origin=(x.day,x.revision,x.checkpoint);p=x.prepare();first=p.budget;first_native=native(x)
  assert not p.budget['committed'];x.discard(p);assert origin==(x.day,x.revision,x.checkpoint)
  stale=False
  try:x.accept(p)
  except ValueError:stale=True
  assert stale
  q=y.prepare();other=q.budget;other_native=native(y)
  p=x.prepare();assert p.budget==first and native(x)==first_native
  assert q.budget==other and native(y)==other_native
  x.accept(p);assert x.day==1 and y.day==0
  originzip=Path(x.checkpoint);originhash=SHA(originzip.read_bytes());y.accept(q);assert y.day==1
  p=x.prepare();x.discard(p);assert SHA(originzip.read_bytes())==originhash
  results.append(dict(project=name,status='PASS',discard_origin_unchanged=True,stale_proposal_refused=stale,actual_candidate_replay_budget_and_native_exact=True,interleaved_peer_unchanged=True,accepted_origin_disk_hash_preserved=True,native_first=first_native,accepted_origin_sha256=originhash))
  (a.evidence/'RESULT.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
