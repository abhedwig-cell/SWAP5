"""New controls on unchanged actual local binaries; do not repeat old controls."""
import argparse,copy,json,subprocess,sys
from decimal import Decimal as D
from pathlib import Path
from run import ROOT,scenarios,write_packet,parse,sha
from driver import source
from oracle import observe

def qualify(build):
    identity=json.loads((build/'BUILD.json').read_text())
    assert sha((ROOT/'src/process/mod_phase_energy13.f90').read_bytes())==identity['production_sha256']
    assert sha(source().encode())==identity['driver_sha256']
    exe=build/('driver.exe' if sys.platform=='win32' else 'driver');assert sha(exe.read_bytes())==identity['executable_sha256']
    base=scenarios()['isothermal-all-phase-counterflow'];cases={}
    c=copy.deepcopy(base);c['source_in'][0][1]=.001;c['source_t_known'][0][1]=False;cases['missing-source-donor']=(c,1)
    c=copy.deepcopy(base);c['heat'][0]=.01;c['heat'][2]=-.01;cases['local-energy-cancels-in-column']=(c,5)
    c=copy.deepcopy(base);c['m1'][0][2]-=.001;c['m1'][1][2]+=.001;cases['unreported-transfer-water-column-closes']=(c,4)
    output=build/'additional';output.mkdir(exist_ok=False);results={}
    for name,(c,status) in cases.items():
        d=output/name;d.mkdir();write_packet(d/'request.txt',c);(d/'request.json').write_text(json.dumps(c,indent=2)+'\n')
        r=subprocess.run([str(exe),str(build/'control.txt'),str(d/'request.txt')],cwd=d,capture_output=True)
        (d/'stdout').write_bytes(r.stdout);(d/'stderr').write_bytes(r.stderr);assert r.returncode==0,r.stderr
        assert (d/'request-before.bin').read_bytes()==(d/'request-after.bin').read_bytes()
        assert (d/'control-before.txt').read_bytes()==(d/'control-retry.txt').read_bytes()
        q=parse(d/'result.txt');assert q['status']==status and not q['admissible']
        if status==1:assert not q['evaluated']
        else:
            ref=observe(c);(d/'REFERENCE.json').write_text(json.dumps(ref,indent=2)+'\n')
            for k,values in ref.items():
                tol=D('6.25e-14') if k in ('mass_residual','phase_column') else D('6.25e-7')
                assert all(abs(D.from_float(v)-D(x))<=tol for v,x in zip(q[k],values)),(name,k)
            if status==5:
                assert abs(D(ref['columns'][2]))<D('1e-5') and max(abs(D(x)) for x in ref['energy_residual'])>D('.009')
            else:
                assert abs(D(ref['columns'][0]))<D('1e-12') and max(abs(D(x)) for x in ref['mass_residual'])>D('.0009')
        results[name]=q
    result=dict(status='ADDITIONAL_LOCAL_VS_COLUMN_AND_MISSING_DONOR_REFUSALS_PASS',build=identity,results=results,
      repeated_old_component_controls=0,repeated_thermal_or_historical_runs=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);a=p.parse_args();qualify(a.build.resolve())
