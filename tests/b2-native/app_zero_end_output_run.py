"""Output-only real app extraction; first eight prior columns stay word exact."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='468b8b513b9eb5ace085cb6c0f13012672434dc0'
NAMES=['zero_end_phase_throughflow_evaluations','zero_end_phase_throughflow_used','zero_end_phase_throughflow_ice_mm','zero_end_phase_throughflow_heat_j_m2']
def tail(s):
 lines=s.splitlines();start=next(i for i,l in enumerate(lines) if l.strip().startswith('result%joint_surface_attempts,'));parts=[]
 for line in lines[start:]:
  parts.append(line.strip().rstrip('&').strip())
  if not line.rstrip().endswith('&'):break
 return ''.join(parts)
def run(out,opt):
 out.mkdir(parents=True,exist_ok=True);key='app/b2_native/vegetation_column.f90'
 old=subprocess.check_output(['git','show',BASE+':'+key],cwd=ROOT).decode().replace('\r\n','\n');new=(ROOT/key).read_text()
 header=lambda s:re.search(r"write\(ledger,'\(a\)'\)'([^']+)'",s)[1]
 assert header(new)==header(old)+','+','.join(NAMES)
 suffix=',result%'+NAMES[0]+',merge(1,0,result%'+NAMES[1]+'),result%'+NAMES[2]+',result%'+NAMES[3]
 assert tail(new)==tail(old)+suffix
 failure=[next(l.strip() for l in new.splitlines() if "'INCOMPLETE_"+n.upper()+"'" in l) for n in NAMES]
 expected=old.replace(header(old),header(new))
 anchor="     write(*,*)'INCOMPLETE_JOINT_SURFACE_DRY_ONSET_PROPOSALS',result%joint_surface_dry_onset_proposals"
 expected=expected.replace(anchor,anchor+'\n'+'\n'.join('     '+l for l in failure))
 # Preserve exact layout of the extracted final accepted-write block.
 block=lambda s:re.search(r'    result%joint_surface_attempts,.*?(?<!&)\n(?=   call write_profile)',s,re.S)[0]
 expected=expected.replace(block(old),block(new))
 assert new==expected,'App changed outside three output sites'
 fixture='''program output_only
 use iso_fortran_env,only:real64
 implicit none
 type fields
 integer::joint_surface_attempts=3,joint_surface_proposals=2,joint_surface_native_evaluations=64
 integer::joint_surface_isolation_checks=1,joint_surface_last_reason=0,joint_surface_pool_checks=128
 integer::joint_surface_dry_onset_proposals=1,zero_end_phase_throughflow_evaluations=257
 logical::canopy_exchange_certificate_used=.true.,zero_end_phase_throughflow_used=.true.
 real(real64)::zero_end_phase_throughflow_ice_mm=.125d0,zero_end_phase_throughflow_heat_j_m2=-33778d0
 end type
 type(fields)::result
'''
 write=lambda t:"write(*,'(*(g0,:,\",\"))')"+t+'\n'
 fixture+=write(tail(old))+write(tail(new))+'\n'.join(failure)+'\n'
 fixture+='result%zero_end_phase_throughflow_evaluations=0\nresult%zero_end_phase_throughflow_used=.false.\nresult%zero_end_phase_throughflow_ice_mm=0\nresult%zero_end_phase_throughflow_heat_j_m2=0\n'+write(tail(new))+'end program\n'
 src=out/'output_fixture.f90';src.write_bytes(fixture.encode());exe=out/'output_fixture.exe'
 cmd=['gfortran','-'+opt,'-ffree-line-length-none','-fcheck=all',str(src),'-o',str(exe)]
 subprocess.run(cmd,check=True,capture_output=True,text=True)
 p=subprocess.run([str(exe)],check=True,capture_output=True,text=True);lines=p.stdout.splitlines()
 assert lines[0]=='3,2,64,1,0,1,128,1';assert lines[1].startswith(lines[0]+',257,1,')
 values=lines[1].split(',');assert len(values)==12 and float(values[10])==.125 and float(values[11])==-33778
 assert lines[-1].startswith(lines[0]+',0,0,') and all(float(x)==0 for x in lines[-1].split(',')[8:])
 for i,n in enumerate(NAMES):assert lines[2+i].split()[0]=='INCOMPLETE_'+n.upper()
 report={'status':'PASS_OUTPUT_ONLY_NOT_FULL_NATIVE_BUILD','opt':opt,'base':BASE,'command':cmd,'stdout':p.stdout,
 'app_sha256':hashlib.sha256((ROOT/key).read_bytes()).hexdigest(),'fixture_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
 'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'old_eight_prefix_exact':True,'exactly_three_output_sites_changed':True}
 (out/'output_receipt.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(opt,'4 native throughflow output fields PASS')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
