"""Frozen native provider proof; captured ports + declared controlled donor."""
import argparse,hashlib,json,os,re,struct,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for n in ('donor','allocated_O0','allocated_O2','proof'):p.add_argument(n,type=Path)
 a=p.parse_args();a.proof.mkdir(exist_ok=False);source=a.donor/'gnu/source'
 providers={}
 for f in source.glob('*.f90'):
  for m in re.findall(r'^\s*module\s+(?!procedure\b)(\w+)',f.read_text(),re.I|re.M):providers[m.lower()]=f
 selected=set()
 def add(m):
  if m not in providers or providers[m] in selected:return
  f=providers[m];selected.add(f)
  for dep in re.findall(r'^\s*use\s+(\w+)',f.read_text(),re.I|re.M):add(dep.lower())
 add('mod_operational_b2_ground_callback');add('mod_operational_b2_ground_pond')
 receipt=json.loads((a.donor/'BUILD_OPERATIONAL.json').read_text());order=[]
 for cmd in receipt['commands']:
  if '-c' in cmd:
   f=Path(cmd[cmd.index('-c')+1])
   if f in selected:order.append(f)
 assert set(order)==selected
 frozen={f.name:f.read_bytes() for f in order};driver=(ROOT/'app/operational_b2/tests/pond_condensation_driver.f90').read_bytes()
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'CONTROLLED_PROVIDER_WITH_CAPTURED_PORTS_NOT_FIELD_GO','donor_build_sha256':sha(a.donor/'BUILD_OPERATIONAL.json'),
  'sources':{n:hashlib.sha256(v).hexdigest() for n,v in frozen.items()},'runs':{}}
 data={}
 for opt,allocated in [('O0',a.allocated_O0),('O2',a.allocated_O2)]:
  for variant in ['reference','candidate']:
   build=allocated/(a.proof.name+'-'+variant);build.mkdir()
   for n,raw in frozen.items():(build/n).write_bytes(raw)
   f=build/'mod_operational_b2_ground_callback.f90';s=f.read_text()
   old='real(total,real128)+gf%exfiltration,gf%infiltration)'
   with_deposition='real(total,real128)+gf%exfiltration+real(max(0d0,-potential_vapor_mm),real128),gf%infiltration)'
   reference_has_deposition=with_deposition in s
   assert s.count(old)+s.count(with_deposition)==1
   if variant=='candidate':
    if not reference_has_deposition:s=s.replace(old,with_deposition)
    anchor='   if(context%combined_pond)then\n    available_mass=remaining_b2_pool_mass('
    assert s.count(anchor)==1
    s=s.replace(anchor,'   if(context%combined_pond.and.potential_vapor_mm>=0)then\n    available_mass=remaining_b2_pool_mass(')
    f.write_text(s,newline='\n')
   (build/'driver.f90').write_bytes(driver);exe=build/'provider.exe'
   command=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-ffp-contract=off','-ffree-line-length-none','-fcheck=all',
    '-ffpe-trap=invalid,zero,overflow',*[str(build/f.name) for f in order],str(build/'driver.f90'),'-o',str(exe)]
   cp=subprocess.run(command,cwd=build,env=env,capture_output=True,timeout=90)
   (build/'compiler.txt').write_bytes(cp.stdout+cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
   out=a.proof/(opt+'-'+variant);out.mkdir();cp=subprocess.run([str(exe)],cwd=out,env=env,capture_output=True,timeout=20)
   (out/'stdout.txt').write_bytes(cp.stdout);(out/'stderr.txt').write_bytes(cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
   raw=(out/'words.dat').read_bytes();v=struct.unpack('<30d',raw);data[opt,variant]=raw
   report['runs'][opt+'-'+variant]={'exe_sha256':sha(exe),'provider_source_sha256':sha(f),'stdout':cp.stdout.decode(),'words_sha256':sha(out/'words.dat')}
   assert v[20]==0
   if variant=='candidate':assert v[0]==v[5]==v[10]==v[15]==v[25]==1
   else:
    assert v[25]==0,'old outgoing-capacity guard did not reproduce exact point deficit'
    assert v[0]==v[5]==v[15]==int(reference_has_deposition)
  assert data[opt,'reference'][80:120]==data[opt,'candidate'][80:120],'positive evaporation path changed'
 assert data['O0','candidate']==data['O2','candidate'],'O0/O2 nonidentical provider output words'
 report.update(status='PASS',positive_vapor_reference_byteexact=True,O0_O2_candidate_byteexact=True)
 (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print('NATIVE_PROVIDER_CONDENSATION_PASS',len(order),'sources')
if __name__=='__main__':main()
