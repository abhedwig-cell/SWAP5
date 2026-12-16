"""Independent actual-object thermal native pointwise laws and literal decay A reads."""
from decimal import Decimal,localcontext
import hashlib,io,json,math,struct,zipfile
from coefficient55_checkpoint_science import native_records
from mean7_constituents61_native_law_science import densities
from mean7_constituents61_archive_science import scalar,geometry
from mean7_constituents61_module_science import input_values
from mean7_constituents61_chemical_state import parent,PARENT
H=lambda b:hashlib.sha256(b).hexdigest()
def native_law(witness,native,end,inputs,row):
 n=struct.unpack_from('<i',witness)[0];assert n==34 and len(witness)==4+24*n
 theta,widths,temperature=[struct.unpack_from('<34d',witness,4+8*n*i) for i in range(3)]
 assert all(math.isfinite(v) for v in (*theta,*widths,*temperature)) and all(v>0 for v in (*theta,*widths)) and widths==geometry(inputs['Kavg_Szymkiewicz_0001_0034.unf'])
 water=abs(math.fsum(t*d for t,d in zip(theta,widths))-row['stock_end_cm'][0]);assert water<=1e-10
 records=native_records(end);integer=lambda i:struct.unpack('<i',records[i])[0];assert integer(2)==n and integer(5)==0
 at=6;evaporation=integer(at);assert evaporation in (0,1,2);at+=1+(1 if evaporation==1 else 2 if evaporation==2 else 0)
 assert integer(at)==0 and integer(at+1)==1 and struct.unpack('<34d',records[at+2])==temperature
 kind=integer(at+3);assert kind==int(scalar(inputs['swap.swp'],'SWSOLU')) and kind in (0,1,2)
 result=dict(water_volume_error_cm=water,restored_temperature_bitexact_to_original_saved_TSOIL=True,temperature_min_C=min(temperature),temperature_max_C=max(temperature),nodes=n,actual_original_thermal_witness_sha256=H(witness))
 if kind==0:assert native[:8]==b'S5WMT060';return dict(result,status='INDEPENDENT_NATIVE_WATER_AND_ORIGINAL_TEMPERATURE_LAW_PASS')
 dissolved=struct.unpack('<34d',records[at+4]);assert all(math.isfinite(v) and v>=0 for v in dissolved)
 with localcontext() as ctx:
  ctx.prec=80;F=Decimal.from_float
  if kind==1:
   assert native[:8]==b'S5MCT061';conserved=struct.unpack_from('<36d',native,48)[:n];layers=struct.unpack('<34i',native_records(inputs['Kavg_Szymkiewicz_0001_0034.unf'])[1]);rho=densities(inputs['swap.swp']);sorption=scalar(inputs['swap.swp'],'SWSP')==1;kf=input_values(inputs['swap.swp'],'KF') if sorption else [0.,0.];exponent=scalar(inputs['swap.swp'],'FREXP') if sorption else 1.;cref=scalar(inputs['swap.swp'],'CREF') if sorption else 1.
   errors=[abs(F(t)*F(c)+F(rho[lay-1])*F(kf[lay-1])*F(cref)*(F(c)/F(cref))**F(exponent)-F(m))*F(dz) for t,c,m,dz,lay in zip(theta,dissolved,conserved,widths,layers)];l1=sum(errors);assert l1<=Decimal('1e-10')
   return dict(result,status='INDEPENDENT_THERMAL_NATIVE_ORIGINAL_THETA_CML_CMSY_FREUNDLICH_NODE_LAW_PASS',integrated_absolute_constitutive_error_mg_cm2=str(l1),CDE_sorption=sorption)
  assert native[:8]==b'S5MAT061';cache=40+16*(n+24);method=int(scalar(inputs['swap.dra'],'DRAMET'));levels=int(scalar(inputs['swap.dra'],'NRLEVS')) if method==3 else 1;offset=len(native)-332-cache-(8*(3*n+41+levels)+20);amount=struct.unpack_from('<34d',native,offset);stock=row['age_state_cm_day'][:3];limit=8192*2**-52*max(1.,*map(abs,stock));errors=[abs(F(t)*F(c)-F(m))*F(dz) for t,c,m,dz in zip(theta,dissolved,amount,widths)];assert all(e<=F(limit) for e in errors)
  return dict(result,status='INDEPENDENT_THERMAL_NATIVE_ORIGINAL_THETA_AGEML_AGEMSY_NODE_LAW_PASS',maximum_node_AGE_law_error_cm_day=str(max(errors)),integrated_AGE_error_additional_metric=str(sum(errors)),owning_node_scaled_limit_unchanged=limit)

def observe(a,inp,opt,name,build,probe_build):
 pp='actual-primary/'+opt;np='actual-native-temperature/'+opt;bp='actual-primary-builds/'+build+'/bundle';wb='actual-readonly-main-builds/'+probe_build;qraw=a.get(np+'/RESULT.json');q=json.loads(qraw);br=a.get(bp+'/BUILD.json');identity=json.loads(br)['identity'];assert q['status']=='REAL_ORIGINAL_RESTORED_NATIVE_THETA_DZ_TEMPERATURE_READ_ONLY_WITNESS_PASS_ZERO_MODEL_DAYS' and q['actual_BUILD_sha256']==H(br) and q['physical_model_days']==0 and q['native_initializations']==3 and q['Fortran_compiler_commands']==2
 original=a.get(bp+'/swap_main.f90');changed=a.get(np+'/readonly-theta-main.f90');text=changed.decode('cp1252').replace('\r\n','\n');grid='use MOD_grid, only: numnod';variables='use Variables, only: t1900, flrunend, h, gwl, qbot';thermal=variables+',theta\nuse MOD_SoilTemperature,only:tsoil'
 block="   block\n      integer::witness_unit\n      open(newunit=witness_unit,file='native-theta-dz-temperature-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      write(witness_unit)numnod,theta(1:numnod),dz(1:numnod),tsoil(1:numnod)\n      close(witness_unit)\n   end block\n"
 assert text.count(block)==text.count(grid+',dz')==text.count(thermal)==1 and text.replace(block,'',1).replace(grid+',dz',grid,1).replace(thermal,variables,1)==original.decode('cp1252').replace('\r\n','\n')
 assert H(original)==q['source_inverse']['original_raw_sha256']==identity['donor_generated']['swap_main.f90'] and H(changed)==q['source_inverse']['probe_sha256'];assert H(a.get(wb+'/readonly-main.o'))==q['probe_object_sha256'] and H(a.get(wb+'/readonly-theta.exe'))==q['probe_executable_sha256']
 for n,pin in q['actual_linked_objects'].items():
  path='original-provider/swap-obj/'+n if n in identity['donor_objects'] else bp+'/'+n;assert H(a.get(path))==pin['sha256']
 assert H(a.get('original-provider/ttutil-obj/libttutil.a'))==identity['ttutil_library']
 for cmd in q['commands']:
  role=cmd['role'];assert cmd['returncode']==(100 if role.startswith('native-day-') else 0)
  for tail in ('stdout','stderr'):assert H(a.get(np+'/'+role+'.'+tail))==cmd[tail+'_sha256']
  if role.startswith('native-day-'):assert b'HYBRID_READY' in a.get(np+'/'+role+'.stdout') and b'HYBRID_DAY_RETURN' not in a.get(np+'/'+role+'.stdout')
 inputs={n:inp.get('actual-inputs/'+name+'/'+n) for n in json.loads(br)['inputs']};results=[]
 for item in q['observations']:
  day=item['day'];origin=a.get(pp+'/trajectory/accepted-column-1-day-'+str(day)+'.zip');assert H(origin)==item['original_checkpoint_sha256'];w=a.get(np+'/day-'+str(day)+'/original/native-theta-dz-temperature-witness.bin');assert H(w)==item['native_theta_dz_sha256'] and len(w)==item['native_theta_dz_bytes']
  with zipfile.ZipFile(io.BytesIO(origin)) as z:native=z.read('macro.bin');end=z.read('result.end');receipt=json.loads(z.read('checkpoint.json'))['receipt']
  assert a.get(np+'/day-'+str(day)+'/origin/macro.bin')==native and a.get(np+'/day-'+str(day)+'/origin/result.end')==end;results.append(dict(day=day,**native_law(w,native,end,inputs,receipt)))
 assert [v['day'] for v in results]==[1,2,4]
 return dict(name=name,optimization=opt,status='INDEPENDENT_ACTUAL_MODEL_OBJECT_THERMAL_NATIVE_POINTWISE_LAWS_AND_WHOLE_READONLY_MAIN_INVERSE_PASS',actual_model_source=q['actual_model_producer'],actual_probe_source=q['actual_observer'],actual_BUILD_sha256=H(br),linked_object_bytes_independently_read=len(q['actual_linked_objects']),observations=results,compiler_executions=0,model_executions=0)

def module(a,opt):
 prefix='actual-component-A/'+opt;q=json.loads(a.get(prefix+'/RESULT.json'));assert q['status']=='SIX_HUNDRED_LITERAL_ORIGINAL_CDE_TEMPERATURE_MOISTURE_SORPTION_DECAY_COMPONENT_CASES_DECIMAL80_PASS' and q['physical_model_days']==0 and q['selected_cases']==600
 production=a.get(prefix+'/actual-production-solute.f90');original=parent(production.decode('cp1252'));assert H(original.encode('cp1252'))==q['whole_original_CDE_inverse_sha256']==PARENT;block=original.split('! ---          solute decomposition',1)[1].split('! ---          solute uptake by plant roots',1)[0];driver=a.get(prefix+'/literal-original-decay.f90');assert block.encode('cp1252') in driver and H(block.encode('cp1252'))==q['literal_original_equation_block_sha256'];assert H(a.get('actual-component-builds/'+opt+'/literal-original-decay.o'))==q['object_sha256'] and H(a.get('actual-component-builds/'+opt+'/literal-original-decay.exe'))==q['executable_sha256']
 for cmd in q['commands']:
  assert cmd['returncode']==0
  for tail in ('stdout','stderr'):assert H(a.get(prefix+'/'+cmd['role']+'.'+tail))==cmd[tail+'_sha256']
 seen=set();maxloss=Decimal(0)
 with localcontext() as ctx:
  ctx.prec=80;eps=Decimal(2)**-52
  for line in a.get(prefix+'/component.stdout').decode().splitlines():
   f=line.split();assert len(f)==21;number,heat,mode=map(int,f[:3]);x=list(map(float,f[3:]));v=list(map(Decimal.from_float,x));gamma,temp,theta,rtheta,bexp,cml,cref,frexp,bk,decpot,dt,dz=v[:12];key=(heat,mode,x[0],x[1],x[2]);assert key not in seen;seen.add(key)
   multiplier=(gamma*(min(temp,Decimal(35))-20)).exp() if heat else Decimal(0);wet=min(Decimal(1),(theta/rtheta)**bexp);rate=decpot*multiplier*wet;transfer=rate*(theta*cml+bk*(cml/cref)**frexp);loss=transfer*dt*dz
   for got,want in zip(v[12:],[multiplier,wet,rate,transfer,loss,loss]):assert abs(got-want)<=128*eps*max(abs(want),Decimal('1e-300'))
   maxloss=max(maxloss,abs(v[-1]-loss));assert abs(v[-1]-loss)<=Decimal('1e-10')
 assert len(seen)==600 and {v[0] for v in seen}=={0,1} and {v[1] for v in seen}=={0,1} and {v[2] for v in seen}=={0.,.05,.5} and {v[3] for v in seen}=={-50.,-10.,0.,10.,19.5,20.,34.9,35.,35.1,50.} and {v[4] for v in seen}=={0.,.01,.15,.3,.45}
 return dict(optimization=opt,status='INDEPENDENT_GIT_SIX_HUNDRED_ORIGINAL_THERMAL_DECAY_BLOCK_CASES_PASS',actual_production_original_CDE_inverse_sha256=PARENT,cases=600,integrated_decay_roundoff_max_mg_cm2=str(maxloss),full_model_execution_claimed=False)
