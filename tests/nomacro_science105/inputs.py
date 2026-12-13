"""Materialize only exact accepted104 inputs, retaining their Git member locators."""
import json,pathlib
from tests.nomacro_science71.git_bytes import RetainedArchive,H
from tests.nomacro_science105.current_public import LOCAL104
from app.soil_energy08 import original_project as public

def prepare(out):
 assert out.is_dir() and not any(out.iterdir());a=RetainedArchive(LOCAL104);rows={}
 for logical in a.manifest['files']:
  if not logical.startswith('qualified-inputs/'):continue
  relative=pathlib.PurePosixPath(logical).relative_to('qualified-inputs');assert '..' not in relative.parts
  path=out/pathlib.Path(relative);path.parent.mkdir(parents=True,exist_ok=True);body=a.read(logical);path.write_bytes(body);rows[logical]=dict(path=relative.as_posix(),sha256=H(body),locator=a.read_rows[logical])
 selected=public.preflight(out/'bare-surface',out/'energy16.dat',surface_energy=True)
 assert selected['SWBOTB']==6 and all(selected.get(p,0)==0 for p in ['SWTILL','SWMACRO','SWDRA','SWCROP'])
 r=dict(status='EXACT_RETAINED104_INPUTS_FOR_AFFECTED_PRIVATE105_PUBLIC_INTERFACE',retained=LOCAL104,files=rows,selectors=selected,new_parameters_or_source_case_edits=False,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
 (out/'PREPARED105.json').write_text(json.dumps(r,indent=2)+'\n');return r
