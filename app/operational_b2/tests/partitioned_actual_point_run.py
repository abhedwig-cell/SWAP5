"""Frozen native work-policy controls; no field/native full-column jobs."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
 s=importlib.util.spec_from_file_location('portprobe',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def instrument(shared,wrapper):
 s=shared.read_text();i=s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE')
 s=s[:i]+' integer,public,save::test_partition_work(4)=0\n integer,public,save::test_locally_passed=0\n'+s[i:]
 lines=[]
 for line in s.splitlines():
  if 'call evaluate_native_impl(' in line:
   k=2 if 'geometry,probe' in line else 1
   lines.append('  test_partition_work('+str(k)+')=test_partition_work('+str(k)+')+1')
  lines.append(line)
 s='\n'.join(lines)+'\n'
 s=s.replace('! OPERATIONAL_CHORD_FD_BUILD','! OPERATIONAL_CHORD_FD_BUILD\n    test_partition_work(4)=test_partition_work(4)+1')
 shared.write_text(s)
 s=wrapper.read_text().replace('   call inspect_operational_initial_actual_port(request,previous_surface,port_inspection)\n',
  '   call inspect_operational_initial_actual_port(request,previous_surface,port_inspection)\n   if(port_inspection%locally_admissible)test_locally_passed=test_locally_passed+1\n',1)
 s=s.replace('    ! Work-policy metadata ONLY. No point phase/stock/flux is published.',
  '    test_partition_work(3)=test_partition_work(3)+1\n    ! Work-policy metadata ONLY. No point phase/stock/flux is published.',1)
 wrapper.write_text(s)


def run(base,out):
 out.mkdir(exist_ok=False)
 app=ROOT/'app/operational_b2';generator=app/'partitioned_actual_point_patch.py';driver=app/'tests/partitioned_actual_point_driver.f90'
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
  m.patch_shared(shared);m.patch_ground(wrapper)
  # Structural actual-context/global-hint/proposal lineage and commit guards.
  bcopy=src/'boundary_generation_only.f90';shutil.copyfile(files['mod_operational_b2_boundary.f90'],bcopy);m.patch_boundary(bcopy)
  bs=bcopy.read_text();assert 'use_partitioned_actual_point(' in bs and 'operational_correctors))then' in bs
  assert 'partitioned_declined=y%operational_partitioned_point_declined' in bs
  assert '.and..not.r%operational_force_current_search)then' in bs
  assert 'full_current_request%operational_force_current_search=.true.' in bs
  assert 'proposal_context=.true.' in bs and 'operational_next_proposal_only=.true.' in bs
  nd=files['native_dispatch.f90'].read_text()
  assert "if(operational_next_proposal_only)error stop 'operationalB2 unadmitted NEXT proposal cannot accept water'" in nd
  assert "if(operational_next_proposal_only)error stop 'operationalB2 unadmitted NEXT proposal cannot commit material'" in nd
  instrument(shared,wrapper)
  candidate={shared.name:shared.read_text(),wrapper.name:wrapper.read_text(),cb.name:cb.read_text()}
  # Same additive public layouts; original inspector/search bodies literal.
  base_shared=original_shared.replace('  logical::operational_initial_actual_port_probe=.false.\n',
   '  logical::operational_initial_actual_port_probe=.false.\n  logical::operational_partitioned_actual_point=.false.,operational_force_current_search=.false.\n',1)
  base_shared=base_shared.replace('  logical::attempted=.false.,mismatch=.false.\n',
   '  logical::attempted=.false.,mismatch=.false.,locally_admissible=.false.,full_evaluated=.false.\n  integer::point_status=0,point_reason=0\n',1)
  base_shared=base_shared.replace(' type,public::b2_surface_result_t\n',
   ' type,public::b2_surface_result_t\n  logical::operational_partitioned_point_declined=.false.\n',1)
  shared.write_text(base_shared);wrapper.write_text(original_wrapper);instrument(shared,wrapper)
  baseline={shared.name:shared.read_text(),wrapper.name:wrapper.read_text(),cb.name:original_cb}
  flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
  report['results'][opt]={}
  for label,texts in [('baseline',baseline),('candidate',candidate)]:
   for n,text in texts.items():(src/n).write_text(text)
   exe=d/(label+'.exe');cmd=['C:/msys64/ucrt64/bin/gfortran.exe',*flags,*[str(src/n) for n in order],str(src/driver.name),'-o',str(exe)]
   cp=subprocess.run(cmd,cwd=d,env=env,capture_output=True,timeout=300);(d/(label+'-compile.stderr')).write_bytes(cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr[-6000:])
   report['results'][opt][label]={}
   for mode in (['off','last','forced'] if label=='baseline' else ['off','enabled','last','forced']):
    target=d/(label+'-'+mode);target.mkdir()
    cp=subprocess.run([str(exe),mode],cwd=target,env=env,capture_output=True,timeout=90)
    (target/'stdout').write_bytes(cp.stdout);(target/'stderr').write_bytes(cp.stderr)
    if cp.returncode:raise RuntimeError((str(target),cp.stdout[-3000:],cp.stderr[-2000:]))
    work=[int(x) for l in cp.stdout.decode().splitlines() if 'PARTITIONED_WORK FULL' in l for x in l.split()[-4:]]
    report['results'][opt][label][mode]={'normal_sha256':sha(target/'normal.dat'),'work':work}
  z=report['results'][opt]
  assert z['baseline']['off']['normal_sha256']==z['candidate']['off']['normal_sha256']==z['candidate']['enabled']['normal_sha256']
  assert z['candidate']['enabled']['work']==[1,0,1,0]
  for mode in ['last','forced']:
   assert z['baseline'][mode]['work']==z['candidate'][mode]['work']
   assert z['baseline'][mode]['normal_sha256']==z['candidate'][mode]['normal_sha256']
  assert sum(z['candidate']['off']['work'][:2])>1
  report['results'][opt]['source_sha256']={n:sha(src/n) for n in order}
  policy_control(m,d,opt,env)
 assert report['inputs']=={p.name:sha(p) for p in [generator,driver,Path(__file__)]}
 report['status']='PASS';(out/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'PASS','receipt':str(out/'RECEIPT.json')}))


def policy_control(m,d,opt,env):
 policy=d/'policy.f90'
 policy.write_text('module tested_policy\nimplicit none\ncontains\n'+m.POLICY_HELPERS+POLICY_DRIVER)
 exe=d/'policy.exe'
 cp=subprocess.run(['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-fcheck=all','-ffree-line-length-none',str(policy),'-o',str(exe)],cwd=d,env=env,capture_output=True,timeout=30)
 assert cp.returncode==0,cp.stderr
 cp=subprocess.run([str(exe)],cwd=d,env=env,capture_output=True,timeout=10)
 (d/'policy.stdout').write_bytes(cp.stdout);(d/'policy.stderr').write_bytes(cp.stderr);assert cp.returncode==0,cp.stderr


POLICY_DRIVER='''end module
program control_contract
use tested_policy
implicit none
integer::k,i,next_calls,full_calls
logical::eligible,flags(8),declined,next_available,forced
! First six pre-increment counts are cheap. Counts6/7 are FULL.
do k=-1,8
 eligible=use_partitioned_actual_point(.true.,.false.,.true.,.true.,.true.,.true.,.true.,.true.,k)
 if(eligible.neqv.(k>=0.and.k<6))error stop 'counter bound'
enddo
! Default, proposal, globalhint, missing/invalid receipt/seconds, forced full.
do i=1,8
 flags=.true.;flags(i)=.false.
 eligible=use_partitioned_actual_point(flags(1),.not.flags(2),flags(3),flags(4),flags(5),flags(6),flags(7),flags(8),0)
 if(eligible)error stop 'ineligible shortcut'
enddo
! Local decline metadata survives failed NEXT's overwritten result.
declined=.true.;next_available=.false.;forced=.false.;next_calls=1;full_calls=0
if(use_original_current_backstop(declined,next_available,forced))then
 full_calls=full_calls+1;forced=.true.
 if(use_partitioned_actual_point(.true.,forced,.true.,.true.,.true.,.true.,.true.,.true.,0))error stop 'rescue reinspection'
 if(use_original_current_backstop(declined,.false.,forced))error stop 'rescue cycle'
endif
if(next_calls/=1.or.full_calls/=1)error stop 'missing original full backstop'
if(use_original_current_backstop(.true.,.true.,.false.))error stop 'successful NEXT repeated'
if(use_original_current_backstop(.false.,.false.,.false.))error stop 'ordinary failure changed'
print *, 'PASS FIRST6_LAST2_FULL_GLOBAL_PROPOSAL_FORCED_AND_ONE_FULL_BACKSTOP'
end program
'''


if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--base',required=True,type=Path);a.add_argument('--output',required=True,type=Path)
 p=a.parse_args();run(p.base,p.output)
