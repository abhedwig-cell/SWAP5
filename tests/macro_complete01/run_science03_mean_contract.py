"""Exact physical-age diagnostic; no source quadrature or model proposal."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'mean-contract';RAW.mkdir(exist_ok=True)
def run(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-mean-contract';folder.mkdir(exist_ok=True)
    source=REPO/'tests/macro_complete01/science03_mean_contract_probe.f90';rule=source.with_name('science03_reference_gauss.f90');exe=folder/'contract.exe'
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    build=command([COMPILER,*flags,rule,source,'-o',exe],folder);assert build['returncode']==0,build
    inp=ROOT/'seven-event'/(opt+'-oracle-input.txt');native=command([exe,inp],RAW)
    result=dict(build=build,source=str(source),source_sha256=sha(source),rule=str(rule),rule_sha256=sha(rule),executable=str(exe),executable_sha256=sha(exe),input=str(inp),input_sha256=sha(inp),native=native,full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,native['returncode']);print(native['stdout']);assert native['returncode']==0,native
if __name__=='__main__':run(sys.argv[1])
