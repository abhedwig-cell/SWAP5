"""Explicit complete phase-cache schema; generation runs no physical model."""
import json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[2]
# Kind, rank and exact shape are independent of compiler-private descriptors.
REQUEST_ARRAYS={'phase':('i',1,['3']),'cp':('d',1,['3']),'href':('d',1,['3']),'t0':('d',1,['1']),'t1':('d',1,['1']),'solid':('d',1,['1']),'m0':('d',2,['3','1']),'m1':('d',2,['3','1']),'face':('d',2,['3','2']),'source_in':('d',2,['3','1']),'source_out':('d',2,['3','1']),'source_t':('d',2,['3','1']),'boundary_t':('d',2,['3','2']),'transfer':('d',3,['3','3','1']),'conduction':('d',1,['2']),'heat':('d',1,['1']),'inventory_known':('l',2,['3','1']),'source_t_known':('l',2,['3','1']),'boundary_t_known':('l',2,['3','2']),'solid_known':('l',1,['1']),'conduction_known':('l',1,['2']),'heat_known':('l',1,['1']),'transfer_known':('l',1,['1'])}
LEDGER_ARRAYS={'mass_residual':('d',2,['3','1']),'phase_column':('d',1,['3']),'energy_residual':('d',1,['1']),'u0':('d',1,['1']),'u1':('d',1,['1']),'phase_energy_face':('d',2,['3','2']),'net_energy':('d',1,['1'])}
SOIL_ARRAYS={name:('d',1,[size]) for name,size in [('temperature','n'),('conductive_energy','n+1'),('water_energy','n+1'),('gas_energy','n+1'),('cell_storage_change','n'),('cell_external_energy','n'),('cell_residual','n')]}
def fields(kind,names):return[(name,kind) for name in names.split()]
def arrays(rows):return[(name,(kind,rank,shape))for name,(kind,rank,shape)in rows.items()]
TYPES={
 'water':('pure_water31_state_t','src/process/mod_pure_water_phase31.f90',fields('d','liquid ice temperature')),
 'state':('open_water33_state_t','src/process/mod_open_water_phase33.f90',[('water','water'),('temperature_available','l')]),
 'request':('phase_energy13_request_t','src/process/mod_phase_energy13.f90',fields('d','tref tmin tmax')+fields('l','properties_available')+fields('i','conduction_role solid_role')+fields('s','phase_owner conduction_owner')+arrays(REQUEST_ARRAYS)),
 'ledger':('phase_energy13_result_t','src/process/mod_phase_energy13.f90',fields('i','status')+fields('l','evaluated admissible phase_equilibrium_qualified whole_swap_energy_qualified')+fields('d','water_column dry_gas_column energy_column')+arrays(LEDGER_ARRAYS)),
 'pure':('pure_water31_result_t','src/process/mod_pure_water_phase31.f90',fields('i','status')+fields('l','evaluated candidate_available soil_freezing_curve_qualified whole_swap_energy_qualified')+[('candidate','water'),('ledger','ledger')]),
 'open':('open_water33_result_t','src/process/mod_open_water_phase33.f90',fields('i','status parent_status completed_stages')+fields('l','candidate_available export_available')+[('candidate','state'),('mixed','water'),('after_sublimation','water'),('heated','water')]+fields('d','liquid_export liquid_export_t vapor_export vapor_export_t full_mass_residual full_energy_residual allocated_sublimation_heat remaining_heat mix_reference_mass mix_reference_heat')+[(x+'_request','request')for x in ['mix','sublimation','drain']]+[(x+'_ledger','ledger')for x in ['mix','sublimation','drain']]+[('mix_inverse','pure'),('thermal_inverse','pure')]),
 'soil':('soil_energy08_result_t','src/process/mod_soil_energy08.f90',fields('i','status')+fields('l','produced complete_for_soil_contract full_swap_energy_complete top_temperature_constrained')+fields('d','top_reaction_energy storage_change external_energy residual')+arrays(SOIL_ARRAYS)),
 'cache':('terminal_phase_surface48_result_t','src/process/mod_terminal_phase_surface48.f90',fields('i','status initial_calls soil_calls phase_calls scalar_iterations last_initial_status last_soil_status last_phase_status')+fields('l','produced whole_swap_energy_qualified interface_temperature_available empty_phase_after external_receiver_validated')+fields('d','interface_temperature_c phase_heat_used_j_m2')+fields('q','water_residual_kg_m2 phase_source_closure_j_m2')+[('soil','soil'),('phase','open')]+fields('d','contact_temperature_used contact_into_phase_j_m2 contact_law_residual_j_m2 heat_rounding_residual_j_m2 incoming_phase_energy_j_m2 vapor_export_energy_j_m2 liquid_export_energy_j_m2 external_phase_energy_j_m2 soil_inventory_change_j_m2 phase_inventory_change_j_m2 external_soil_energy_j_m2 external_phase_heat_j_m2 combined_residual_j_m2 absorbed_shortwave_j_m2 absorbed_longwave_j_m2 outgoing_longwave_j_m2 sensible_air_j_m2 atmosphere_law_residual_j_m2 combined_temperature_law_residual_j_m2'))}
def declared(path,typename):
 text=(ROOT/path).read_text();body=re.search(r'^\s*type\s*,\s*public\s*::\s*'+typename+r'\s*\n(.*?)^\s*end type',text,re.M|re.S|re.I).group(1);names=[]
 for line in body.splitlines():
  if '::'not in line:continue
  right=line.split('::',1)[1].split('!',1)[0];level=0;start=0;pieces=[]
  for i,c in enumerate(right):
   if c in '([':level+=1
   if c in ')]':level-=1
   if c==','and not level:pieces.append(right[start:i]);start=i+1
  pieces.append(right[start:]);names +=[re.match(r'\s*(\w+)',p).group(1).lower()for p in pieces]
 return names
def generate():
 REQUEST_ARRAYS['inventory_known']=('l',2,['3','2'])
 # TYPES was constructed above: update the matching explicit schema too.
 TYPES['request'][2][:]=[(name,REQUEST_ARRAYS[name] if name in REQUEST_ARRAYS else kind) for name,kind in TYPES['request'][2]]
 coverage={}
 for name,(typ,path,schema)in TYPES.items():
  actual=declared(path,typ);expected=[n for n,_ in schema];assert len(expected)==len(set(expected))and set(expected)==set(actual),(typ,set(actual)-set(expected),set(expected)-set(actual));coverage[typ]=dict(source=path,all_declared_components=sorted(actual),all_components_serialized=True)
 wordpath=ROOT/'app/soil_energy48/words.f90';base=wordpath.read_text().split(' ! BEGIN_GENERATED_ARRAY_ROUTINES')[0].removesuffix('end module\n');base=base.replace(' ! Array routines are generated from the explicit codec schema below.\n','');out=[base,' ! BEGIN_GENERATED_ARRAY_ROUTINES\n']
 for kind,rank in [('d',1),('d',2),('d',3),('l',1),('l',2),('i',1)]:
  typ={'d':'real(real64)','l':'logical','i':'integer'}[kind];dims=','.join(':'for _ in range(rank));name=kind+str(rank);values='reshape(x,[size(x)])'if rank>1 else'x';convert={'d':f'transfer({values},[0_int64],size(x))','l':f'merge(1_int64,0_int64,{values})','i':f'int({values},int64)'}[kind];shape='int(shape(x),int64)'if rank>1 else'int(size(x),int64)'
  out.append(f''' subroutine put_{name}48(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  {typ},allocatable,intent(in)::x({dims})
  call put_l48(v,allocated(x))
  if(allocated(x))v=[v,{shape},{convert}]
 end subroutine
 subroutine get_{name}48(r,x,expected)
  type(word_reader48_t),intent(inout)::r
  {typ},allocatable,intent(out)::x({dims})
  integer,intent(in)::expected({rank})
  integer::shape_({rank}),i,n
  {typ},allocatable::flat(:)
  logical::exists
  exists=get_l48(r);if(.not.r%ok.or..not.exists)return
  do i=1,{rank}
   shape_(i)=get_i48(r)
  enddo
  if(.not.r%ok)return
  if(any(shape_/=expected).or.any(shape_<1).or.any(shape_>1001))then
   r%ok=.false.;return
  endif
  n=product(shape_);if(.not.need48(r,n))return
  allocate(flat(n))
  do i=1,n
   flat(i)=get_{kind}48(r)
  enddo
  if(.not.r%ok)return
  allocate(x({','.join('shape_('+str(i)+')'for i in range(1,rank+1))}))
  x={('reshape(flat,shape_)'if rank>1 else'flat')}
 end subroutine
''')
 out.append('end module\n');wordpath.write_text(''.join(out),encoding='utf-8',newline='\n')
 source=['''! Generated complete cache schema; no physical model, files or SAVE state.
module mod_phase_cache48_codec
 use iso_fortran_env,only:int64,real64,real128
 use mod_owner_words48
 use mod_phase_energy13
 use mod_pure_water_phase31
 use mod_open_water_phase33
 use mod_soil_energy08
 use mod_terminal_phase_surface48
 implicit none
 private
 integer,parameter,public::PC48_OK=0,PC48_FORMAT=4841,PC48_STATE=4842
 public::encode_phase_cache48,decode_phase_cache48
contains
''']
 for key,(typ,path,schema)in TYPES.items():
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
  typ,_,schema=TYPES[key]
  source.append(f' logical function arrays_{key}(q,n)result(ok)\n  type({typ}),intent(in)::q\n  integer,intent(in)::n\n  ok=.false.\n')
  for name,k in schema:
   if not isinstance(k,tuple):continue
   _,rank,shape=k
   source.append(f'  if(.not.allocated(q%{name}))return\n  if(any(shape(q%{name})/=[{",".join(shape)}]))return\n')
  source.append('  ok=.true.\n end function\n')
 source.append((ROOT/'tests/nomacro_energy48/phase_codec_validation.inc').read_text());source.append('end module\n');(ROOT/'app/soil_energy48/phase_codec.f90').write_text(''.join(source),encoding='utf-8',newline='\n');(ROOT/'tests/nomacro_energy48/PHASE_CODEC_SCHEMA_V1.json').write_text(json.dumps(dict(schema='SWAP5_ENERGY48_PHASE_CACHE_COMPLETE_WORD_SCHEMA_V1',types=coverage,model_calls=0,compiler_calls=0),indent=2)+'\n',encoding='utf-8',newline='\n');print({'complete_types':len(coverage),'phase_codec_lines':len(''.join(source).splitlines())})
# Pure-water31's closed inverse owns LIQUID+ICE (two phases), whereas the
# open33 ledgers own LIQUID+VAPOR+ICE (three). Preserve both exact layouts.
TYPES['ledger2']=(TYPES['ledger'][0],TYPES['ledger'][1],[(name,(kind[0],kind[1],['2' if x=='3' else x for x in kind[2]])) if isinstance(kind,tuple) else(name,kind) for name,kind in TYPES['ledger'][2]])
TYPES['pure'][2][:]=[(name,'ledger2' if name=='ledger' else kind)for name,kind in TYPES['pure'][2]]
if __name__=='__main__':generate()
