"""Generate a complete new receiver-cache format; no old generated file is written."""
import copy,hashlib,json,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.generate_phase_codec import TYPES,declared
H=lambda b:hashlib.sha256(b).hexdigest()

def schema49():
 types=copy.deepcopy(TYPES)
 types['request'][2][:]=[(name,('l',2,['3','2'])if name=='inventory_known'else kind)for name,kind in types['request'][2]]
 typ,path,schema=types['cache'];renames={'external_receiver_validated':'internal_receiver_validated','external_phase_energy_j_m2':'phase_boundary_energy_j_m2','external_soil_energy_j_m2':'soil_boundary_energy_j_m2'}
 schema[:]=[(renames.get(name,name),kind)for name,kind in schema]+[('internal_mass_residual_kg_m2','q'),('internal_enthalpy_residual_j_m2','q'),('soil_liquid_receive_energy_j_m2','d'),('combined_exterior_energy_j_m2','d')]
 types['cache']=('terminal_liquid_soil49_result_t','src/process/mod_terminal_liquid_soil49.f90',schema)
 return types

def generate():
 types=schema49()
 coverage={}
 for key,(typ,path,schema)in types.items():
  actual=declared(path,typ);expected=[n for n,_ in schema];assert len(expected)==len(set(expected))and set(expected)==set(actual),(typ,set(actual)-set(expected),set(expected)-set(actual));coverage[key]=dict(type=typ,source=path,all_declared_components=sorted(actual),all_components_serialized=True)
 source=['''! Complete internal-transfer cache; reuse unchanged state-free words48 helpers.
module mod_phase_cache49_codec
 use iso_fortran_env,only:int64,real64,real128
 use mod_owner_words48
 use mod_phase_energy13
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_soil_energy08
 use mod_terminal_liquid_soil49
 implicit none
 private
 integer,parameter,public::PC49_OK=0,PC49_FORMAT=4941,PC49_STATE=4942
 public::encode_phase_cache49,decode_phase_cache49
contains
''']
 for key,(typ,path,schema)in types.items():
  source.append(f' subroutine write_{key}(v,q,n)\n  integer(int64),allocatable,intent(inout)::v(:)\n  type({typ}),intent(in)::q\n  integer,intent(in)::n\n')
  for name,k in schema:
   if isinstance(k,tuple):kind,rank,shape=k;line=f'call put_{kind}{rank}48(v,q%{name})'
   elif k in ['d','q','i','l','s']:line=f'call put_{k}48(v,q%{name})'
   else:line=f'call write_{k}(v,q%{name},n)'
   source.append('  '+line+'\n')
  source.append(' end subroutine\n');source.append(f' subroutine read_{key}(r,q,n)\n  type(word_reader48_t),intent(inout)::r\n  type({typ}),intent(out)::q\n  integer,intent(in)::n\n')
  for name,k in schema:
   if isinstance(k,tuple):kind,rank,shape=k;line=f'call get_{kind}{rank}48(r,q%{name},[{",".join(shape)}])'
   elif k in ['d','q','i','l','s']:line=f'q%{name}=get_{k}48(r)'
   else:line=f'call read_{k}(r,q%{name},n)'
   source.append('  '+line+'\n')
  source.append(' end subroutine\n')
 for key in ['request','ledger','ledger2','soil']:
  typ,_,schema=types[key];source.append(f' logical function arrays_{key}(q,n)result(ok)\n  type({typ}),intent(in)::q\n  integer,intent(in)::n\n  ok=.false.\n')
  for name,k in schema:
   if not isinstance(k,tuple):continue
   _,rank,shape=k;source.append(f'  if(.not.allocated(q%{name}))return\n  if(any(shape(q%{name})/=[{",".join(shape)}]))return\n')
  source.append('  ok=.true.\n end function\n')
 validation=(ROOT/'tests/nomacro_energy48/phase_codec_validation.inc').read_text()
 mapping={'terminal_phase_surface48_result_t':'terminal_liquid_soil49_result_t','TPS48_OK':'TLS49_OK',**renames}
 for word in set(re.findall(r'\b\w+\b',validation)):
  if word.startswith(('pack_cache48','encode_phase_cache48','decode_phase_cache48','request_valid48','ledger_valid48','water_valid48','pure_valid48','cache_valid48','PC48_')):mapping[word]=word.replace('48','49')
 validation=re.sub(r'\b\w+\b',lambda m:mapping.get(m[0],m[0]),validation).replace('S5PC4801','S5PC4901')
 anchor='  if(abs(q%combined_residual_j_m2)>1d-5)return';assert validation.count(anchor)==1
 validation=validation.replace(anchor,anchor+'''\n  if(.not.empty.or.q%phase%liquid_export<=0d0)return
  if(abs(q%internal_mass_residual_kg_m2)>1.e-12_real128)return
  if(abs(q%internal_enthalpy_residual_j_m2)>1.e-5_real128)return
  if(abs(real(q%soil_liquid_receive_energy_j_m2,real128)-real(q%liquid_export_energy_j_m2,real128))>1.e-5_real128)return''')
 source.append(validation);source.append('end module\n')
 dst=ROOT/'app/soil_energy49/phase_codec.f90';assert not dst.exists();dst.write_text(''.join(source),encoding='utf-8',newline='\n')
 old=(ROOT/'app/soil_energy48/codec.f90').read_bytes();s=old.decode().replace('\r\n','\n');mapping={}
 for word in set(re.findall(r'\b\w+\b',s)):
  if word.startswith(('mod_phase_bare48_codec','mod_phase_cache48_codec','mod_phase_bare_owner48','phase_bare48','encode_phase_bare48','decode_phase_bare48','validate_phase_bare48','encode_phase_cache48','decode_phase_cache48','components48','pack48','C48_','PC48_','O48_')):mapping[word]=word.replace('48','49')
 s=re.sub(r'\b\w+\b',lambda m:mapping.get(m[0],m[0]),s).replace('S5PB4801','S5PB4901')
 for i in [1,2,3]:s=s.replace('=485'+str(i),'=495'+str(i))
 dst2=ROOT/'app/soil_energy49/codec.f90';assert not dst2.exists();dst2.write_text(s,encoding='utf-8',newline='\n')
 report=dict(schema='SWAP5_ENERGY49_COMPLETE_INTERNAL_RECEIVER_CODEC_SCHEMA_V1',types=coverage,unchanged_words_helper='app/soil_energy48/words.f90',unchanged_words_sha256=H((ROOT/'app/soil_energy48/words.f90').read_bytes()),owner_codec_original_sha256=H(old),owner_codec_namespace_mapping=mapping,new_phase_codec_sha256=H(dst.read_bytes()),new_owner_codec_sha256=H(dst2.read_bytes()),model_calls=0,qualified=False)
 (ROOT/'tests/nomacro_energy49/PHASE_CODEC_SCHEMA_V1.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':generate()
