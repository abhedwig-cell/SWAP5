"""Reuse literal E47 bare-parent reader arithmetic under explicit new framing."""
import hashlib,json,pathlib,textwrap
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def derive():
 old=(ROOT/'tests/nomacro_energy47/read_application.py').read_bytes();s=old.decode().replace('\r\n','\n');a=s.index("  with (directory/'original/energy47-parents.txt').open() as lines:");b=s.index('  for day,daily in days.items():',a);body=textwrap.dedent(s[a:b]);body=body.replace('energy47-parents.txt','energy49-parents.txt').replace("h[0]=='PARENT47'","h[0]=='PARENT49'")
 anchor="for index,rec in records.items():\n assert parent_counts[index,0]==rec['calls']";assert body.count(anchor)==1;body=body.replace(anchor,"for index,rec in records.items():\n if rec['kind']!=2:continue\n assert parent_counts[index,0]==rec['calls']")
 header='''"""Literal independently specified bare arithmetic; new runtime actor labels only."""
import copy
from decimal import Decimal as D
from app.soil_energy08.protocol import read_request,read_result
from tests.nomacro_energy46.reference import EX,stock,fields,cells,fixed,skin,optical
from tests.nomacro_energy45.reference import exterior_without_skin
from tests.nomacro_energy47.read_application import linear_parent
LIMIT=D('1e-9');TARGET=D('1e-10')
def read(directory,records,execution):
 parent_counts={};serial=0;roles={};best={};refusal=[];maxcell=D(0)
'''
 result=header+textwrap.indent(body,' ')+" return dict(actual_bare_parents=serial,parent_roles=roles,maximum_cell_J_cm2=str(maxcell),refusal_parents=refusal,best=best,parent_counts=parent_counts)\n"
 p=ROOT/'tests/nomacro_energy49/read_bare_parents.py';assert not p.exists();p.write_text(result,encoding='utf-8',newline='\n');(ROOT/'tests/nomacro_energy49/BARE_PARENT_READER_DERIVATION_V1.json').write_text(json.dumps(dict(old_sha256=H(old),new_sha256=H(p.read_bytes()),arithmetic_unchanged=True,changes=['Actual new PARENT49 and energy49 file labels','Count bare parents only for the actual new bare intervals, not the preceding internal-phase interval'],model_calls=0),indent=2)+'\n')
if __name__=='__main__':derive()
