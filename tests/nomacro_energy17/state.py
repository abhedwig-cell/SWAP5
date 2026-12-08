"""Actual evolving pond-state trial, byte codec, rollback and independent trajectory."""
import argparse,copy,hashlib,importlib.util,json,math,os,shutil,struct,subprocess,time,zlib
from pathlib import Path
spec=importlib.util.spec_from_file_location('pond17_component',Path(__file__).with_name('run.py'));component=importlib.util.module_from_spec(spec);spec.loader.exec_module(component)
ROOT=component.ROOT;H=lambda b:hashlib.sha256(b).hexdigest()
TARGET=[.1,.25,.25,0.,.05,0.];RAIN=[.1,.15,.01,0.,.05,0.];EVAP=[0.,0.,.01,0.,0.,0.];RUNOFF=[0.,0.,0.,0.,0.,.05]
def encoded(depth,temp):
    b=b'S5PE1701'+struct.pack('<dd',depth,temp);return b+struct.pack('<I',zlib.crc32(b))

def source():
    fixture=component.cases()[0]['finite-heating'];src=component.driver([('base',fixture)])
    src=src.replace('use mod_pond_surface_energy17\n','use mod_pond_surface_energy17\nuse mod_pond_heat_state17\n')
    anchor='character(len=:),allocatable::before,after\n'
    declarations='''type(pond_heat17_state_t)::committed,candidate,cold_state,cold_next,decoded
type(pond_surface17_result_t)::warm_result,cold_result
type(pond_surface17_forcing_t)::bad,good
integer(int8),allocatable::saved(:),packed(:),copied(:),malformed(:)
integer::j,step,status,u,bytes_n,expected,check
real(8)::v1(6),rain(6),evap(6),runoff(6),expected_depth
character(64)::name
'''
    src=src.replace('use iso_fortran_env,only:int64','use iso_fortran_env,only:int64,int8')
    src=src.replace(anchor,anchor+declarations)
    extra='''
v1=[.1d0,.25d0,.25d0,0d0,.05d0,0d0]
rain=[.1d0,.15d0,.01d0,0d0,.05d0,0d0];evap=[0d0,0d0,.01d0,0d0,0d0,0d0]
runoff=[0d0,0d0,0d0,0d0,0d0,.05d0]
call initialize_pond_heat17(.2d0,14d0,.false.,candidate,status)
if(status/=P17_STATE.or.candidate%initialized)error stop 'MISSING_INITIAL_TEMPERATURE'
call initialize_pond_heat17(0d0,0d0,.false.,committed,status)
if(status/=P17_OK)error stop 'EMPTY_INITIAL_STATE'
cold_state=committed
call pack_pond_heat17(committed,saved,status)
if(status/=P17_OK)error stop 'INITIAL_PACK'
open(newunit=u,file='native-0.bin',access='stream',form='unformatted',status='replace');write(u)saved;close(u)
do step=1,6
 f%pond0=committed%depth_cm;f%pond1=v1(step)
 f%pond_temperature0=999d0;f%initial_temperature_available=.false.
 f%rain=rain(step);f%evaporation=evap(step);f%runoff=runoff(step)
 f%radiation=40d0;f%air_contact=2d0;f%air_temperature=20d0
 r%water0=r%water1;r%water_face=0d0
 r%water_face(1)=f%pond0-f%pond1+f%rain-f%evaporation-f%runoff
 r%water1=r%water0;r%water1(1)=r%water0(1)+r%water_face(1)/r%dz(1)
 r%gas_in=max(r%dz*(r%water0-r%water1),0d0)
 r%gas_out=max(r%dz*(r%water1-r%water0),0d0)
 before=capture();good=f;bad=f;bad%pond1=bad%pond1+.01d0
 call trial_pond_heat17(r,bad,committed,candidate,out,status)
 if(status/=E17_MASS.or.candidate%initialized.or.out%produced)error stop 'LATE_MASS_REFUSAL'
 call pack_pond_heat17(committed,packed,status)
 if(status/=P17_OK.or.any(saved/=packed))error stop 'REJECT_CHANGED_COMMITTED_STATE'
 call trial_pond_heat17(r,good,committed,candidate,warm_result,status)
 if(status/=P17_OK.or..not.warm_result%produced)error stop 'VALID_DIRECT_RETRY'
 call restore_pond_heat17(saved,committed%depth_cm,cold_state,status)
 if(status/=P17_OK)error stop 'COLD_RESTORE'
 call trial_pond_heat17(r,good,cold_state,cold_next,cold_result,status)
 if(status/=P17_OK.or..not.cold_result%produced)error stop 'COLD_TRIAL'
 if(any(transfer(warm_result%soil%temperature,[0_int64],size(r%dz))/=transfer(cold_result%soil%temperature,[0_int64],size(r%dz))))error stop 'COLD_SOIL_NOT_EXACT'
 call pack_pond_heat17(candidate,packed,status);call pack_pond_heat17(cold_next,copied,check)
 if(status/=P17_OK.or.check/=P17_OK.or.any(packed/=copied))error stop 'COLD_POND_NOT_EXACT'
 after=capture();if(before/=after)error stop 'REQUEST_MUTATION'
 committed=candidate;saved=packed
 write(name,'(a,i0,a)')'native-',step,'.bin'
 open(newunit=u,file=trim(name),access='stream',form='unformatted',status='replace');write(u)saved;close(u)
 write(*,'(a,1x,i0,1x,*(es26.17e3,1x))')'STEP',step,committed%depth_cm,committed%temperature_c, &
  warm_result%surface_temperature,warm_result%pond_storage_change,warm_result%surface_energy_residual, &
  warm_result%combined_energy_residual,warm_result%soil%temperature
 r%temperature0=warm_result%soil%temperature
end do
! Full uninitialized and foreign hydrological depth state guards.
candidate=pond_heat17_state_t()
call trial_pond_heat17(r,f,candidate,decoded,out,status)
if(status/=P17_STATE.or.decoded%initialized.or.out%produced)error stop 'UNINITIALIZED_STATE'
f%pond0=.01d0
call trial_pond_heat17(r,f,committed,decoded,out,status)
if(status/=P17_DEPTH.or.decoded%initialized.or.out%produced)error stop 'FOREIGN_PRIOR_DEPTH'
open(newunit=u,file='valid-depths.txt',status='old')
do j=1,32
 read(u,*)expected_depth
 write(name,'(a,i0,a)')'valid-',j,'.bin'
 call read_valid(trim(name),expected_depth)
end do
close(u)
do j=1,8
 write(name,'(a,i0,a)')'bad-',j,'.bin'
 open(newunit=u,file=trim(name),access='stream',form='unformatted',status='old')
 inquire(unit=u,size=bytes_n);allocate(malformed(bytes_n));read(u)malformed;close(u)
 call restore_pond_heat17(malformed,0d0,decoded,status)
 if(j<=3)then
  expected=P17_CODEC
 else if(j==8)then
  expected=P17_DEPTH
 else
  expected=P17_STATE
 endif
 if(status/=expected.or.decoded%initialized)then
  write(*,*)'BAD_CODEC_DIAGNOSTIC',j,status,expected,decoded%initialized,decoded%depth_cm,decoded%temperature_c
  error stop 'BAD_CODEC_ACCEPTED'
 endif
 call restore_pond_heat17(saved,committed%depth_cm,decoded,status)
 if(status/=P17_OK)error stop 'POST_REFUSAL_CODEC_RETRY'
 call pack_pond_heat17(decoded,copied,status)
 if(status/=P17_OK.or.any(saved/=copied))error stop 'POST_REFUSAL_NATIVE_CHANGED'
 deallocate(malformed)
end do
write(*,*)'POND_STATE_TRIAL_CODEC_ROLLBACK_AND_COLD_PASS'
'''
    sub='''subroutine read_valid(path,depth)
character(*),intent(in)::path
real(8),intent(in)::depth
integer::unit,code
integer(int8)::data(28)
integer(int8),allocatable::roundtrip(:)
type(pond_heat17_state_t)::state
open(newunit=unit,file=path,access='stream',form='unformatted',status='old')
read(unit)data;close(unit)
call restore_pond_heat17(data,depth,state,code)
if(code/=P17_OK.or..not.state%initialized)error stop 'INDEPENDENT_VALID_CODEC_REFUSED'
call pack_pond_heat17(state,roundtrip,code)
if(code/=P17_OK.or.any(data/=roundtrip))error stop 'INDEPENDENT_VALID_CODEC_NOT_EXACT'
end subroutine
'''
    return src.replace('contains\nfunction capture()',extra+'\ncontains\n'+sub+'function capture()',1)

def run(output,base,opt):
    output.mkdir(exist_ok=False);start=time.monotonic();record=json.loads((base/'RESULT.json').read_text(encoding='utf8'))
    assert record['optimization']==opt
    for path,pin in record['source_sha256'].items():assert H((ROOT/path).read_bytes())==pin
    compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==record['compiler_sha256']
    valid=encoded(0.,0.);bad=[valid[:-1],b'X'+valid[1:],valid[:12]+bytes([valid[12]^1])+valid[13:],encoded(.1,float('nan')),encoded(-.1,1.),encoded(.1,-1.),encoded(0.,1.),encoded(.1,10.)]
    for i,b in enumerate(bad,1):(output/('bad-'+str(i)+'.bin')).write_bytes(b)
    depths=[i*.013 for i in range(1,33)]
    for i,depth in enumerate(depths,1):(output/('valid-'+str(i)+'.bin')).write_bytes(encoded(depth,7.+i*.379))
    (output/'valid-depths.txt').write_text('\n'.join(format(d,'.17g') for d in depths)+'\n',encoding='ascii')
    (output/'state-driver.f90').write_text(source(),encoding='utf8')
    unit=ROOT/'src/process/mod_pond_heat_state17.f90';flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    for path in (unit,output/'state-driver.f90'):
        cmd=[str(compiler),*flags,'-I',str(base),'-I',str(output),'-J',str(output),'-c',str(path)];commands.append(cmd)
        q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(path.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,q.stderr
    objects=[base/(Path(p).stem+'.o') for p in component.SOURCES]+[output/'mod_pond_heat_state17.o',output/'state-driver.o']
    binary=output/('state-driver.exe' if os.name=='nt' else 'state-driver');cmd=[str(compiler),*flags,*map(str,objects),'-o',str(binary)];commands.append(cmd)
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=45);(output/'run.stdout').write_bytes(q.stdout);(output/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    rows=[row.split() for row in q.stdout.decode().splitlines() if row.startswith('STEP')];assert len(rows)==6
    c=copy.deepcopy(component.cases()[0]['finite-heating']);c.update(pond0=0.,pond1=0.,pond_temperature0=0.);reports=[]
    for step,row in enumerate(rows,1):
        values=list(map(float,row[2:]));depth,temp,ts,storage,pond,combined=values[:6];soil=values[6:]
        assert int(row[1])==step and depth==TARGET[step-1]
        b=(output/('native-'+str(step)+'.bin')).read_bytes();assert b==encoded(depth,temp)
        assert len(b)==28 and struct.unpack('<I',b[24:])[0]==zlib.crc32(b[:24])
        if depth==0:assert temp==0.
        else:assert temp==ts
        c.update(pond1=depth,rain=RAIN[step-1],evaporation=EVAP[step-1],runoff=RUNOFF[step-1],radiation=40.,air_contact=2.,air_temperature=20.)
        c['water_face']=[c['pond0']-depth+c['rain']-c['evaporation']-c['runoff'],0.,0.,0.];component.old.close_water(c)
        obs=component.oracle(c,soil,ts);assert abs(pond)<=1e-9 and abs(combined)<=1e-9
        obs.update(native_sha256=H(b),depth_cm=depth,temperature_C=temp);reports.append(obs)
        c.update(pond0=depth,pond_temperature0=temp,temperature0=soil,water0=c['water1'][:])
    result=dict(status='OWNED_POND_STATE_NATIVE_BYTES_EXACT_COLD_AND_INTERNAL_ROLLBACK_LOCAL_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,compiler_sha256=H(compiler.read_bytes()),compiled_new_production_units=1,reused_unchanged_production_units=5,reused_source=record['actual_source'],reused_object_sha256={p.name:H(p.read_bytes()) for p in objects[:5]},new_source_sha256=H(unit.read_bytes()),commands=commands,trajectory_steps=6,late_mass_refusals_and_direct_retries=6,exact_cold_codec_steps=6,independent_valid_codec_cases=32,malformed_native_refusals=8,missing_or_foreign_state_refusals=3,codec_bytes=28,independent_canonical_struct_crc_bytes=True,observations=reports,wall_seconds=time.monotonic()-start,full_original_project_native_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('observations','commands','reused_object_sha256')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--base',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.base.resolve(),a.opt)
