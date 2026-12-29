"""Compile one current driver; execute explicit lower boundary sign combinations."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science69.build_run import main as build
H=lambda b:hashlib.sha256(b).hexdigest()
CASES={'out_heat_in':(-25,100),'out_heat_out':(-25,-100),'in_heat_in':(25,100),'in_heat_out':(25,-100)}
def main(output,opt,cache):
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    output.mkdir(exist_ok=False)
    build(output/'zero',opt,cache,None,[1,2])
    original=json.loads((output/'zero/BUILD.json').read_bytes())
    for label,(flux,heat) in CASES.items():
        target=output/label;target.mkdir();report={**original,'events':[],'boundary_case':dict(label=label,flux_cm_day=flux,heat_in_J_m2=heat),'status':'RUNNING'}
        for name in ['joint66.exe','original-warm34.bits']:shutil.copyfile(output/'zero'/name,target/name)
        exe=output/'zero/joint66.exe';assert H(exe.read_bytes())==report['executable_sha256']
        def save():(target/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
        save()
        for grid in report['grids']:
            n=grid['nodes'];folder=target/('N'+str(n));folder.mkdir();hot=folder/'hot';cold=folder/'cold';hot.mkdir();cold.mkdir()
            for mode,cwd,checkpoint in [('hot',hot,'-'),('cold',cold,hot/'checkpoint.bin')]:
                argv=list(map(str,[exe,mode,*grid['context_ids'],checkpoint,n,target/'original-warm34.bits',flux,heat]));start=time.monotonic()
                try:r=subprocess.run(argv,cwd=cwd,capture_output=True,timeout=120,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
                except subprocess.TimeoutExpired as e:
                    (cwd/'stdout.txt').write_bytes(e.stdout or b'');(cwd/'stderr.txt').write_bytes(e.stderr or b'');report['events'].append(dict(kind=mode,nodes=n,command=argv,status='CENSORED_TIMEOUT',timeout=120));save();raise
                (cwd/'stdout.txt').write_bytes(r.stdout);(cwd/'stderr.txt').write_bytes(r.stderr)
                report['events'].append(dict(kind=mode,nodes=n,command=argv,returncode=r.returncode,seconds=time.monotonic()-start));save();r.check_returncode()
            assert (hot/'final.bin').read_bytes()==(cold/'final.bin').read_bytes()
        report['status']='ACTUAL_GENERIC_WARM_TRANSACTIONS_EXECUTED_INDEPENDENT_READ_PENDING';save()
    assert actual==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    result=dict(actual_source=actual,optimization=opt,cases=['zero',*CASES],actual_component_processes=20,independent_read_pending=True,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'RESULT69.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--core-cache',type=Path);a=p.parse_args();main(a.output.resolve(),a.optimization,a.core_cache.resolve() if a.core_cache else None)
