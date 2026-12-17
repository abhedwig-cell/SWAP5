"""Actual source mutation controls, never a native/model qualification claim."""
import json,unittest
import verify_scope as s
class CompactScope14(unittest.TestCase):
 def test_closed_postimage_and_actual_mutations(self):
  head=s.git('rev-parse','HEAD').decode().strip();now=s.tree(head);read=lambda p:s.git('show',head+':'+p)
  s.validate(now,read)
  for path in ('app/hybrid_water/compact_module_state14.py','app/hybrid_water/private_process_state10.py','.github/workflows/architecture-crop-heat-seasons11.yml','.github/workflows/architecture-compact-state14.yml','integration/architecture-modularity01/compact_rss14.c'):
   with self.subTest(path=path):
    body=read(path)+b'\n! altered compact dependency\n';forged=dict(now);forged[path]=s.entry(body)
    with self.assertRaises(AssertionError):s.validate(forged,lambda p:body if p==path else read(p))
  path=s.PREFIX+'COMPACT_RUNTIME_INVERSE14.json';proof=json.loads(read(path));proof['files']['app/hybrid_water/daily_host.py']['inverse_splices'][0]['old']+='forged old host\n';body=json.dumps(proof).encode();forged=dict(now);forged[path]=s.entry(body)
  with self.assertRaises(AssertionError):s.validate(forged,lambda p:body if p==path else read(p))
if __name__=='__main__':unittest.main()
