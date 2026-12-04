"""Selected surface interface routes; no period stepping or solver search."""
import argparse,json,subprocess,sys
from pathlib import Path
from run import ROOT
def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--sequence',required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';base=a.work/('priority04-canonical-'+a.opt)
    cache=base/('surface-rain-025' if (base/'surface-rain-025/build.json').exists() else 'andelst-compound-020')/'build.json'
    for mode in ('rain','canopy','original'):
        label='surface-'+mode+'-'+a.sequence;out=raw/('surface-'+mode+'-'+a.opt+'-'+a.sequence)
        args=[sys.executable,'-B',str(ROOT/'tests/macro_core/andelst.py'),'--original-criteria','--opt',a.opt,
          '--cache',str(cache),'--initial',str(raw/'original-initialization-003/result.json'),
          '--request',str(raw/'original-request-surface-007/result.json'),
          '--root-context',str(raw/'original-request-surface-007/root-context.bin'),
          '--surface-context',str(raw/'original-request-surface-007/demand-context.bin'),
          '--original-case',str(a.work/'macro-complete01-O2/original-worker-reference/distribution/SWAP_4.3.1/cases/3.macroporeflow'),
          '--build-dir',str(base/label),'--result-dir',str(out)]
        if mode!='original':args+=['--verify-surface-runtime',mode]
        result=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,timeout=240)
        (out/'driver.json').write_text(json.dumps(dict(argv=args,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr),indent=2)+'\n')
        d=json.loads((out/'result.json').read_text());print(a.opt,mode,d['complete'],len(d['runs']),flush=True)
        assert result.returncode==0 and d['complete'],result.stderr+'\n'+result.stdout[-3000:]
        cache=base/label/'build.json'
if __name__=='__main__':main()
