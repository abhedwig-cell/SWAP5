"""One independent real128 check of the newly admitted literal five-grown-frame event."""
import json,sys
from decimal import Decimal as D
from pathlib import Path
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'lower-bound-source';RAW.mkdir(exist_ok=True)
def run(opt):
    replay=json.loads((PREVIOUS.parent/'lower-sign'/(opt+'-result.json')).read_text())
    candidate=json.loads((PREVIOUS.parent/'lower-bound-continuation'/(opt+'-lower-bound-candidate.json')).read_text())
    frames=[]
    for l in replay['native']['stdout'].splitlines():
        t=l.split()
        if t and t[0]=='LOWER_FRAME' and t[1]=='1':
            v=t[2:];frames.append([*v[:4],repr(.05),repr(.05),*v[4:]])
    assert len(frames)==6
    lines=[l.split() for l in candidate['native']['stderr'].splitlines()]
    roots=[t for t in lines if t and t[0]=='REFINE_ROOT_PREPARATION'];assert len(roots)==2
    day=roots[-1][3];begin=frames[-1][1]
    points=[t for t in lines if t and t[0]=='REFINE_SOURCE_QUERY' and float(t[1])==float(begin) and float(t[2])==float(day)]
    assert points and points[-1][6]=='T';point=points[-1]
    frames.append([begin,day,frames[-1][3],repr(.405),repr(.05),repr(.05),frames[-1][-1],point[3]])
    template=(PREVIOUS.parent/'grown-source'/(opt+'-case5-oracle-input.txt')).read_text().splitlines()
    header=template[1].split();header[0]=day
    rows=['1 7 8 0',' '.join(header),template[2],*template[3:11]]
    for f in frames:rows.extend([' '.join(f[:4]),' '.join(f[4:])])
    rows.extend([' '.join(['0',point[3],'1','1.5',repr(.33),'0','0','0','0','0','0',repr(float(day)-float(begin))]),*template[18:]])
    path=RAW/(opt+'-input.txt');path.write_text('\n'.join(rows)+'\n')
    oracle=json.loads((PREVIOUS.parent/'refined-source'/(opt+'-result.json')).read_text())
    assert sha(oracle['executable'])==oracle['executable_sha256']
    r=command([oracle['executable'],path],RAW)
    result=dict(native=r,input_sha256=sha(path),source_point=point,physical_frames=frames,
        executable=oracle['executable'],executable_sha256=sha(oracle['executable']),oracle_source_sha256=oracle['source_sha256'],
        status='INDEPENDENT_FIVE_GROWN_EVENT_SOURCE_REFUSED_REQUIRES_DIAGNOSIS',full_macro_goal_achieved=False)
    if r['returncode']==0:
        t=r['stdout'].splitlines()[-1].split();assert int(t[0])<=20000 and int(t[1])<=64 and int(t[2])<=256
        q=list(map(D,t[3:]));result['reference_error']=str(abs(q[0]-D(point[10])));result['rate_error']=str(abs(q[4]-D(point[9])))
        assert D(result['reference_error'])<D('2e-19') and D(result['rate_error'])<D('2e-18')
        result['status']='INDEPENDENT_FIVE_GROWN_EVENT_SOURCE_PASS'
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,result['status'],r['stdout'],r['stderr'])
def adaptive(opt,polynomial=False):
    from run_science03 import COMPILER
    from run_science03_geometry import RES
    old=json.loads((RAW/(opt+'-result.json')).read_text())
    label='polynomial' if polynomial else 'adaptive'
    source=Path(__file__).with_name('science03_lower_bound_polynomial_oracle.f90' if polynomial else 'science03_lower_bound_source_oracle.f90')
    rule=source.with_name('science03_reference_gauss.f90')
    folder=Path(RES[opt]['path'])/('worker-science03-lower-bound-polynomial-oracle' if polynomial else 'worker-science03-lower-bound-oracle');folder.mkdir(exist_ok=True)
    exe=folder/'oracle.exe';flags=['-'+opt,'-std=f2008','-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    build=command([COMPILER,*flags,rule,source,'-o',exe],folder);assert build['returncode']==0,build
    native=command([exe,RAW/(opt+'-input.txt')],folder)
    result=dict(native=native,build=build,source=str(source),source_sha256=sha(source),
        rule_source=str(rule),rule_sha256=sha(rule),executable=str(exe),executable_sha256=sha(exe),
        input_sha256=old['input_sha256'],source_point=old['source_point'],physical_frames=old['physical_frames'],
        status='ADAPTIVE_INDEPENDENT_FIVE_GROWN_EVENT_SOURCE_REFUSED_REQUIRES_DIAGNOSIS',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+label+'-progress.json')).write_text(json.dumps(result,indent=2)+'\n')
    if native['returncode']==0:
        t=native['stdout'].splitlines()[-1].split();assert int(t[0])<=20000 and int(t[1])<=64 and int(t[2])<=256
        q=list(map(D,t[3:]));point=old['source_point']
        result['reference_error']=str(abs(q[0]-D(point[10])));result['rate_error']=str(abs(q[4]-D(point[9])))
        result['status']='ADAPTIVE_INDEPENDENT_FIVE_GROWN_EVENT_SOURCE_PASS' if D(result['reference_error'])<D('2e-19') and D(result['rate_error'])<D('2e-18') else 'INDEPENDENT_FIVE_GROWN_EVENT_SOURCE_COMPARISON_FAIL'
    (RAW/(opt+'-'+label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'],native['stdout'],native['stderr'])
if __name__=='__main__':
    if len(sys.argv)>2:adaptive(sys.argv[1],sys.argv[2]=='polynomial')
    else:run(sys.argv[1])
