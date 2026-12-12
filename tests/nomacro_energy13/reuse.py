"""Feed immutable, previously accepted E12 trajectories to the new ledger only.

No thermal solver, historical period, table lookup or application is rerun.
Original HTTP archives and original primitive packets/results remain authority.
"""
import argparse,hashlib,io,json,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
from run import ROOT,packet,write_packet,parse,sha
from oracle import observe
sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import read_request,read_result,FLAGS

DATA='f8fbe82c8df0cee9f5de513f69e6e169a108428a'
RAW='integration/nomacro-energy12/RAW/ENERGY12_RAW_V1.zip'
RAW_SHA='d79b88efdbed3910a9bd204058560704381d965b5a2fbebe4af52c943912b963'
HTTP={
 '16102807542':'975d52d76860a8ebfc0badf0a51038bf37a365bcc7b0ec64c630c6801e39e217',
 '16102058224':'343a2daef7cfd74ed0d007fa29ec7c4328bd51c963112393c7ba0bc24b1f9e04',
 '16102039757':'3c5b478efcd6a8149c371bc8f9162380a02ffc63f52fad4c0e42e894398c0ace',
 '16101537743':'1620d9dcbb22f4bce616f062c545fb2504e7e7a3fa778e16c2e4b0eed0cd570a'}

def convert(old,q):
    n=len(old['dz']);c=packet(n,(1,4));c['conduction_role']=2
    c['phase_owner']='EXACT_ACCEPTED_E12_LIQUID_DRY_GAS_TRAJECTORY'
    c['conduction_owner']='EXACT_E12_ACCEPTED_APPARENT_FACE_AMOUNTS'
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float
        def f(x):return float(x)
        c['tref']=old['reference'];c['tmin']=0.;c['tmax']=max(100.,max(q['temperature'])+1)
        c['cp']=[f(ex(old['water_cp'])*D(1000)),f(ex(old['gas_cp'])*D(1000000)/D('1.2'))]
        c['solid']=[f(ex(a)*ex(dz)*D(10000)) for a,dz in zip(old['solid'],old['dz'])]
        c['t0']=old['temperature0'][:];c['t1']=q['temperature'][:]
        for key in ('m0','m1'):
            theta=old['water'+key[-1]]
            c[key][0]=[f(ex(t)*ex(dz)*D(10)) for t,dz in zip(theta,old['dz'])]
            c[key][1]=[f((ex(por)-ex(t))*ex(dz)*D('.012')) for por,t,dz in zip(old['porosity'],theta,old['dz'])]
        for i,phase,scale in [(0,'water',D(10)),(1,'gas',D('.012'))]:
            for dest,orig in [('face','face'),('source_in','in'),('source_out','out')]:
                c[dest][i]=[f(ex(v)*scale) for v in old[phase+'_'+orig]]
            c['source_t'][i]=old[phase+'_source_t'][:];c['source_t_known'][i]=old[phase+'_source_available'][:]
            c['boundary_t'][i]=old[phase+'_boundary_t'][:];c['boundary_t_known'][i]=old[phase+'_boundary_available'][:]
        c['conduction']=[f(ex(x)*D(10000)) for x in q['conductive']]
    return c

def qualify(output,build,raw_path=None):
    output.mkdir(parents=True,exist_ok=False)
    raw=Path(raw_path).read_bytes() if raw_path else subprocess.check_output(['git','show',DATA+':'+RAW],cwd=ROOT)
    assert sha(raw)==RAW_SHA
    original=zipfile.ZipFile(io.BytesIO(raw));assert original.testzip() is None
    identity=json.loads((build/'BUILD.json').read_text());exe=build/('driver.exe' if sys.platform=='win32' else 'driver')
    assert sha(exe.read_bytes())==identity['executable_sha256']
    assert sha((ROOT/'src/process/mod_phase_energy13.f90').read_bytes())==identity['production_sha256']
    control=build/'control.txt';results={}
    for artifact,expected in HTTP.items():
        body=original.read('audit/'+artifact+'.zip');assert sha(body)==expected
        z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
        prefixes=sorted(x[:-len('input.json')] for x in z.namelist() if x.startswith('qualification/primitive/old-') and x.endswith('/input.json'))
        assert len(prefixes)==12
        for prefix in prefixes:
            name=artifact+'-'+prefix.split('/')[-2];d=output/name;d.mkdir()
            src=json.loads(z.read(prefix+'input.json'));old=src['case']
            framed=read_request(iter(z.read(prefix+'request.txt').decode().splitlines()))
            expected_request=dict(old)
            for flag in FLAGS:expected_request.setdefault(flag,False)
            assert framed==expected_request
            q=read_result(iter(z.read(prefix+'result.txt').decode().splitlines()),len(old['dz']));assert q['status']==0
            assert b'REQUEST_BYTE_EXACT_AND_SAME_PROCESS_CONTROL_RETRY_PASS' in z.read(prefix+'stdout')
            c=convert(old,q);(d/'request.json').write_text(json.dumps(c,indent=2)+'\n');write_packet(d/'request.txt',c)
            # Only the new read-only ledger is executed. All old T/face/state
            # values above come from the original already accepted HTTP bytes.
            r=subprocess.run([str(exe),str(control),str(d/'request.txt')],cwd=d,capture_output=True)
            (d/'stdout').write_bytes(r.stdout);(d/'stderr').write_bytes(r.stderr);assert r.returncode==0,r.stderr
            assert (d/'request-before.bin').read_bytes()==(d/'request-after.bin').read_bytes()
            assert (d/'control-before.txt').read_bytes()==(d/'control-retry.txt').read_bytes()
            actual=parse(d/'result.txt');assert actual['status']==0,(name,actual)
            ref=observe(c);(d/'REFERENCE.json').write_text(json.dumps(ref,indent=2)+'\n')
            for k,values in ref.items():
                limits=[D('6.25e-14')]*len(values) if k in ('mass_residual','phase_column') else [D('6.25e-7')]*len(values)
                if k=='columns':limits[:2]=[D('6.25e-14')]*2
                assert all(abs(D.from_float(v)-D(x))<=tol for v,x,tol in zip(actual[k],values,limits)),(name,k)
            assert max(abs(D(x)) for x in ref['mass_residual']+ref['phase_column']+ref['columns'][:2])<=D.from_float(1.e-12)
            assert max(abs(D(x)) for x in ref['energy_residual']+[ref['columns'][2]])<=D.from_float(1.e-5)
            originals={p:sha(z.read(prefix+p)) for p in ('input.json','request.txt','result.txt','stdout','stderr')}
            results[name]=dict(original_HTTP_sha256=expected,original_members=originals,actual=actual,
              max_independent_energy_residual=str(max(abs(D(x)) for x in ref['energy_residual']+[ref['columns'][2]])))
    result=dict(status='EXACT_E12_TRAJECTORY_REUSE_PASS',original_data=DATA,original_RAW_sha256=RAW_SHA,
      build=identity,trajectories=results,new_ledger_evaluations=len(results),repeated_thermal_or_historical_runs=0,
      excluded_tillage_bottom9_model_and_negative_selections=0,whole_swap_energy_qualified=False)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],len(results));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--raw',type=Path)
    a=p.parse_args();qualify(a.output.resolve(),a.build.resolve(),a.raw)
