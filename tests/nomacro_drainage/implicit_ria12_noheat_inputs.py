"""Exact accepted NoHeat decks with one declared original implicit-selector byte."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,re,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2];BASE='ac6721b1c9b1303e2e7643352400415ff8489cc6';RAW='4a1ffad231cf2421ba13d57bbc3b99110f84af31cb166414d8636e537726db57';SHA=lambda b:hashlib.sha256(b).hexdigest()
def materialize(output):
 output.mkdir();records=[]
 with ExitStack() as stack:
  store=Archive(GitArchiveSource(R,BASE),'RIA12_CORRECTED_KSAT_INPUTS_V1',stack);assert store.record['sha256']==RAW
  cases=sorted({n.split('/')[0] for n in store.names if n.endswith('/swap.swp')});assert len(cases)==16
  for case in cases:
   target=output/case;target.mkdir();files={}
   for name in sorted(n for n in store.names if n.startswith(case+'/')):
    short=name[len(case)+1:];assert '/' not in short;raw=store.get(name);actual=raw
    if short=='swap.swp':
     matches=list(re.finditer(rb'(?m)^\s*SWKIMPL\s*=\s*0\b',raw));assert len(matches)==1;pos=matches[0].end()-1;actual=raw[:pos]+b'1'+raw[pos+1:];assert len(actual)==len(raw) and sum(a!=b for a,b in zip(raw,actual))==1
    (target/short).write_bytes(actual);files[short]=dict(original_member=name,original_sha256=SHA(raw),actual_sha256=SHA(actual),changed=actual!=raw)
   assert sum(v['changed'] for v in files.values())==1 and files['swap.swp']['changed'];records.append(dict(case=case,files=files))
  original=store.get('DERIVATION.json');(output/'ORIGINAL_DERIVATION.json').write_bytes(original)
 result=dict(status='SIXTEEN_ORIGINAL_NOHEAT_INPUTS_ONE_IMPLICIT_BYTE_ONLY',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),accepted_input_commit=BASE,accepted_input_archive_sha256=RAW,original_derivation_sha256=SHA(original),records=records,dates_or_other_input_bytes_changed=False)
 (output/'SOURCE.json').write_bytes((json.dumps(result,indent=2)+'\n').encode());return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(materialize(a.output)['status'],flush=True)
