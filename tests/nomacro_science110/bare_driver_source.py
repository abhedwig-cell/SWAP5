"""Reuse the same opaque observation insertions on the real original E16 caller."""
import pathlib,re,types
from app.soil_energy24.render_original import transform
from tests.nomacro_science110 import driver_source as observations
R=pathlib.Path(__file__).resolve().parents[2]

def render():
 original=(R/'tests/nomacro_energy16/driver.f90').read_bytes().replace(b'\r\n',b'\n')
 text=original.decode();pairs=[]
 parent=re.findall(r"  subroutine parent\(t\)bind\(C,name='energy16_parent_entry'\).*?  end subroutine\n",text,flags=re.S)
 assert len(parent)==1;pairs.append((parent[0],'  ! Unselected energy16 parent interface removed for110.\n',1))
 pattern=r" if\(trim\(mode\)=='parent'\)then\n  call parent\(task\)\n else if\(trim\(mode\)=='original'\)then\n  call original\(task\)\n else\n(.*?)\n end if"
 matches=list(re.finditer(pattern,text,flags=re.S));assert len(matches)==2
 for m in matches:pairs.append((m.group(0),m.group(1),1))
 pairs.append((" if(trim(mode)=='parent')stop\n",' ! Unselected energy16 parent early stop removed for110.\n',1))
 base,base_inverse=transform(original,pairs,'Remove unused historical parent branch only; checked original E16 caller remains literal')
 namespace=dict(observations.__dict__);namespace['driver']=lambda:(base.decode(),base_inverse)
 common=types.FunctionType(observations.render.__code__,namespace,observations.render.__name__,observations.render.__defaults__)
 body,common_inverse=common(allocated_table=True,interception_law=1)
 count=body.count(b'energy22_try_temperature');assert count==2
 body,inverse=transform(body,[(' call energy22_try_temperature(task,status)',' call energy14_try_temperature(task,status) ! selected110 inserted E16 entry',count)],'Bind only two inserted warm/setup calls to the original E16 production entry')
 inverse.update(parent_observation_insertions=common_inverse,original_bare_driver_inverse=base_inverse,original_E16_statements_literal=True,selected_table_allocated=True,interception_law='NOT_APPLICABLE_BARE_SOIL')
 return body,inverse
