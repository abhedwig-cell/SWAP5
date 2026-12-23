"""Compare every real public transaction endpoint to the uninterrupted native state."""
import hashlib,io,json,zipfile
SHA=lambda b:hashlib.sha256(b).hexdigest()
def observe(profile,transactions):
 q=json.loads((transactions/'RESULT.json').read_bytes());assert q['status']=='ACTUAL_RIA12_DISCARD_REPLAY_ACCEPT_AND_RECOVERED_FOLLOWING_DAY_PASS';records=[]
 for relative,day in [('external/trial-1/accepted-column-1-day-16.zip',16),('external/trial-2/accepted-column-1-day-16.zip',16),('external/accepted-column-1-day-16.zip',16),('recovered/trial-1/accepted-column-1-day-17.zip',17)]:
  with zipfile.ZipFile(io.BytesIO((transactions/relative).read_bytes())) as actual,zipfile.ZipFile(io.BytesIO((profile/f'trajectory/accepted-column-1-day-{day}.zip').read_bytes())) as expected:
   digests={}
   for name in ['macro.bin','result.end']:
    raw=actual.read(name);assert raw==expected.read(name),(relative,name);digests[name]=SHA(raw)
  records.append(dict(transaction_endpoint=relative,original_uninterrupted_day=day,complete_native_and_original_end_state_exact=digests))
 return dict(status='FOUR_COMPLETE_NATIVE_TRANSACTION_ENDPOINTS_EXACT_TO_ORIGINAL_UNINTERRUPTED',records=records,original_transaction_raw_sha256=SHA((transactions/'RESULT.json').read_bytes()))
