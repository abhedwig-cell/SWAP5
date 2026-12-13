"""Read exact retained inputs, prove generator inverse and preflight before builds."""
import argparse,ast,json,sys,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from app.soil_energy08 import original_project as public
from app.soil_energy08 import water_acceptance as policy

def prepare(out):
 assert out.is_dir() and not any(out.iterdir())
 c=json.loads((R/'tests/nomacro_science101/PROSPECTIVE_PRESCRIBED_HEAT101_V1.json').read_bytes())
 a=RetainedArchive(c['original95']);rows={};cases={}
 forcing=b'ENERGY08_LOCAL_DISPLACEMENT_V1\n0\n20 12 15 10 14 8\n18 12\n'
 (out/'forcing.dat').write_bytes(forcing)
 for label,sign in [('heat-in',1),('heat-out',-1)]:
  case=out/label;case.mkdir()
  for logical in a.manifest['files']:
   if logical.startswith('prepared/cases-v5/case1/'):
    body=a.read(logical);p=case/Path(logical).name;p.write_bytes(body)
    rows[p.relative_to(out).as_posix()]=dict(pin=c['original95'],logical_member=logical,bytes=len(body),sha256=H(body))
  heat=case/'zero95.tgs';before=heat.read_bytes()
  body=('* Explicit manufactured prescribed top heat flux, W/m2; not historical field calibration\n DATET TGTOP\n'+''.join(' 2002-05-'+str(day).zfill(2)+' '+str(sign)+'.0\n' for day in [9,10,11])+'* End of table\n').encode('cp1252')
  heat.write_bytes(body);rows[heat.relative_to(out).as_posix()].update(original_body_sha256=H(before),sha256=H(body),bytes=len(body),explicit_manufactured_heat_W_m2=sign)
  selected=public.preflight(case,out/'forcing.dat');policy.require(case,policy.STRICT)
  project=public.inputs.load(case,original_output=True)
  cases[label]=dict(path=str(case),selectors=selected,model=project.model,case=project.case,inputs={p.name:H(p.read_bytes()) for p in case.iterdir()})
 case=out/'heat-reversal';shutil.copytree(out/'heat-in',case)
 heat=case/'zero95.tgs';heat.write_bytes(heat.read_bytes().replace(b'2002-05-11 1.0',b'2002-05-11 -1.0'))
 project=public.inputs.load(case,original_output=True);policy.require(case,policy.STRICT)
 cases['heat-reversal']=dict(path=str(case),selectors=public.preflight(case,out/'forcing.dat'),model=project.model,case=project.case,inputs={p.name:H(p.read_bytes()) for p in case.iterdir()},purpose='One coherent public application selects actual AFGEN_2 positive-to-negative prescribed heat and its native day-boundary continuation; do not assume piecewise constant interpolation.')
 original=a.read('source-cache/source/headcalc.f90');generated=policy.render(original)
 for suffix in ['LF','CRLF']:
  raw=original.replace(b'\r\n',b'\n');raw=raw if suffix=='LF' else raw.replace(b'\n',b'\r\n')
  rendered=policy.render(raw);assert (b'\r\n' in rendered)==(suffix=='CRLF')
 controls=[]
 for name,raw in [('already-selected',generated),('missing-convergence',original.replace(b'CritDevBalTot',b'ChangedBudget')),('missing-failure',original.replace(b'if (.NOT.fldtmin) then',b'if (fldtmin) then'))]:
  try:policy.render(raw)
  except ValueError:controls.append(name)
  else:raise AssertionError('Accepted unknown source: '+name)
 for path in ['app/soil_energy08/original_project.py','app/soil_energy08/water_acceptance.py']:ast.parse((R/path).read_text())
 report=dict(status='PUBLIC102_EXACT_INPUTS_SOURCE_INVERSE_AND_PREFLIGHT_PASS_NO_MODELS',actual_source=git('rev-parse','HEAD').decode().strip(),cases=cases,forcing_sha256=H(forcing),retained_input_locators=rows,source_policy_metadata=policy.metadata(original,generated),unknown_source_controls_refused=controls,newline_variants=2,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False)
 (out/'PREPARED102.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=prepare(a.output.resolve());print(json.dumps({k:r[k] for k in ['status','unknown_source_controls_refused','compiler_executions','model_executions']}))
