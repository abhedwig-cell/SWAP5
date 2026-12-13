"""Exact old bare-surface inputs, explicit current strict public preflight."""
import argparse,io,json,re,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science104.ledger import blob,H
from app.soil_energy08 import original_project as public,water_acceptance as water
def prepare(out):
 assert out.is_dir() and not any(out.iterdir())
 pin=json.loads((R/'tests/nomacro_science104/PROSPECTIVE_SURFACE104_V1.json').read_bytes())
 raw=blob(pin['data'],pin['archive']);assert H(raw)==pin['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 m=json.loads(z.read('MANIFEST.json'));http='audit/16124049510.zip';body=z.read(http);assert H(body)==m['files'][http]['sha256']
 a=zipfile.ZipFile(io.BytesIO(body));assert a.testzip() is None;prefix='qualification/native/case/';case=out/'bare-surface';case.mkdir();rows={}
 for name in a.namelist():
  if not name.startswith(prefix) or name.endswith('/'):continue
  relative=name[len(prefix):];assert '/' not in relative and relative not in ['.','..'];b=a.read(name);(case/relative).write_bytes(b);rows[relative]=dict(archive=pin,HTTP=http,HTTP_sha256=H(body),member=name,bytes=len(b),sha256=H(b))
 assert len(rows)>=8
 name='qualification/native/energy16.dat';b=a.read(name);forcing=out/'energy16.dat';forcing.write_bytes(b)
 original_case=case/'swap.swp';before=original_case.read_bytes();s=before.decode('cp1252')
 s,n=re.subn(r'(?m)^(\s*SWDRA\s*=\s*)1(?=\s)',r'\g<1>0',s);assert n==1
 original_case.write_bytes(s.encode('cp1252'))
 selected=public.preflight(case,forcing,surface_energy=True);water.require(case,water.STRICT)
 assert selected['SWCROP']==selected['SWMACRO']==selected['SWTILL']==selected['SWDRA']==0 and selected['SWBOTB']==6
 report=dict(status='SURFACE104_RETAINED_INPUTS_EXPLICIT_NO_DRAINAGE_CURRENT_PUBLIC_STRICT_PREFLIGHT_PASS',input_locators=rows,explicit_manufactured_edits=[dict(file='swap.swp',selector='SWDRA',before=1,after=0,before_sha256=H(before),after_sha256=H(original_case.read_bytes()),reason='Current strict numerical water policy supports no drainage; original unchanged case refusal retained, no physical parameter invented')],final_input_sha256={p.name:H(p.read_bytes()) for p in case.iterdir()},forcing=dict(archive=pin,HTTP=http,member=name,bytes=len(b),sha256=H(b)),selectors=selected,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
 (out/'PREPARED104.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status']);return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);prepare(p.parse_args().output)
