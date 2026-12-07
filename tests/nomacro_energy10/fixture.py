"""Labelled prescribed-flux control over exact original Hupsel carrier inputs."""
from pathlib import Path
import hashlib,json,re,shutil
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()


def create(output):
    original=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook';case=output/'case'
    output.mkdir(exist_ok=False);shutil.copytree(original,case)
    before={p.name:H(p.read_bytes()) for p in original.iterdir() if p.is_file()}
    text=(case/'swap.swp').read_text(encoding='cp1252')
    text,n=re.subn(r'(?mi)^([ \t]*SWTOPBHEA[ \t]*=[ \t]*)1(?=[ \t!\r\n])',r'\g<1>3',text);assert n==1
    assert not re.search(r'(?mi)^[ \t]*TGSOILFILE[ \t]*=',text)
    text+="\n* Explicit Energy10 controlled surface-flux input; not field measurements.\nTGSOILFILE = 'energy10'\n"
    (case/'swap.swp').write_text(text,encoding='cp1252')
    table="""* Energy10 controlled thermal boundary, not historical field data.
GC = 1.25
DATET       TGTOP
2001-12-31   6.0
2002-01-02   6.0
2002-01-03  -2.0
2002-01-04  10.0
2005-01-01  10.0
"""
    (case/'energy10.tgs').write_text(table,encoding='ascii')
    forcing=output/'source-boundary.dat';forcing.write_text('ENERGY08_LOCAL_DISPLACEMENT_V1\n0\n20 12 15 10 14 8\n18 12\n',encoding='ascii')
    after={p.name:H(p.read_bytes()) for p in case.iterdir() if p.is_file()}
    assert {n for n in before if before[n]!=after[n]}=={'swap.swp'} and set(after)-set(before)=={'energy10.tgs'}
    record=dict(role='Exact original Hupsel carrier plus explicitly controlled SWTOPBHEA3/TGSOILFILE/table; no claim of original measured heat forcing',original_inputs=before,controlled_inputs=after,forcing_sha256=H(forcing.read_bytes()),GC=1.25,raw_table_W_m2=[6,6,-2,10,10],dates=['2001-12-31','2002-01-02','2002-01-03','2002-01-04','2005-01-01'],excluded_tillage_bottom9_model_and_negative_selections=0)
    (output/'INPUT_ROLES.json').write_text(json.dumps(record,indent=2)+'\n')
    return case,forcing
