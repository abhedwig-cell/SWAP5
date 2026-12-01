"""Validate every isolated nominal root against compiled original/candidate kernels."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from run_science03 import COMPILER,REPO,RECORD,SOURCES,OUTPUT,command,sha

def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text());root=Path(resources[opt]['path'])
    base=root/'worker-science03-multiroot';base.mkdir(exist_ok=False)
    results=[]
    for label in ('ORIGINAL','EXPERIMENTAL_GATE_ZERO'):
        build=base/label;build.mkdir()
        source=build/'exchange.f90';source.write_bytes((root/'worker-science03-absorption-component-r1'/label/'exchange.f90').read_bytes())
        data=build/'MULTIROOT_HEADS.txt';data.write_bytes((OUTPUT/data.name).read_bytes())
        flags=['-'+opt,'-finit-local-zero','-ffree-line-length-none']
        if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
        executable=build/'probe.exe'
        result=command([COMPILER,*flags,SOURCES/'science03_absorption_fixture.f90',source,SOURCES/'science03_multiroot_probe.f90','-o',executable],build)
        (build/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
        result=command([executable],build);(build/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
        rows=[]
        for line in result['stdout'].splitlines():
            t=line.split();rows.append({'index':int(t[1]),'head':float(t[2]),'matrix':float(t[3]),'macro':float(t[4]),'exchange_amount':float(t[5]),'matrix_step_residual':float(t[6]),'water_inventory_error':float(t[7]),'Darcy_dominant_event_ends':t[8]=='T'})
        results.append({'operator':label,'optimization':opt,'seconds':result['seconds'],'flags':flags,'executable_sha256':sha(executable),'source_sha256':sha(source),'input_sha256':sha(data),'probe_sha256':sha(SOURCES/'science03_multiroot_probe.f90'),'rows':rows})
    (OUTPUT/('multiroot-'+opt+'.json')).write_text(json.dumps(results,indent=2))
    print(json.dumps({'opt':opt,'routes':2,'max_seconds':max(r['seconds'] for r in results)}))

def assess():
    results=[json.loads((OUTPUT/('multiroot-'+v+'.json')).read_text()) for v in ('O0','O2')]
    for group in results:
        original,candidate=group
        assert all(abs(r['water_inventory_error'])<1e-14 for item in group for r in item['rows'])
        assert all(abs(r['matrix_step_residual'])<1e-13 and r['Darcy_dominant_event_ends'] for r in candidate['rows'])
        assert all(r['matrix_step_residual']>.009 for r in original['rows'][:2])
        assert abs(original['rows'][2]['matrix_step_residual'])<1e-13
    maximum=max(abs(a['matrix_step_residual']-b['matrix_step_residual']) for ga,gb in zip(results[0],results[1]) for a,b in zip(ga['rows'],gb['rows']))
    report={'scope':'Changed gate-zero plus common END-state macro level, isolated one active wall cell with manufactured linear wet retention, constant conductivity and declared geometry. Not original temporal coupling, full Richards or day66.','certificate':'SCIENCE03_MULTIROOT.json: exact nominal rational cubic root count; native source calls separately check Darcy dominance and floating residuals.','root_witnesses':results,'O0_O2_max_residual_difference':maximum,'O0_O2_all_rows_exact':all(a['rows']==b['rows'] for a,b in zip(results[0],results[1])),'max_candidate_residual':max(abs(r['matrix_step_residual']) for group in results for r in group[1]['rows']),'meaning':'Three distinct conservative end-step solutions are compatible with the compiled changed point law. Continuity and exact Jacobian evaluation do not imply root uniqueness. The unchanged original gate is a distinct operator and refuses the two negative-head candidate roots in this same held-state kernel comparison.','limitations':'Exact-root count applies to nominal real coefficients and the stated bounded manufactured family. Floating source witnesses are not interval enclosures of the whole code. Nonlocal floor inactive here; current original model root status remains UNKNOWN.'}
    (RECORD/'SCIENCE03_MULTIROOT_NATIVE.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'roots_per_opt':3,'max_candidate_residual':report['max_candidate_residual'],'O0_O2_exact':report['O0_O2_all_rows_exact']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['O0','O2','assess']);args=p.parse_args();assess() if args.action=='assess' else run(args.action)
