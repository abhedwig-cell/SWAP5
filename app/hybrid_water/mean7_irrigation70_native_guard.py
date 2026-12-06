"""Read-only binding of restored original fixed-irrigation parameters to fresh input.

No physical assignments, new native fields or changed event execution are introduced.
"""
from pathlib import Path
import hashlib
POLICY='original-mean7-fixed-irrigation-readonly-native-input-guard70-v1'
H=lambda b:hashlib.sha256(b).hexdigest()
PARENTS={
 ('water',0):'46019e54edea91b2c68664112680dc2e4bb48b56680f3225dc6f0f085bda4693',
 ('water',1):'a799c5525113aae837bfd38e90c0addb8061a21135a9b66c1593d01ae265640a',
 ('cde',0):'3fe7c3b8ff1be6a62fd7db051aa0be61c8f612171f279f073d1b0315af770620',
 ('cde',1):'3fe7c3b8ff1be6a62fd7db051aa0be61c8f612171f279f073d1b0315af770620',
 ('age',0):'17bb47b485d6e6655aa79af63db4d796396b2815a67c7f17e55aadbeae1e1517',
 ('age',1):'17bb47b485d6e6655aa79af63db4d796396b2815a67c7f17e55aadbeae1e1517'}

def selection(project):
 from mean7_irrigation70 import project_selection
 return project_selection(project)

def metadata(project):
 q=selection(project)
 if q is None:return None
 return dict(policy=POLICY,source_sha256=H(Path(__file__).read_bytes()),whole_original_irrigation_parent_LF_sha256=PARENTS[q['kind'],q['external']],parameter_owner='Fresh original fixed-input reader and existing private native snapshot',native_parameter_tables_bit_exact=['irdate','irrate','irdepth','irconc'],native_integer_parameter_table='irtype',subsurface_parameter='Original ir_z only when original type2 is present',cursor_contract='Existing original fixed-age native calendar interval: first_pending through last_pending, original date equality1e-3day',new_persistent_fields=0,new_physical_inventory=False,physical_equations_or_event_execution_changed=False,complete_dynamic_cache_validation_claimed=False)

def changes():
 contains='   contains'
 rate='         irrate  = 0.1d0*24.0d0*irrate    ! from mm/h to cm/d'
 intro='   subroutine hybrid_irrigation_checkpoint(unit,restoring)\n'
 integer='      integer::ios\n'
 pending='         hybrid_irrigation_pending=.true.'
 check="""         source_entries=mean7_fixed70_entries
         if(source_entries<0.or.source_entries>size(irdate))error stop 'Foreign fixed irrigation70 input shape'
         if(any(hybrid_irrigation_snapshot%irtype(1:source_entries)/=irtype(1:source_entries))) &
            error stop 'Foreign fixed irrigation70 native input table'
"""
 for name in ('irdate','irrate','irdepth','irconc'):
  check+=f"""         if(any(transfer(hybrid_irrigation_snapshot%{name}(1:source_entries),[0_int64],source_entries)/= &
            transfer({name}(1:source_entries),[0_int64],source_entries))) &
            error stop 'Foreign fixed irrigation70 native input table'
"""
 check+="""         if(any(irtype(1:source_entries)==2))then
            if(any(transfer(hybrid_irrigation_snapshot%ir_z,[0_int64],2)/=transfer(ir_z,[0_int64],2))) &
               error stop 'Foreign fixed irrigation70 native subsurface interval'
         end if
         first_pending=1+count(irdate(1:source_entries)<t1900-1d-3)
         last_pending=1+count(irdate(1:source_entries)<=t1900+1d-3)
         if(hybrid_irrigation_snapshot%nirri<first_pending.or.hybrid_irrigation_snapshot%nirri>last_pending) &
            error stop 'Foreign fixed irrigation70 native event cursor'
"""
 return [(contains,'   integer,save::mean7_fixed70_entries=-1\n'+contains),
  (rate,rate+'\n         mean7_fixed70_entries=ifnd'),
  (intro,intro+'      use iso_fortran_env,only:int64\n      use variables,only:t1900\n'),
  (integer,'      integer::ios,source_entries,first_pending,last_pending\n'),
  (pending,check+pending)]

def source(text,project):
 q=selection(project);text=text.replace('\r\n','\n')
 if q is None:return text
 if H(text.encode('cp1252'))!=PARENTS[q['kind'],q['external']]:raise ValueError('Foreign complete original fixed-irrigation70 native guard parent')
 for before,after in changes():
  if text.count(before)!=1 or after in text:raise ValueError('Foreign fixed-irrigation70 read-only native source anchor')
  text=text.replace(before,after,1)
 return text

def parent(text,project):
 actual=text.replace('\r\n','\n');text=actual
 for before,after in reversed(changes()):
  if text.count(after)!=1:raise ValueError('Foreign fixed-irrigation70 native input guard')
  text=text.replace(after,before,1)
 if source(text,project)!=actual:raise ValueError('Changed original fixed-irrigation70 source beyond read-only input/parameter checks')
 return text

def apply_build(output,project,patched):
 if metadata(project) is None:return patched
 path=Path(output)/'irrigation.f90';path.write_text(source(path.read_text(encoding='cp1252'),project),encoding='cp1252')
 if 'irrigation' not in patched:raise ValueError('Missing actual original irrigation source owner')
 return patched

def validate_sources(bundle,project):
 if metadata(project) is not None:parent((Path(bundle)/'irrigation.f90').read_text(encoding='cp1252'),project)
