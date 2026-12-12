"""Four original unqualified-policy frames, immutable locators, no model/compiler."""
import argparse,json
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
PIN=dict(data='561478832581a550bf7dc56c2fa34dd4e0cf4339',path='integration/nomacro-science81/RAW/SCIENCE81_FIRST_FULL_COUPLED_MODELS_COLD_GHOST_POINT_FAMILY_UNQUALIFIED_V1.zip',sha256='ef33d8698229a22b01e59f7298557f70dd16680be5c767f8dba86a4c295399b8')
def main(output):
 assert output.is_dir() and not list(output.iterdir());ar=RetainedArchive(PIN);files={}
 for opt in ['O0','O2']:
  for scenario in ['frozen','mixed']:
   name='first-model-'+opt+'/'+scenario+'-hot/step1-before.bin';raw=ar.read(name);assert len(raw)==231*8;target=output/(opt+'-'+scenario+'-before.bin');target.write_bytes(raw);assert target.read_bytes()==raw
   files[target.name]=dict(original_member=name,bytes=len(raw),sha256=H(raw),original_decode_locator=ar.read_rows[name])
 report=dict(retained_pin=PIN,blob=git('rev-parse',PIN['data']+':'+PIN['path']).decode().strip(),files=files,role='Original warm-ghost frames, unqualified physical boundary. Negative inputs only; never relabel as corrected model or valid current restart.',compiler_executions=0,model_executions=0)
 (output/'MATERIALIZATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(status='FOUR_OLD_POLICY_FRAMES_EXACTLY_MATERIALIZED',frames=4,compiler_executions=0,model_executions=0)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.output.resolve())
