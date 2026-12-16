"""Extract actual CLI26 I/O and CRC, without claiming native physics coverage."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt):
 out.mkdir(parents=True,exist_ok=True)
 app=(ROOT/'app/b2_native/vegetation_column.f90').read_text()
 native=(ROOT/'src/runtime/mod_b2_interval_state.f90').read_text()
 parser=re.search(r' call get_command_argument\(26,zero_end_phase_mode\).*?season%zero_end_phase_throughflow=.*?\n',app,re.S)[0]
 writer=re.search(r" open\(newunit=parameter_unit,file=trim\(out\)//'/zero_end_phase_throughflow_mode.txt'.*?close\(parameter_unit\)\n",app,re.S)[0]
 crc=re.search(r" if\(season%zero_end_phase_throughflow\)then\n.*? endif\n",app,re.S)[0]
 crc_function=re.search(r' function b2_crc64\(bytes\)result\(crc\).*? end function',native,re.S)[0]
 assert len(re.findall(r'get_command_argument\(26,',app))==1
 assert app.index(crc)<app.index(' state%configuration_fingerprint=configuration_fingerprint')
 fixture='''program io_only
 use iso_fortran_env,only:int64,int8
 implicit none
 type settings
  logical::zero_end_phase_throughflow=.false.
 end type
 type(settings)::season
 character(32)::zero_end_phase_mode
 character(2048)::out
 character(160)::configuration_words
 integer::parameter_unit
 integer(int64)::configuration_fingerprint
 call get_command_argument(1,out)
 configuration_fingerprint=123456789_int64
'''+parser+writer+crc+'''
 print *,season%zero_end_phase_throughflow,configuration_fingerprint
 contains
'''+crc_function+'\nend program\n'
 source=out/'fixture.f90';source.write_bytes(fixture.encode())
 exe=out/'fixture.exe'
 cmd=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all',str(source),'-o',str(exe)]
 b=subprocess.run(cmd,capture_output=True,text=True);assert b.returncode==0,b.stderr
 tests=[]
 for name,mode,valid in [('omitted',None,True),('source','source-phase-flow',True),('zero','zero-end-phase-flow',True),('invalid','wrong',False)]:
  d=out/name;d.mkdir(exist_ok=True)
  args=[str(exe),str(d)]
  if mode is not None:args+=['-']*24+[mode]
  p=subprocess.run(args,capture_output=True,text=True)
  f=d/'zero_end_phase_throughflow_mode.txt'
  assert (p.returncode==0)==valid,(name,p.stdout,p.stderr)
  if valid:
   token='source-phase-flow' if mode is None else mode
   assert f.read_text().strip()==token
   fields=p.stdout.split();value=int(fields[-1]);active=fields[0]=='T'
   assert active==(name=='zero')
   assert (value==123456789)==(name!='zero')
  else:assert not f.exists()
  tests.append({'name':name,'mode':mode,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'mode_file':f.read_text() if f.exists() else None})
 assert tests[0]['stdout']==tests[1]['stdout']
 report={'scope':'EXTRACTED_PRODUCTION_APP_IO_ONLY_NOT_NATIVE_PHYSICS','opt':opt,'status':'PASS','command':cmd,
  'app_sha256':hashlib.sha256((ROOT/'app/b2_native/vegetation_column.f90').read_bytes()).hexdigest(),
  'crc_owner_sha256':hashlib.sha256((ROOT/'src/runtime/mod_b2_interval_state.f90').read_bytes()).hexdigest(),
  'fixture_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'tests':tests}
 (out/'receipt.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(opt,'CLI26 extracted I/O PASS')
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
