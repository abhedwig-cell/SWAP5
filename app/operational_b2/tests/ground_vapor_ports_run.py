"""Compile exact extracted native BoundTop Es/Ep routing, not a model trajectory."""
import argparse,hashlib,importlib.util,json,os,struct,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for n in ('donor','allocated_O0','allocated_O2','proof'):p.add_argument(n,type=Path)
 a=p.parse_args();a.proof.mkdir(exist_ok=False)
 spec=importlib.util.spec_from_file_location('pond',ROOT/'app/operational_b2/ground_pond_patch.py');patch=importlib.util.module_from_spec(spec);spec.loader.exec_module(patch)
 donor=a.donor/'gnu/source/boundtop.f90';s=donor.read_text();i=s.index('      if (pondm1 > 1.0d-10) then');j=s.index('\n      end if',i)+len('\n      end if');original=s[i:j];candidate=patch.three_way_vapor(original)
 assert original in candidate
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 outputs={};report={'scope':'EXACT_NATIVE_BOUNDTOP_ROUTING_BLOCK_ONLY_NOT_FIELD_OR_FULL_OWNER_GO','source_sha256':sha(donor),'generator_sha256':sha(ROOT/'app/operational_b2/ground_pond_patch.py'),'runs':{}}
 for opt,allocated in [('O0',a.allocated_O0),('O2',a.allocated_O2)]:
  for name,block in [('reference',original),('candidate',candidate)]:
   b=allocated/(a.proof.name+'-'+name);b.mkdir();src=b/'route.f90'
   source="""program routing
use iso_fortran_env,only:real64
implicit none
real(real64)::pondm1,peva,empreva,epond,Emax,reva,epd,words(2)
integer::swredu,mode,k,u
logical::enabled
open(newunit=u,file='words.dat',access='stream',form='unformatted',status='new')
do mode=0,1
 enabled=mode==1
 do k=1,7
  pondm1=0;swredu=0;peva=.02d0;empreva=.02d0;epond=.03d0;Emax=.001d0
  if(k==2)pondm1=.1d0
  if(k==3)then
   peva=0;empreva=0;epond=.023851695242452092d0
  endif
  if(k==4)then
   peva=0;empreva=0;epond=-.001d0
  endif
  if(k==5)Emax=-.1d0
  if(k==6)then
   swredu=1;empreva=.0002d0
  endif
  if(k==7)then
   peva=-.001d0;empreva=-.001d0;epond=0
  endif
  call route()
  words=[reva,epd];write(u)words
 enddo
enddo
close(u)
contains
logical function operational_b2_enabled()
 operational_b2_enabled=enabled
end function
subroutine route()
"""+block+"""
end subroutine
end program
"""
   src.write_text(source,newline='\n');exe=b/'route.exe';cmd=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-ffree-line-length-none','-ffp-contract=off',str(src),'-o',str(exe)]
   cp=subprocess.run(cmd,cwd=b,env=env,capture_output=True,timeout=60);(b/'compiler.txt').write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0,cp.stderr
   raw=a.proof/(opt+'-'+name);raw.mkdir();cp=subprocess.run([str(exe)],cwd=raw,env=env,capture_output=True,timeout=10);assert cp.returncode==0
   words=(raw/'words.dat').read_bytes();outputs[opt,name]=words;v=struct.unpack('<28d',words)
   report['runs'][opt+'-'+name]={'generated_source_sha256':sha(src),'executable_sha256':sha(exe),'words_sha256':sha(raw/'words.dat'),'OFF':list(v[:14]),'ON':list(v[14:])}
  ref=outputs[opt,'reference'];new=outputs[opt,'candidate'];assert ref[:112]==new[:112]
  v=struct.unpack('<28d',new)[14:];assert v[0]==.001 and v[1]==.03 and v[2]==.001 and v[3]==.03
  assert v[4]==0 and v[5]==.023851695242452092
  assert v[6]==0 and v[7]==-.001 and v[8]==0 and v[9]==.03
  assert v[10]==.0002 and v[11]==.03 and v[12]==-.001 and v[13]==0
 assert outputs['O0','candidate']==outputs['O2','candidate']
 report.update(status='PASS',OFF_original_block_words_exact=True,O0_O2_words_exact=True,only_soil_REVA_is_native_hydraulic_limited=True,signed_EPD_preserved=True)
 (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='runs'},indent=2))
if __name__=='__main__':main()
