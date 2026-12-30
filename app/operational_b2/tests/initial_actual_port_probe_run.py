"""Frozen native work-policy controls; no field/native full-column jobs."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
 s=importlib.util.spec_from_file_location('portprobe',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def instrument(shared,wrapper):
 s=shared.read_text();i=s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE')
 s=s[:i]+' integer,public,save::test_port_work(3)=0\n'+s[i:]
 lines=[]
 for line in s.splitlines():
  if 'call evaluate_native_impl(' in line:
   k=2 if 'geometry,probe' in line else 1
   lines.append('  test_port_work('+str(k)+')=test_port_work('+str(k)+')+1')
  lines.append(line)
 shared.write_text('\n'.join(lines)+'\n')
 s=wrapper.read_text().replace('   if(port_inspection%mismatch)then\n',
  '   if(port_inspection%mismatch)then\n    test_port_work(3)=test_port_work(3)+1\n',1)
 wrapper.write_text(s)


def run(base,out):
 out.mkdir(exist_ok=False)
 app=ROOT/'app/operational_b2';generator=app/'initial_actual_port_probe_patch.py';driver=app/'tests/initial_actual_port_probe_driver.f90'
 m=load(generator);build=json.loads((base/'BUILD_OPERATIONAL.json').read_text())
 files={p.name:p for d in ['b2_sources','operational_sources'] for p in (base/d).glob('*.f90')}
 excluded={'native_dispatch.f90','native_daily_dispatch.f90','mod_operational_b2_boundary.f90','mod_operational_b2_snow.f90'}
 order=[]
 for command in build['commands']:
  if '-c' in command:
   n=Path(command[command.index('-c')+1]).name
   if n in files and n not in excluded:order.append(n)
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'NATIVE_COMPONENT_NOT_FIELD_GO','base_source_ref':build['source_ref'],'base_receipt_sha256':sha(base/'BUILD_OPERATIONAL.json'),
  'inputs':{p.name:sha(p) for p in [generator,driver,Path(__file__)]},'results':{}}
 for opt in ['O0','O2']:
  d=out/opt;d.mkdir();src=d/'source';src.mkdir()
  for n in order:shutil.copyfile(files[n],src/n)
  # Freeze every actually executed source and generator input.
  for p in [generator,driver,Path(__file__)]:shutil.copyfile(p,src/p.name)
  shared=src/'mod_b2_shared_surface_energy.f90';wrapper=src/'mod_operational_b2_ground_closure.f90';cb=src/'mod_operational_b2_ground_callback.f90'
  original_shared=shared.read_text();original_wrapper=wrapper.read_text();original_cb=cb.read_text()
  m.patch_callback(cb);m.patch_shared(shared);m.patch_ground(wrapper)
  # Structural actual-context/global-hint/proposal lineage and commit guards.
  bcopy=src/'boundary_generation_only.f90';shutil.copyfile(files['mod_operational_b2_boundary.f90'],bcopy);m.patch_boundary(bcopy)
  bs=bcopy.read_text();assert 'actual_context.and.operational_actual_ports_ready.and.present(previous_surface)' in bs
  assert 'proposal_context=.true.' in bs and 'operational_next_proposal_only=.true.' in bs
  nd=files['native_dispatch.f90'].read_text()
  assert "if(operational_next_proposal_only)error stop 'operationalB2 unadmitted NEXT proposal cannot accept water'" in nd
  assert "if(operational_next_proposal_only)error stop 'operationalB2 unadmitted NEXT proposal cannot commit material'" in nd
  instrument(shared,wrapper)
  candidate={shared.name:shared.read_text(),wrapper.name:wrapper.read_text(),cb.name:cb.read_text()}
  # Same new public layouts/helper API, literal original no-fast wrapper path.
  base_shared=candidate[shared.name]
  start=base_shared.index(' subroutine trial_operational_material_from_previous(')
  end=base_shared.index('\n end subroutine',start)
  orig_start=original_shared.index(' subroutine trial_operational_material_from_previous(')
  orig_end=original_shared.index('\n end subroutine',orig_start)
  base_shared=base_shared[:start]+original_shared[orig_start:orig_end]+base_shared[end:]
  # Counter declarations remain available to both drivers.
  baseline={shared.name:base_shared,wrapper.name:original_wrapper,
   cb.name:original_cb.replace(' type,public::operational_ground_receipt_t\n',
    ' type,public::operational_ground_receipt_t\n  logical::observed_vapor_mismatch=.false.\n',1)}
  flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
  report['results'][opt]={}
  for label,texts in [('baseline',baseline),('candidate',candidate)]:
   for n,text in texts.items():(src/n).write_text(text)
   exe=d/(label+'.exe');cmd=['C:/msys64/ucrt64/bin/gfortran.exe',*flags,*[str(src/n) for n in order],str(src/driver.name),'-o',str(exe)]
   cp=subprocess.run(cmd,cwd=d,env=env,capture_output=True,timeout=300);(d/(label+'-compile.stderr')).write_bytes(cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr[-6000:])
   report['results'][opt][label]={}
   for mode in (['off'] if label=='baseline' else ['off','enabled']):
    target=d/(label+'-'+mode);target.mkdir()
    cp=subprocess.run([str(exe),mode],cwd=target,env=env,capture_output=True,timeout=90)
    (target/'stdout').write_bytes(cp.stdout);(target/'stderr').write_bytes(cp.stderr)
    if cp.returncode:raise RuntimeError((str(target),cp.stdout[-3000:],cp.stderr[-2000:]))
    work=[int(x) for l in cp.stdout.decode().splitlines() if 'PORT_WORK full_evaluate' in l for x in l.split()[-3:]]
    report['results'][opt][label][mode]={'normal_sha256':sha(target/'normal.dat'),'work':work}
  z=report['results'][opt]
  assert z['baseline']['off']['normal_sha256']==z['candidate']['off']['normal_sha256']==z['candidate']['enabled']['normal_sha256']
  assert z['candidate']['enabled']['work']==[1,0,1]
  assert sum(z['candidate']['off']['work'][:2])>1
  report['results'][opt]['source_sha256']={n:sha(src/n) for n in order}
 assert report['inputs']=={p.name:sha(p) for p in [generator,driver,Path(__file__)]}
 report['status']='PASS';(out/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'PASS','receipt':str(out/'RECEIPT.json')}))


if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--base',required=True,type=Path);a.add_argument('--output',required=True,type=Path)
 p=a.parse_args();run(p.base,p.output)
