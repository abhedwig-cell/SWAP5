"""Prior-positive full result word controls; not a full actual request proof."""
import argparse,re
from pathlib import Path
import transfer_local_run as controls
controls.REFERENCE='85e7490ac4ecd2c889f2da6efa1851b36a419b89'
def paired(raw):
 text=re.sub(r'&\s*\n\s*','',raw.decode())
 text=text.replace(' implicit none',' use mod_surface_word_compare,only:assert_surface_words\n implicit none\n type(b2_surface_request_t)::opposite_request\n type(b2_surface_result_t)::opposite_reference',1)
 calls=0
 def replace(m):
  nonlocal calls
  args=m[1].split(',');req=args[0].strip();result=args[1].strip();calls+=1
  tail=','.join(args[2:]);tail=','+tail if tail else ''
  return m[0]+f'\n opposite_request={req}\n call trial_b2_shared_surface(opposite_request,opposite_reference{tail},opposite_dry_branch_retry=.false.)\n call assert_surface_words({result},opposite_reference)'
 return re.sub(r'call trial_b2_shared_surface\(([^\n]*?)\)',replace,text,flags=re.I).encode(),calls
controls.paired_driver=paired
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();controls.run(a.output.resolve(),a.opt)
