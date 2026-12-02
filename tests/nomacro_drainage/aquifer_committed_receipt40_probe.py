"""Check genuine original V1 terminal proposals against unchanged final receipts."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,os,struct,subprocess,sys,math
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
import aquifer_committed_water_reference as reference
SHA=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--original',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
q0=json.loads((a.original/'RESULT.json').read_bytes());assert q0['actual_binary_producer']=='13059b8bb9579cec8bafc15db4948fb1ad723b8e' and q0['status']=='FAILED_ACTUAL_FULL_CONTINUATION_NOT_QUALIFIED'
raw=(a.original/'continuation/original/donor.stdout').read_bytes();terms=[tuple(map(float,l.split()[2:])) for l in raw.splitlines() if l.startswith(b'RIA_AQUIFER_TERMINAL_WATER ')];assert terms and all(len(t)==28 for t in terms)
last=json.loads((a.original/'continuation/daily.jsonl').read_bytes().splitlines()[-1]);assert last['day']==1057 and last['committed'] is False
fixture=b''.join(struct.pack('<28d',*t) for t in terms);(a.build/'fixture.bin').write_bytes(fixture);module=reference.source();(a.build/'reference.f90').write_text(module,encoding='utf8',newline='\n')
driver="""program original_final_receipts
 use hybrid_aquifer_committed_water_reference,only:committed_water_receipts
 implicit none
 real(8)::terms(28),independent,kernel
 integer::i,u
 open(newunit=u,file='fixture.bin',access='stream',form='unformatted',status='old')
 do i=1,CONTEXTS
  read(u)terms
  call committed_water_receipts(terms,independent,kernel)
  write(*,'(i0,2(1x,es25.17e3))')i,independent,kernel
 enddo
 close(u)
end program
""".replace('CONTEXTS',str(len(terms)))
(a.build/'driver.f90').write_text(driver,encoding='utf8',newline='\n')
compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert SHA(compiler.read_bytes())=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
env=dict(os.environ,PATH=str(compiler.parent)+os.pathsep+os.environ['PATH'],OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1');command=[str(compiler),'-'+a.optimization,'-std=f2018','-ffp-contract=off','-march=x86-64','-mtune=generic','-fcheck=all','reference.f90','driver.f90','-o','probe.exe']
commands=[]
for cmd,name in [(command,'compile'),([str(a.build/'probe.exe')],'execute')]:
 r=subprocess.run(cmd,cwd=a.build,env=env,capture_output=True,timeout=60);(a.output/(name+'.stdout')).write_bytes(r.stdout);(a.output/(name+'.stderr')).write_bytes(r.stderr);commands.append(dict(command=cmd,returncode=r.returncode,stdout_sha256=SHA(r.stdout),stderr_sha256=SHA(r.stderr)));r.check_returncode()
lines=(a.output/'execute.stdout').read_bytes().splitlines();assert len(lines)==len(terms)
with localcontext() as c:
 c.prec=100
 for i,(line,t) in enumerate(zip(lines,terms)):
  index,ind,ker=line.split();ind,ker=float(ind),float(ker);assert int(index)==i+1
  exact=float(sum(map(Decimal.from_float,t),Decimal(0)));kernel=math.fsum(-v for v in t[22:28])-math.fsum(t[16:22])-(math.fsum(t[:7])-math.fsum(-v for v in t[7:16]))
  assert struct.pack('<d',ind)==struct.pack('<d',exact) and struct.pack('<d',ker)==struct.pack('<d',kernel),(i,ind,exact,ker,kernel)
assert ind==last['independent_residual_cm'] and ker==last['kernel_residual_cm'] and max(abs(ind),abs(ker))>1e-10
q=dict(status='ALL_GENUINE_TERMINAL_PROPOSALS_ORIGINAL_FINAL_RECEIPTS_EXACT_AND_FAILED1057_REFUSED_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),original_binary_source=q0['actual_binary_producer'],original_producer_stdout_sha256=SHA(raw),actual_fixture_sha256=SHA(fixture),reference_source_sha256=SHA(module.encode()),contexts=len(terms),optimization=a.optimization,commands=commands,actual_failed_day1057_independent=ind,actual_failed_day1057_kernel=ker,unchanged_final_bound=1e-10,failed_day1057_refused=True,original_failed_context_relabelled=False,model_executions=0)
(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(q['status'],a.optimization,len(terms))
