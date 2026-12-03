"""One fixed old-support bracket optimization; all source/quad/work caps retained."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'seven-event'
def run(opt,smooth=False,weighted=False,stable=False,bounded=False):
    label='bounded' if bounded else 'stable' if stable else ('weighted' if weighted else ('smooth' if smooth else 'bracket'))
    folder=Path(RES[opt]['path'])/('worker-science03-seven-'+label+'-oracle');folder.mkdir(exist_ok=True)
    source=REPO/'tests/macro_complete01'/('science03_bounded_mean_source_oracle.f90' if bounded else 'science03_stable_lag_source_oracle.f90' if stable else ('science03_weighted_source_oracle.f90' if weighted else ('science03_smooth_polynomial_oracle.f90' if smooth else 'science03_bracketed_polynomial_oracle.f90')));rule=source.with_name('science03_reference_gauss.f90');exe=folder/'oracle.exe'
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    build=command([COMPILER,*flags,rule,source,'-o',exe],folder);assert build['returncode']==0,build
    inputs=[('seven',RAW/(opt+'-oracle-input.txt')),('five',ROOT/'lower-bound-source'/(opt+'-input.txt'))]
    results=[]
    for case,inp in inputs:
        native=command([exe,inp],RAW)
        results.append(dict(case=case,input=str(inp),input_sha256=sha(inp),native=native))
        print(opt,case,native['returncode'],native['stdout'][-900:])
    r=dict(build=build,source=str(source),source_sha256=sha(source),rule=str(rule),rule_sha256=sha(rule),executable=str(exe),executable_sha256=sha(exe),results=results,full_macro_goal_achieved=False)
    (RAW/(opt+'-'+label+'-oracle.json')).write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1],'smooth' in sys.argv[2:],'weighted' in sys.argv[2:],'stable' in sys.argv[2:],'bounded' in sys.argv[2:])
