"""Actual nonzero historical root-stress bits through the production RIA weather carry component."""
from pathlib import Path
from types import SimpleNamespace
import argparse,hashlib,io,json,os,shutil,struct,subprocess,sys,time,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import ria12_detailed_weather as production
import weather_root_state as original_carry
from frost_boundary_git_archive import GitArchiveSource
SHA=lambda b:hashlib.sha256(b).hexdigest()
BASE='be576dd85e48e7d61366231c1bc5743c7238d0d7'
DRIVER='''program actual_root_carry
 use iso_fortran_env,only:int64
 use hybrid_ria12_weather_root
 use variables,only:t1900
 use MOD_re_global,only:alpwetnoddrz,alpdrynodrtz
 implicit none
 real(8)::data(3)
 integer::u
 character(2048)::path,mode
 call get_command_argument(1,path);call get_command_argument(2,mode)
 open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old',convert='little_endian');read(u)data;close(u)
 t1900=data(1);alpwetnoddrz=data(2);alpdrynodrtz=data(3)
 open(newunit=u,file='actual-state.bin',access='stream',form='unformatted',status='replace')
 call weather_root_checkpoint(u,.false.);close(u)
 alpwetnoddrz=0d0;alpdrynodrtz=0d0
 open(newunit=u,file='actual-state.bin',access='stream',form='unformatted',status='old')
 call weather_root_checkpoint(u,.true.);close(u)
 if(alpwetnoddrz/=0d0.or.alpdrynodrtz/=0d0)error stop 'Carry applied before original restore boundary'
 if(trim(mode)=='stale')t1900=t1900+1d0
 call weather_root_apply()
 if(alpwetnoddrz/=data(2).or.alpdrynodrtz/=data(3))error stop 'Actual historical root bits changed'
 write(*,'(a,3(1x,z16.16))')'ACTUAL_ORIGINAL_ROOT_CARRY_BITS',transfer(t1900,0_int64),transfer(alpwetnoddrz,0_int64),transfer(alpdrynodrtz,0_int64)
 alpwetnoddrz=0d0;alpdrynodrtz=0d0;call weather_root_apply()
 if(alpwetnoddrz/=0d0.or.alpdrynodrtz/=0d0)error stop 'Original carry applied twice'
 write(*,'(a)')'NONZERO_ORIGINAL_BITS_STAGED_RESTORE_AND_SINGLE_APPLY_PASS'
end program
'''

def main():
 p=argparse.ArgumentParser()
 for n in ['provider','input-root','build-root','output']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build_root.is_dir() and not list(a.build_root.iterdir());a.output.mkdir()
 store=GitArchiveSource(R,BASE);wm=json.loads((store/'WEATHER_TERMINAL_WINDOWS_O0_RAW_ARCHIVE.json').read_bytes());wb=(store/wm['archive']).read_bytes();assert SHA(wb)==wm['sha256']=='0dee6f4d698f37fc411e0585691f9acaba77a8c570c98333902d26bfe7e4ed9f'
 with zipfile.ZipFile(io.BytesIO(wb)) as z:
  name='hourly/trajectory/accepted-column-1-day-530.zip';cp=z.read(name);assert SHA(cp)==wm['members'][name]['sha256']
  original_report=z.read('hourly/RESULT.json');rows=[json.loads(line) for line in z.read('hourly/trajectory/daily.jsonl').splitlines()]
 with zipfile.ZipFile(io.BytesIO(cp)) as z:raw=z.read('macro.bin');envelope=json.loads(z.read('checkpoint.json'))
 assert raw[:8]==b'S5WRH001' and SHA(raw)==envelope['files']['macro.bin']
 header=struct.unpack_from('<16i',raw,len(raw)-108);values=struct.unpack_from('<5di',raw,len(raw)-44);clock,wet,dry,wetcopy,drycopy,size=values
 assert header==tuple([1,34,0,1,0,0,6,1]*2) and size==108 and (wet,dry)==(wetcopy,drycopy)==tuple(rows[529]['weather_root_memory'])
 assert clock==37786 and wet==1 and 0<dry<1
 fixture=struct.pack('<3d',clock,wet,dry);fixture_path=a.build_root/'actual-original-root-fixture.bin';fixture_path.write_bytes(fixture)
 compiler=Path(shutil.which('gfortran'));expected='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371' if os.name=='nt' else '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e';assert SHA(compiler.read_bytes())==expected
 sdk=a.provider/'build';objects=sorted(p for p in (sdk/'swap-obj').glob('*.o') if p.name!='swap_main.o')+sorted((sdk/'ttutil-obj').glob('*.o'));assert objects
 q=dict(status='RUNNING_ACTUAL_NONZERO_ORIGINAL_ROOT_CARRY_COMPONENT_NOT_HOST_QUALIFICATION',actual_source=head,optimization=a.optimization,actual_compiler_sha256=expected,actual_original_provider_PREPARED_sha256=SHA((a.provider/'PREPARED.json').read_bytes()),actual_original_SDK_objects={str(p.relative_to(a.provider)):SHA(p.read_bytes()) for p in objects},original_weather_archive_sha256=wm['sha256'],original_checkpoint_member=name,original_checkpoint_sha256=SHA(cp),original_native_sha256=SHA(raw),original_report_sha256=SHA(original_report),original_report=json.loads(original_report),actual_original_fixture_sha256=SHA(fixture),actual_original_fixture_raw_hex=fixture.hex(),original_native_source_or_roles_not_rebound=True,unit_component_only_not_new_model_forcing=True,model_executions=0,physical_model_days=0,contexts=[],canonical_admission=False)
 target=a.output/'RESULT.json';save=lambda:target.write_text(json.dumps(q,indent=2)+'\n');save()
 for case in ['hourly-cde-heat-v0','pulsed-cde-heat-v0']:
  project=SimpleNamespace(input_directory=a.input_root/case,nodes=34,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',macro=False)
  text=production.source(project);before=original_carry.source(project);old=','.join(map(str,original_carry.domain(project)));new=','.join(map(str,production.domain(project)))
  assert before.count('['+old+']')==2
  assert text==before.replace(original_carry.MODULE,production.MODULE).replace('['+old+']','['+new+']')
  root=a.build_root/case;root.mkdir();module=root/(production.MODULE+'.f90');module.write_text(text,encoding='cp1252');driver=root/'driver.f90';driver.write_text(DRIVER,encoding='cp1252');exe=root/('probe.exe' if os.name=='nt' else 'probe')
  flags=['-'+a.optimization,'-ffp-contract=off','-march=x86-64','-mtune=generic','-fcheck=all','-ffree-line-length-none'];command=[str(compiler),*flags,'-I',str(sdk/'swap-obj'),'-I',str(sdk/'ttutil-obj'),'-J',str(root),str(module),str(driver),*map(str,objects),'-o',str(exe)]
  start=time.perf_counter();child=subprocess.run(command,cwd=root,capture_output=True,timeout=60);out=a.output/case;out.mkdir();(out/'compile.stdout').write_bytes(child.stdout);(out/'compile.stderr').write_bytes(child.stderr);child.check_returncode();runs=[]
  for mode in ['positive','stale']:
   work=root/mode;work.mkdir();child=subprocess.run([str(exe),str(fixture_path),mode],cwd=work,capture_output=True,timeout=20);(out/(mode+'.stdout')).write_bytes(child.stdout);(out/(mode+'.stderr')).write_bytes(child.stderr)
   if mode=='positive':
    child.check_returncode();assert not child.stderr;bits=next(v.split()[1:] for v in child.stdout.splitlines() if v.startswith(b'ACTUAL_ORIGINAL_ROOT_CARRY_BITS '));assert [int(v,16) for v in bits]==list(struct.unpack('<3Q',fixture))
   else:assert child.returncode!=0 and b'Stale hourly root stress restoration' in child.stderr
   state=(work/'actual-state.bin').read_bytes();assert len(state)==108 and state[:64]==struct.pack('<16i',*(production.domain(project)*2)) and state[64:104]==struct.pack('<5d',clock,wet,dry,wet,dry)
   runs.append(dict(mode=mode,returncode=child.returncode,state_sha256=SHA(state),stdout_sha256=SHA(child.stdout),stderr_sha256=SHA(child.stderr)))
  q['contexts'].append(dict(case=case,domain=production.domain(project),actual_generated_source_sha256=SHA(module.read_bytes()),actual_driver_sha256=SHA(driver.read_bytes()),actual_executable_sha256=SHA(exe.read_bytes()),literal_original_carry_body_preserved_except_module_and_typed_header=True,compile_command=command,seconds=time.perf_counter()-start,runs=runs));save()
 assert fixture_path.read_bytes()==fixture and git('rev-parse','HEAD').decode().strip()==head
 q['status']='TWO_ACTUAL_ORIGINAL_NONZERO_ROOT_CARRY_DOMAINS_STAGED_NATIVE_COLD_SINGLE_APPLY_AND_STALE_CLOCK_REFUSAL_PASS_NOT_HOST_QUALIFICATION';save();print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
