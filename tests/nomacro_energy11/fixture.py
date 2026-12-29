"""Explicit bottom-temperature control over the preserved original carrier."""
from pathlib import Path
import importlib.util,json,re
ROOT=Path(__file__).resolve().parents[2]
def create(output):
 spec=importlib.util.spec_from_file_location('energy10_fixture',ROOT/'tests/nomacro_energy10/fixture.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 case,forcing=old.create(output);text=(case/'swap.swp').read_text(encoding='cp1252')
 text,n=re.subn(r'(?mi)^([ \t]*SWBOTBHEA[ \t]*=[ \t]*)1(?=[ \t!\r\n])',r'\g<1>2',text);assert n==1
 rows='2001-12-31 16.0\n2002-01-02 16.0\n2002-01-03 4.0\n2002-01-04 22.0\n2005-01-01 22.0\n'
 text,n=re.subn(r'(?ms)^([ \t]*DATET[ \t]+TBOT[^\n]*\n).*?(?=^[ \t]*\* End of table)',lambda m:m[1]+rows,text);assert n==1
 (case/'swap.swp').write_text(text,encoding='cp1252')
 roles=json.loads((output/'INPUT_ROLES.json').read_text());roles['role']+='; controlled SWBOTBHEA2 and TBOT table, not original measurements'
 roles['controlled_inputs']={p.name:old.H(p.read_bytes()) for p in case.iterdir() if p.is_file()}
 roles['bottom_dates']=['2001-12-31','2002-01-02','2002-01-03','2002-01-04','2005-01-01'];roles['bottom_temperature_C']=[16,16,4,22,22]
 (output/'INPUT_ROLES.json').write_text(json.dumps(roles,indent=2)+'\n');return case,forcing

