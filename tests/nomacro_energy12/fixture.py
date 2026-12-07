"""Explicit top4 nodal-constraint control; supplied flux is not total energy input."""
from pathlib import Path
import importlib.util,json,re,hashlib
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def create(output):
 spec=importlib.util.spec_from_file_location('energy11_fixture',ROOT/'tests/nomacro_energy11/fixture.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 case,forcing=old.create(output);text=(case/'swap.swp').read_text(encoding='cp1252')
 text,n=re.subn(r'(?mi)^([ \t]*SWTOPBHEA[ \t]*=[ \t]*)3(?=[ \t!\r\n])',r'\g<1>4',text);assert n==1
 text,n=re.subn(r"(?mi)^([ \t]*TSOILFILE[ \t]*=[ \t]*)'[^']+'",r"\g<1>'energy12'",text);assert n==1
 (case/'swap.swp').write_text(text,encoding='cp1252')
 (case/'energy12.tss').write_text('* Energy12 controlled nodal constraint input, not measured field data.\nDATET TTOP\n2001-12-31 24.0\n2002-01-02 24.0\n2002-01-03 8.0\n2002-01-04 30.0\n2005-01-01 30.0\n',encoding='ascii')
 roles=json.loads((output/'INPUT_ROLES.json').read_text());roles['role']+='; explicit top4 first-node constraint with separately inferred thermostat reaction. Raw TGTOP only parametrizes that constraint; it is not also counted as total heat inflow.'
 roles['controlled_inputs']={p.name:H(p.read_bytes()) for p in case.iterdir() if p.is_file()}
 roles['surface_dates']=['2001-12-31','2002-01-02','2002-01-03','2002-01-04','2005-01-01'];roles['surface_temperature_C']=[24,24,8,30,30]
 (output/'INPUT_ROLES.json').write_text(json.dumps(roles,indent=2)+'\n');return case,forcing

