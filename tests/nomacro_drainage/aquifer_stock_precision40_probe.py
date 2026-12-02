"""Compile isolated stock precision reference on actual retained128 original snapshots."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,os,struct,subprocess,sys,zipfile,time,shutil
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import aquifer_stock_precision_reference as reference
SHA=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
source=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
archive=a.archive.read_bytes();assert SHA(archive)=='735f5a93948a561e00460f1fd6525bb1cb92548909c45ba487fe416a35aba2da'
with zipfile.ZipFile(a.archive) as z:
 assert z.testzip() is None
 raw=z.read('observations/original-cold-gdb-terms-observation/actual-persisted-v3-exported28terms.jsonl')
 records=[json.loads(line) for line in raw.splitlines()]
assert len(records)==128
vector=lambda q:struct.unpack('<'+str(len(bytes.fromhex(q['raw_little_endian_hex']))//8)+'d',bytes.fromhex(q['raw_little_endian_hex']))
initial=vector(records[0]['formation_inputs']['thetm1']);assert len(initial)==34
fixture=b'';expected=[]
with localcontext() as c:
 c.prec=100
 for q in records:
  terms=struct.unpack('<28d',bytes.fromhex(q['terms_raw_little_endian_hex']));f=q['formation_inputs'];theta=vector(f['theta']);dz=vector(f['dz']);assert len(theta)==len(dz)==34
  fixture+=struct.pack('<130d',*terms,*initial,*theta,*dz)
  D=Decimal.from_float
  exact=sum(map(D,terms[:16]),Decimal(0))+sum((D(t)*D(d) for t,d in zip(initial,dz)),Decimal(0))+sum(map(D,terms[17:22]),Decimal(0))-sum((D(t)*D(d) for t,d in zip(theta,dz)),Decimal(0))+sum(map(D,terms[23:]),Decimal(0))
  expected.append(exact)
(a.build/'fixture.bin').write_bytes(fixture)
module=reference.source();(a.build/'reference.f90').write_text(module,encoding='utf8',newline='\n')
driver="""program captured_original_arrays
 use iso_fortran_env,only:real128
 use hybrid_aquifer_stock_precision_reference,only:precise_stock_residual
 implicit none
 real(8)::terms(28),initial_theta(34),theta(34),dz(34),rounded
 real(real128)::value
 integer::i,u
 open(newunit=u,file='fixture.bin',access='stream',form='unformatted',status='old')
 do i=1,128
  read(u)terms,initial_theta,theta,dz
  value=precise_stock_residual(terms,initial_theta,theta,dz)
  rounded=real(value,8)
  write(*,'(i0,2(1x,es46.35e3))')i,value,rounded
 end do
 close(u)
end program
"""
(a.build/'driver.f90').write_text(driver,encoding='utf8',newline='\n')
compiler=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
expected_compiler='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371' if os.name=='nt' else '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
assert SHA(compiler.read_bytes())==expected_compiler
command=[str(compiler),'-'+a.optimization,'-std=f2018','-ffp-contract=off','-march=x86-64','-mtune=generic','-fcheck=all','-fbacktrace','reference.f90','driver.f90','-o','probe.exe']
env=dict(os.environ,PATH=str(compiler.parent)+os.pathsep+os.environ['PATH'],OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
q=dict(status='RUNNING_STANDALONE_ORIGINAL_ARRAY_PRECISION_COMPONENT_NOT_HOST',actual_source=source,physical_reference_source='4eeeeea4bcae6376b821de2727030a593bf25304',actual_probe_source_sha256=SHA(Path(__file__).read_bytes()),reference_generated_source_sha256=SHA(module.encode()),actual_compiler_sha256=SHA(compiler.read_bytes()),optimization=a.optimization,original_archive_sha256=SHA(archive),original_trace_sha256=SHA(raw),actual_fixture_sha256=SHA(fixture),commands=[],physical_model_executions=0,qualified_periods_repeated=0)
def run(cmd,name):
 started=time.perf_counter();r=subprocess.run(cmd,cwd=a.build,env=env,capture_output=True,timeout=60);(a.output/(name+'.stdout')).write_bytes(r.stdout);(a.output/(name+'.stderr')).write_bytes(r.stderr);q['commands'].append(dict(command=cmd,returncode=r.returncode,seconds=time.perf_counter()-started,stdout_sha256=SHA(r.stdout),stderr_sha256=SHA(r.stderr)));(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');r.check_returncode();return r.stdout
run(command,'compile');lines=run([str(a.build/'probe.exe')],'execute').splitlines();assert len(lines)==128
results=[]
with localcontext() as c:
 c.prec=100
 for i,(line,exact) in enumerate(zip(lines,expected)):
  index,value,rounded=line.decode().split();assert int(index)==i+1
  actual=Decimal(value);got=float(rounded)
  assert struct.pack('<d',got)==struct.pack('<d',float(exact)),(i,got,float(exact))
  assert abs(actual-exact)<Decimal('1e-30')
  results.append(dict(index=i,exact_decimal100=str(exact),actual_real128=str(actual),actual_binary64=got,binary64_exactly_correctly_rounded=True))
q.update(status='ALL128_ORIGINAL_ARRAY_PRECISION_REFERENCE_CORRECTLY_ROUNDED_PASS_NOT_HOST_QUALIFICATION',contexts=128,results=results,actual_executable_sha256=SHA((a.build/'probe.exe').read_bytes()),original_failure_or_censor_relabelled=False,host_policy_selected=False)
(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(q['status'],a.optimization)
