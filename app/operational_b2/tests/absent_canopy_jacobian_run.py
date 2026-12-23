"""Bounded native absent-canopy J component proof; no field jobs."""
import argparse,hashlib,importlib.util,json,math,os,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def load(p):
 s=importlib.util.spec_from_file_location('absent_patch',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def instrument(s):
 at=s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE')
 s=s[:at]+' integer,public,save::test_absent_work(5)=0\n public::operational_chord_canopy_absent\n'+s[at:]
 for name,i in [('J_REUSE',2),('FD_BUILD',3),('REFRESH',4)]:
  marker='! OPERATIONAL_CHORD_'+name
  s=s.replace(marker,marker+'\n    test_absent_work('+str(i)+')=test_absent_work('+str(i)+')+1')
 marker=next(l for l in s.splitlines() if l.startswith('   call evaluate_native_impl(r,coordinate,view,') and 'geometry,probe' in l)
 assert s.count(marker)==1;s=s.replace(marker,'   test_absent_work(1)=test_absent_work(1)+1\n'+marker)
 marker=next(l for l in s.splitlines() if l.startswith('    call evaluate(r,x,full_phase_check,'))
 assert s.count(marker)==1;s=s.replace(marker,'    test_absent_work(5)=test_absent_work(5)+1\n'+marker)
 return s


def run(base,out):
 out.mkdir(exist_ok=False)
 build=json.loads((base/'BUILD_OPERATIONAL.json').read_text())
 files={p.name:p for d in ['b2_sources','operational_sources'] for p in (base/d).glob('*.f90')}
 excluded={'native_dispatch.f90','native_daily_dispatch.f90','mod_operational_b2_boundary.f90','mod_operational_b2_snow.f90'}
 order=[]
 for command in build['commands']:
  if '-c' in command:
   n=Path(command[command.index('-c')+1]).name
   if n in files and n not in excluded:order.append(n)
 generator=ROOT/'app/operational_b2/absent_canopy_jacobian_patch.py'
 driver=ROOT/'app/operational_b2/tests/absent_canopy_jacobian_driver.f90'
 patch=load(generator)
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 compiler='C:/msys64/ucrt64/bin/gfortran.exe'
 report={'scope':'NATIVE_COMPONENT_NOT_FIELD_GO','base_source_ref':build['source_ref'],
  'base_receipt_sha256':sha(base/'BUILD_OPERATIONAL.json'),'inputs':{p.name:sha(p) for p in [generator,driver,Path(__file__)]},'results':{}}
 for opt in ['O0','O2']:
  d=out/opt;d.mkdir();src=d/'source';src.mkdir()
  for n in order:shutil.copyfile(files[n],src/n)
  shared=src/'mod_b2_shared_surface_energy.f90';old=shared.read_text()
  patch.patch_shared(shared);candidate=instrument(shared.read_text())
  # Same request layout for the literal pre-extension baseline.
  old=old.replace('  logical::operational_chord_newton=.false.\n','  logical::operational_chord_newton=.false.\n  logical::operational_absent_canopy_jacobian=.false.\n',1)
  baseline=instrument(old.replace(' subroutine operational_chord_key(',patch.HELPER+' subroutine operational_chord_key(',1))
  shutil.copyfile(driver,src/driver.name)
  flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
  report['results'][opt]={}
  for label,text in [('baseline',baseline),('candidate',candidate)]:
   shared.write_text(text,newline='\n');exe=d/(label+'.exe')
   command=[compiler,*flags,*[str(src/n) for n in order],str(src/driver.name),'-o',str(exe)]
   cp=subprocess.run(command,cwd=d,env=env,capture_output=True,timeout=300)
   (d/(label+'-compile.stderr')).write_bytes(cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr[-6000:])
   report['results'][opt][label]={}
   for mode in (['off'] if label=='baseline' else ['off','enabled']):
    dest=d/(label+'-'+mode);dest.mkdir()
    cp=subprocess.run([str(exe),mode],cwd=dest,env=env,capture_output=True,timeout=90)
    (dest/'stdout').write_bytes(cp.stdout);(dest/'stderr').write_bytes(cp.stderr)
    if cp.returncode:raise RuntimeError((str(dest),cp.stdout[-3000:],cp.stderr[-2000:]))
    work=[int(x) for line in cp.stdout.decode().splitlines() if 'ABSENT_WORK' in line for x in line.split()[1:]]
    report['results'][opt][label][mode]={'physical_sha256':sha(dest/'physical.dat'),'work':work}
   shared.write_text(candidate,newline='\n')
  z=report['results'][opt]
  assert z['baseline']['off']['physical_sha256']==z['candidate']['off']['physical_sha256'],'defaultOFF words changed'
  assert z['candidate']['enabled']['work'][0]<z['candidate']['off']['work'][0],'no evaluation reduction'
  oldvals=[float(v) for v in (d/'candidate-off/numeric.txt').read_text().split()]
  newvals=[float(v) for v in (d/'candidate-enabled/numeric.txt').read_text().split()]
  assert len(oldvals)==len(newvals)
  z['maximum_absolute_channel_difference']=max(abs(a-b) for a,b in zip(oldvals,newvals))
  # Paired-root deltas are diagnostics; no cross-root admission tolerance.
  z['source_sha256']={n:sha(src/n) for n in order}
 assert report['inputs']=={p.name:sha(p) for p in [generator,driver,Path(__file__)]}
 report['status']='PASS';(out/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({'status':'PASS','receipt':str(out/'RECEIPT.json')}))


def verify_existing(previous,out):
 prior=json.loads((previous/'RECEIPT.json').read_text());assert prior['status']=='PASS'
 for p in [ROOT/'app/operational_b2/absent_canopy_jacobian_patch.py',ROOT/'app/operational_b2/tests/absent_canopy_jacobian_driver.f90']:
  assert sha(p)==prior['inputs'][p.name]
 out.mkdir(exist_ok=False);env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'NATIVE_COMPONENT_NOT_FIELD_GO','compiled_receipt':str(previous/'RECEIPT.json'),'compiled_receipt_sha256':sha(previous/'RECEIPT.json'),
  'verification_recipe_sha256':sha(Path(__file__)),'results':{}}
 for opt in ['O0','O2']:
  results={}
  for label,mode in [('baseline','off'),('candidate','off'),('candidate','enabled')]:
   dest=out/(opt+'-'+label+'-'+mode);dest.mkdir()
   cp=subprocess.run([str(previous/opt/(label+'.exe')),mode],cwd=dest,env=env,capture_output=True,timeout=90)
   (dest/'stdout').write_bytes(cp.stdout);(dest/'stderr').write_bytes(cp.stderr);assert cp.returncode==0,(dest,cp.stderr)
   h=sha(dest/'physical.dat');assert h==prior['results'][opt][label][mode]['physical_sha256']
   results[label+'_'+mode]={'physical_sha256':h,'work':prior['results'][opt][label][mode]['work']}
  assert results['baseline_off']['physical_sha256']==results['candidate_off']['physical_sha256']
  assert results['candidate_enabled']['work'][0]<results['candidate_off']['work'][0]
  assert results['candidate_enabled']['work'][4]==results['candidate_off']['work'][4]==15
  a=[[float(v) for v in x.split()] for x in (out/(opt+'-candidate-off/numeric.txt')).read_text().splitlines()]
  b=[[float(v) for v in x.split()] for x in (out/(opt+'-candidate-enabled/numeric.txt')).read_text().splitlines()]
  delta=lambda rows,indices:max(abs(u[j]-v[j]) for u,v in zip(a[rows::2],b[rows::2]) for j in indices)
  results['paired_root_differences_OBSERVATIONAL_ONLY']={
   'temperature_C':max(delta(0,range(4)),delta(1,[2,17,18,19])),
   'node_q_kg_kg':delta(0,[4]),'raw_residual_W_m2':delta(0,range(5,10)),
   'radiative_sensible_latent_conductive_W_m2':delta(0,range(11,15)),
   'mass_mm':max(delta(0,[10]),delta(1,[0,1,3,4,*range(5,17)])),
   'phase_heat_J_m2':delta(1,[20]),
   'interpretation':'Both roots independently pass unchanged native FULL/residual/sign/E13/outer gates; these deltas are not cross-root admission tolerances.'}
  report['results'][opt]=results
 report['status']='PASS';(out/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'PASS','receipt':str(out/'RECEIPT.json')}))


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--verify-existing',type=Path)
 a=p.parse_args()
 if a.verify_existing:verify_existing(a.verify_existing,a.output)
 else:run(a.base,a.output)
