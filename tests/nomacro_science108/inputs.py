"""Materialize exact accepted original input bytes with original/member identity."""
import json,pathlib
from tests.nomacro_science71.git_bytes import RetainedArchive,H
from app.soil_energy24.original_project import preflight

def prepare(out,pin):
 out.mkdir(exist_ok=False);a=RetainedArchive(pin);original=a.manifest['original_input_identity'];rows={}
 for logical in a.manifest['files']:
  if not logical.startswith('qualified-inputs/'):continue
  relative=pathlib.PurePosixPath(logical).relative_to('qualified-inputs');assert not relative.is_absolute() and '..' not in relative.parts;p=out/pathlib.Path(relative);p.parent.mkdir(parents=True,exist_ok=True);b=a.read(logical);p.write_bytes(b);rows[relative.as_posix()]=dict(sha256=H(b),retained=pin,locator=a.read_rows[logical])
 for n,p in original['files'].items():assert rows[n]['sha256']==p['sha256'] and (out/n).stat().st_size==p['bytes']
 switches=preflight(out/'case',out/'energy24.dat');assert switches.get('SWTILL',0)==0 and switches['SWMACRO']==0 and switches['SWBOTB']==6 and switches==original['selectors'];r=dict(status='EXACT_ORIGINAL9A_FINITE_CANOPY_INPUTS_REUSED_WITHOUT_NEW_PARAMETERS',original_identity=original,materialization=rows,selectors=switches,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);(out/'PREPARED_NATIVE108.json').write_text(json.dumps(r,indent=2)+'\n');return r
