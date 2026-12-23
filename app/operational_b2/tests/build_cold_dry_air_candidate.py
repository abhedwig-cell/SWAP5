"""Recompile ALL 270 immutable2a postimages with scoped numerical additions.

No original object is linked. This is a NOT_QUALIFIED field candidate, not an
operational population build and not permission to change native input bytes.
"""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, time
from pathlib import Path


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def main():
    parser=argparse.ArgumentParser();parser.add_argument('out',type=Path)
    parser.add_argument('--donor',type=Path,required=True);parser.add_argument('--checks',type=Path,required=True)
    a=parser.parse_args();out=a.out.resolve();out.mkdir(exist_ok=False)
    donor=a.donor.resolve();old=donor/'gnu';gnu=out/'gnu';src=gnu/'source';src.mkdir(parents=True)
    b=json.loads((donor/'BUILD_OPERATIONAL.json').read_text());checks=json.loads(a.checks.read_text())
    assert checks['status']=='PASS_O0_O2' and b['object_count']==270
    app=Path(__file__).resolve().parents[1]
    for name,digest in b['compiled_source_sha256'].items():assert sha(old/'source'/name)==digest,name
    for p in (old/'source').iterdir():
        if p.is_file():shutil.copyfile(p,src/p.name)
    for name,digest in checks['generators'].items():
        p=app/(name+'.py');assert sha(p)==digest,name;shutil.copyfile(p,out/p.name)
    hint=load('hint',out/'material_coordinate_hint_patch.py')
    hint.patch_shared(src/'mod_b2_shared_surface_energy.f90')
    hint.patch_ground(src/'mod_operational_b2_ground_closure.f90')
    for name in ['phase_event_newton_patch','cold_air_branch_retry_patch','cold_dry_air_retry_patch']:
        load(name,out/(name+'.py')).patch_shared(src/'mod_b2_shared_surface_energy.f90')
    if 'ground_endpoint_chart_retry_patch' in checks['generators']:
        load('endpoint',out/'ground_endpoint_chart_retry_patch.py').patch_shared(src/'mod_b2_shared_surface_energy.f90')
    boundary=src/'mod_operational_b2_boundary.f90';s=boundary.read_text();assert s.count('  current=r\n')==1
    boundary.write_text(s.replace('  current=r\n','  current=r\n  current%operational_material_coordinate_hint=.true.\n',1),newline='\n')
    dispatch=src/'native_dispatch.f90';s=dispatch.read_text()
    anchor='  write(u,\'(a)\')\'"transfer_numerics":"EXACT_NODE_T_Q_LOCAL_CACHE",\'\n'
    assert s.count(anchor)==1
    dispatch.write_text(s.replace(anchor,anchor+
        '  write(u,\'(a)\')\'"material_coordinate_hint":"CURRENT_NATIVE_CHARTS_OPT_IN",\'\n'+
        '  write(u,\'(a)\')\'"phase_event_newton":"NEXT_ONLY_NATIVE_PHASE_KNEES",\'\n'+
        '  write(u,\'(a)\')\'"cold_search":"CURRENT_NATIVE_CHART_DRY1_CLEAR_BOUNDED_NOT_QUALIFIED",\'\n',1),newline='\n')
    pre=b['compiled_source_sha256'];post={name:sha(src/name) for name in pre}
    changed=[name for name in pre if pre[name]!=post[name]]
    assert set(changed)=={'mod_b2_shared_surface_energy.f90','mod_operational_b2_ground_closure.f90',
                         'mod_operational_b2_boundary.f90','native_dispatch.f90'}
    report=dict(status='BUILDING',scope='NOT_QUALIFIED_NUMERICAL_CANDIDATE_FROM_FROZEN_2A',
                original_build_sha256=sha(donor/'BUILD_OPERATIONAL.json'),component_checks_sha256=sha(a.checks),
                changed_sources=changed,compiled_source_sha256=post,commands=[],object_count=0)
    def save(): (out/'BUILD_COLD_CANDIDATE.json').write_text(json.dumps(report,indent=2)+'\n')
    save();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin'+os.pathsep+env['PATH']
    start=time.monotonic()
    for command in b['commands']:
        if '-c' not in command:continue
        command=[x.replace(str(old),str(gnu)) for x in command]
        cp=subprocess.run(command,cwd=gnu,env=env,capture_output=True,text=True,timeout=240)
        report['commands'].append(command)
        if cp.returncode:
            report.update(status='FAILED',error=cp.stderr);save();raise RuntimeError(cp.stderr)
        report['object_count']+=1
    assert report['object_count']==270
    response=(donor/'link_objects.rsp').read_text().replace(str(old).replace('\\','/'),str(gnu).replace('\\','/')).replace(str(old),str(gnu))
    (out/'link_objects.rsp').write_text(response)
    assert str(old) not in response and str(old).replace('\\','/') not in response
    exe=gnu/'cold_candidate.exe';command=[b['compiler'],'@'+str(out/'link_objects.rsp'),'-o',str(exe)]
    cp=subprocess.run(command,cwd=gnu,env=env,capture_output=True,text=True,timeout=60)
    assert cp.returncode==0,cp.stderr
    report.update(status='BUILT_NOT_QUALIFIED',seconds=time.monotonic()-start,executable=str(exe),
                  executable_sha256=sha(exe),compiler_sha256=sha(Path(b['compiler'])))
    save()


if __name__=='__main__':main()
