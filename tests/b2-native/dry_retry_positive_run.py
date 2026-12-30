"""Prior-positive controls only; full actual request proof is chronological."""
import argparse,re
from pathlib import Path
import transfer_local_run as controls
controls.REFERENCE='767193dd7e0'
def paired(raw):
 text=re.sub(r'&\s*\n\s*','',raw.decode())
 text=text.replace(' implicit none',' use mod_surface_word_compare,only:assert_surface_words\n implicit none\n type(b2_surface_request_t)::dry_request\n type(b2_surface_result_t)::dry_reference',1)
 calls=0
 def replace(m):
  nonlocal calls
  args=m[1].split(',');req=args[0].strip();result=args[1].strip();calls+=1
  tail=','.join(args[2:]);tail=','+tail if tail else ''
  return m[0]+f'\n dry_request={req}\n call trial_b2_shared_surface(dry_request,dry_reference{tail},dry_complementarity_retry=.false.)\n call assert_surface_words({result},dry_reference)'
 return re.sub(r'call trial_b2_shared_surface\(([^\n]*?)\)',replace,text,flags=re.I).encode(),calls
controls.paired_driver=paired
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();controls.run(a.output.resolve(),a.opt)
