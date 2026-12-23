"""Reversible extension of the original instantaneous independent observer.

Original per-cell, skin, leaf, rain/vapor and column checks remain literal.
Added fixed-origin books use actual stocks and explicit external ports. No
reported residual is inserted as heat, and root heat never closes a book.
"""
import ast,hashlib
from app.soil_energy24.render_original import transform
from tests.nomacro_energy22 import native as previous
H=lambda b:hashlib.sha256(b).hexdigest()

def observer():
 text=previous.__file__;text=previous.Path(text).read_text()
 node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='observe')
 source=('\n'.join(text.splitlines()[node.lineno-1:node.end_lineno])+'\n').encode()
 pairs=[
  ("        ctx.prec=100;ex=D.from_float;cl=ex(4.18);cv=ex(1.819);latent=D(2501);limit=D('1e-9')", "        ctx.prec=100;ex=D.from_float;cl=ex(4.18);cv=ex(1.819);latent=D(2501);limit=D('1e-9')\n        initial_stock=None;initial_liquid=None;prefix_external=D(0);prefix_liquid=D(0);max_prefix=D(0);max_liquid=D(0);previous_end=None;root_controls=0",1),
  ('            count+=1;active+=E>0', '''            # Fixed-origin soil plus massless-skin/leaf/instantaneous-water book.
            # Interception has exactly zero stock under this declared law.
            cg=ex(c['gas_cp'])
            capacities0=[ex(c['solid'][i])+cl*ex(c['water0'][i])+cg*(ex(c['porosity'][i])-ex(c['water0'][i])) for i in range(n)]
            capacities1=[ex(c['solid'][i])+cl*ex(c['water1'][i])+cg*(ex(c['porosity'][i])-ex(c['water1'][i])) for i in range(n)]
            stock0=sum(ex(c['dz'][i])*capacities0[i]*ex(c['temperature0'][i]) for i in range(n))
            stock1=sum(ex(c['dz'][i])*capacities1[i]*temp[i] for i in range(n))
            liquid0=sum(ex(c['dz'][i])*ex(c['water0'][i]) for i in range(n))
            liquid1=sum(ex(c['dz'][i])*ex(c['water1'][i]) for i in range(n))
            if initial_stock is None:initial_stock=stock0;initial_liquid=liquid0
            if previous_end is not None:
                pt,pw,pgeometry=previous_end
                assert c['temperature0']==pt and c['water0']==pw, 'Actual accepted state join differs'
                assert [c[k] for k in ('dz','solid','porosity')]==pgeometry
            previous_end=(r['temperature'],c['water1'],[c[k] for k in ('dz','solid','porosity')])
            # Every term here is independently observed; root transfer is internal.
            prefix_external+=external+Qs+Ql+Hs*(Ta-Ts)+Hl*(Ta-Tl)+cl*R*Tr-Es*(latent+cv*Ts)-(E+Iv)*(latent+cv*Tl)-cl*O*Ts+cl*I*Train
            prefix_error=stock1-initial_stock-prefix_external
            assert abs(prefix_error)<=limit, ('fixed_origin_energy',count,str(prefix_error))
            max_prefix=max(max_prefix,abs(prefix_error))
            prefix_liquid+=sum(map(ex,c['water_in']),D(0))-sum(map(ex,c['water_out']),D(0))+ex(c['water_face'][0])-ex(c['water_face'][-1])
            liquid_error=(liquid1-initial_liquid-prefix_liquid)*10
            assert abs(liquid_error)<=D('1e-12'),('fixed_origin_liquid_kg_m2',count,str(liquid_error))
            max_liquid=max(max_liquid,abs(liquid_error))
            # Equal/opposite root-transfer omission can leave the global sum
            # unchanged; the original separate leaf balance must discriminate it.
            if abs(root)>2*limit:
                assert abs(leaf-root)>limit
                root_controls+=1
            count+=1;active+=E>0''',1),
  ('precision_digits=100,whole_external_inventory_reassembled=True)', "precision_digits=100,whole_external_inventory_reassembled=True,fixed_origin_energy_max_J_cm2=str(max_prefix),fixed_origin_liquid_max_kg_m2=str(max_liquid),all_prefixes=count,actual_state_joins_checked=count-1,root_transfer_omission_local_leaf_refusals=root_controls,root_control_role='READ_ONLY_INTERPRETATION_CONTROL_NOT_MODEL_OUTPUT',instantaneous_interception_stock_J_cm2='0',whole_SWAP_energy_qualified=False)",1)]
 body,inverse=transform(source,pairs,'Original observer literal plus fixed-origin independent stock/port books and read-only local root interpretation control')
 namespace=dict(previous.__dict__);exec(compile(body,'selected-independent110-ledger','exec'),namespace)
 return namespace['observe'],inverse

def audit(directory):
 observe,inverse=observer();report=observe(directory)
 report['observer_inverse']=inverse
 return report
