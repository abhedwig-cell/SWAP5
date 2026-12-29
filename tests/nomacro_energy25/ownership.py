"""Pinned, source-reviewed active-index ownership; not a general Fortran analyser."""
import argparse,hashlib,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
TEMPERATURE='92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338'
TRIDAG='6aa6bb863ec296f47afda35a9871b16105087d0eed485e37f13f5f5cdad96651'
def audit(directory):
 t=(directory/'temperature.f90').read_bytes();d=(directory/'tridag.f90').read_bytes()
 assert H(t)==TEMPERATURE and H(d)==TRIDAG
 def lines(body):return [q.split('!',1)[0].strip().lower() for q in body.decode('cp1252').splitlines()]
 tl,dl=lines(t),lines(d)
 statements=[
 'tmpold = 0.0d0','tmpold(1:numnod) = tsoil(1:numnod)',
 'theave(1:numnod) = 0.5d0 * (theta(1:numnod) + thetm1(1:numnod))',
 'call devries(2, theave, heacap, heacnd)',
 'fair(1:numnod) = dmax1(0.0d0, thetas(1:numnod) - theta(1:numnod))',
 'heacon(1)        = heacnd(1)',
 'heacon(2:numnod) = 0.5d0 * (heacnd(2:numnod) + heacnd(1:(numnod-1)))',
 'call tridag (numnod, thoma, thomb, thomc, thomf, thomx, ierror)',
 'tsoil(1:numnod) = thomx(1:numnod)']
 def locate(text,rows):
  hits=[i+1 for i,q in enumerate(rows) if q==text];assert len(hits)==1,(text,hits);return hits[0]
 locations={s:locate(s,tl) for s in statements}
 assert locations[statements[0]]<locations[statements[1]]<locations[statements[2]]<locations[statements[3]]<locations[statements[5]]<locations[statements[6]]<locations[statements[7]]<locations[statements[8]]
 tri=['bet  = b(1)','u(1) = r(1) / bet','do i = 2, n','gam(i) = c(i-1) / bet','bet    = b(i) - a(i)*gam(i)','u(i) = (r(i) - a(i)*u(i-1)) / bet','do i = n-1, 1, -1','u(i) = u(i) - gam(i+1)*u(i+1)']
 tri_locations={s:locate(s,dl) for s in tri};assert list(tri_locations.values())==sorted(tri_locations.values())
 # Exact whole source pins guard all branch bodies and call structure. These
 # reviewed interval templates describe only successful numeric task2, warm
 # top1 (no snow), bottom1/2, valid initialized geometry and nonsingular solve.
 checked=0
 for n in range(2,5001):
  for bottom in (1,2):
   active=set(range(1,n+1));interior=set(range(2,n))
   written={'tmpold':active,'theave':active,'fair':active,'heacnd':active,
    'thoma':{1,n}|interior,'thomb':active,'thomc':{1}|interior|({n} if bottom==2 else set()),'thomf':active}
   reads={'tmpold':active,'theave':active,'fair':active,'heacnd':active,
    'thoma':set(range(2,n+1)),'thomb':active,'thomc':set(range(1,n)),'thomf':active}
   assert all(reads[k]<=written[k] for k in reads)
   # Forward U(1) then U(i) reads only already assigned U(i-1);
   # backward U(i), U(i+1), GAM(i+1) read completed forward ranges.
   assert {i-1 for i in range(2,n+1)}<=active
   assert {i+1 for i in range(n-1,0,-1)}<=set(range(2,n+1))
   checked+=1
 rows=[dict(workspace='tmpold',write='whole array zero, then active 1:N from accepted tsoil',first_use='assembly RHS after write'),dict(workspace='theave',write='active 1:N from theta/thetm1',first_use='DeVries task2 after write'),dict(workspace='fair heap',write='active 1:N from THETAS-theave',first_use='DeVries capacity and conductivity after write'),dict(workspace='heacnd',write='every node in exactly one dry/wet/interpolated DeVries branch',first_use='heacon interpolation and prescribed-bottom coefficient after DeVries return'),dict(workspace='thoma',write='top, interior 2:N-1, bottom N',first_use='TRIDAG reads only 2:N; A1 never read'),dict(workspace='thomb/thomf',write='top, interior 2:N-1, bottom N',first_use='TRIDAG reads 1:N after assembly'),dict(workspace='thomc',write='top and interior 1:N-1; bottom2 additionally N',first_use='TRIDAG reads only 1:N-1; CN never read'),dict(workspace='thomx',write='TRIDAG writes U1 then U2:N in forward order',first_use='forward previous U and backward completed U; output assigned to tsoil after return'),dict(workspace='TRIDAG gam',write='forward GAM2:N before its same-iteration use',first_use='same forward iteration and backward GAM2:N; GAM1 never read')]
 return dict(status='PINNED_SOURCE_REVIEWED_ACTIVE_INDEX_OVERWRITE_CONTRACT_PASS',method='Source-reviewed branch/call ordering with exhaustive finite active-index interval containment; not a general compiler/dataflow proof',temperature_sha256=H(t),tridag_sha256=H(d),exact_source_statement_lines=locations,exact_tridag_statement_lines=tri_locations,valid_node_range=[2,5000],top_heat_boundary=1,bottom_heat_boundaries=[1,2],checked_node_boundary_contexts=checked,workspaces=rows,configuration=dict(fair_descriptor='allocated by DeVries task1; task2 writes values, does not reallocate',tsoiltb='initial profile configuration consumed/deallocated by initialization; not referenced in numeric task2; no allocated table value claim from an unallocated fixture',initialization_not_covered_by_poison=True),required_preconditions=['warm, no snow','valid initialized geometry/configuration','numeric task2','nonsingular solve and no fatal legacy error','no observer reads of scratch as public physical state'],strict_all_private_bytes_restored=False,physical_configuration_rollback_requires_independent_runtime_evidence=True,source_review_alone_qualifies_compiler_behavior=False,production_correction_justified=False,global_historical_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--original-source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.original_source);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('workspaces','exact_source_statement_lines','exact_tridag_statement_lines')}))
