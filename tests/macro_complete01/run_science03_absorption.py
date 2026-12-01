"""Exact original point exchange controls and explicitly changed gate experiment."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile
sys.path.insert(0,str(Path(__file__).parent))
from run_science03 import COMPILER,REPO,RECORD,SOURCES,OUTPUT,command,sha

def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    base=Path(resources[opt]['path'])/'worker-science03-absorption-component-r1'
    base.mkdir(exist_ok=False)
    with zipfile.ZipFile(REPO/'reference/swap-4.3.1/source-archives/SWAP.ZIP') as archive:
        text=archive.read('SWAP/macrorate.f90').decode('utf-8-sig').replace('\r\n','\n')
    begin=re.search(r'^      subroutine SATFLOW\(',text,re.M).start()
    end=re.search(r'^      subroutine RAPIDDRAIN\(',text,re.M).start()
    original=text[begin:end]
    old='H(ic) < cofgen(9,lay)-1.d-8 .AND. HMp > 1.d-8'
    assert original.count(old)==1
    changed=original.replace(old,'H(ic) < 0.d0 .AND. HMp > 1.d-8')
    results=[]
    for label,source in [('ORIGINAL',original),('EXPERIMENTAL_GATE_ZERO',changed)]:
        folder=base/label;folder.mkdir()
        path=folder/'exchange.f90';path.write_text(source,encoding='utf-8')
        executable=folder/'probe.exe'
        flags=['-'+opt,'-finit-local-zero','-ffree-line-length-none']
        if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
        compile_result=command([COMPILER,*flags,SOURCES/'science03_absorption_fixture.f90',path,SOURCES/'science03_absorption_probe.f90','-o',executable],folder)
        (folder/'COMPILE.json').write_text(json.dumps(compile_result,indent=2));assert compile_result['returncode']==0,compile_result
        controls=[('ORIGINAL_INPUT',[]),('COUNTERFACTUAL_HE0',['HE0'])] if label=='ORIGINAL' else [('ORIGINAL_INPUT',[]),('COUNTERFACTUAL_UNIT_FACTOR',['ORIGINAL','UNIT_FACTOR'])]
        for case,args in controls:
            result=command([executable,*args],folder)
            (folder/(case+'.json')).write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
            rows=[]
            for line in result['stdout'].splitlines():
                t=line.split();rows.append({'centre':float(t[1]),'epsilon':float(t[2]),'side':int(t[3]),'unsaturated_amount':float(t[4]),'saturated_amount':float(t[5]),'total_amount':float(t[6])})
            results.append({'operator':label,'case':case,'optimization':opt,'flags':flags,'seconds':result['seconds'],'executable_sha256':sha(executable),'source_sha256':sha(path),'fixture_sha256':sha(SOURCES/'science03_absorption_fixture.f90'),'input_probe_sha256':sha(SOURCES/'science03_absorption_probe.f90'),'rows':rows})
    out={'results':results,'scope':'Original unchanged SATFLOW/ABSORPTION bodies, or one explicitly changed Darcy head selector; declared smooth manufactured theta(h), constantK=.25 and geometry. Not full original WATCON, current Andelst soil evaluation, accepted macro state or a production patch.','initialization_policy':'-finit-local-zero matches current original-provider compiler policy; no uninitialized-local failure is inferred from a different compiler policy.'}
    target=OUTPUT/('absorption-'+opt+'.json')
    if target.exists():
        pilot=OUTPUT/('absorption-'+opt+'-initial-nominal-boundary.json')
        assert not pilot.exists();pilot.write_bytes(target.read_bytes())
    target.write_text(json.dumps(out,indent=2))
    print(json.dumps({'opt':opt,'routes':len(results),'max_seconds':max(r['seconds'] for r in results)}))

def assess():
    a=json.loads((OUTPUT/'absorption-O0.json').read_text());b=json.loads((OUTPUT/'absorption-O2.json').read_text())
    for ra,rb in zip(a['results'],b['results']):assert ra['rows']==rb['rows']
    observations=[]
    for result in b['results']:
        pairs={}
        for row in result['rows']:pairs.setdefault((row['centre'],row['epsilon']),{})[row['side']]=row
        jumps=[{'centre':c,'epsilon':e,'minus':sides[-1]['total_amount'],'plus':sides[1]['total_amount'],'jump':sides[1]['total_amount']-sides[-1]['total_amount']} for (c,e),sides in pairs.items()]
        observations.append({'operator':result['operator'],'case':result['case'],'jumps':jumps})
        if result['operator']=='ORIGINAL' and result['case']=='ORIGINAL_INPUT':
            near=[x for x in jumps if x['centre']==0 and x['epsilon']<=1e-7]
            assert all(x['minus']==0 and abs(x['plus']-.002)<1e-9 for x in near)
            assert all(abs(x['jump'])>.004 for x in jumps if x['centre']<-9 and x['epsilon']<=1e-7)
        if result['operator']=='EXPERIMENTAL_GATE_ZERO' and result['case']=='ORIGINAL_INPUT':
            near=[x for x in jumps if x['centre']==0]
            slopes=[abs(.002-x['minus'])/x['epsilon'] for x in near]
            assert slopes[-1]>1000*slopes[0]
            result['near_zero_secant_slopes']=slopes
            assert abs(near[-1]['jump'])<1e-8
        if result['case']=='COUNTERFACTUAL_UNIT_FACTOR':assert all(abs(x['jump'])<1e-10 for x in jumps if x['centre']==0 and x['epsilon']<=1e-7)
    report={'scope':a['scope'],'O0_O2_rows_exact':True,'observations':observations,'raw_controls':a['results']+b['results'],'findings':['Pristine point exchange has a finite gap at the configured air-entry Darcy gate and at h=0 for positive wet-pore head, in this fixed-contact manufactured constitutive limit.','Changing only the test Darcy selector to h<0 removes that finite point jump but does not yield a generally locally Lipschitz point law: original SorpFac with alpha=.5 produces a square-root wet-end correction.','The counterfactual unit SorpFac removes that cusp here; it changes physical parameters and is a discriminator, not a recommended correction.','HE0 alone retains the original1e-8 negative-head deadband, so does not establish a continuous limiting point law at h=0.','These limits do not identify the sole cause of day66 or prove full original root nonexistence. No default, original input or native wire has changed.'],'asymptotic':'With smooth theta_s-theta~c*(-h), constant K and0<SorpFacParl<1, original multiplier=1-(1-SorpFacParl)*(deficit/(theta_s-theta_r))^alpha. For alpha=.5 and a nonzero Darcy head difference, the corrected point flux differs from its limit by O(sqrt(-h)); derivative is unbounded.','production_disposition':'OriginalV44 retained. Gate-zero is a test-only changed operator; a continuity repair alone is insufficient to justify semismooth Newton or a history/native law.'}
    (RECORD/'SCIENCE03_POINT_CONTACT.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'O0_O2_exact':True,'routes':len(report['raw_controls']),'finite_gap_and_square_root_cusp_confirmed':True}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['O0','O2','assess']);args=p.parse_args()
    assess() if args.action=='assess' else run(args.action)
