"""One-day upper bound interventions in 4.3.1, from the unchanged prior history."""
from compare36 import *

def effects(root,records,targets):
    daily=np.loadtxt(root/'event0/obs_water/daily34.txt')
    report={}
    for n in targets:
        p=root/f'cap{n}'
        receipt=json.loads((p/'receipt.json').read_text())
        rows=(p/'obs_water/daily34.txt').read_bytes().splitlines()
        base=(root/'event0/obs_water/daily34.txt').read_bytes().splitlines()
        require(len(rows)==len(base)==482 and rows[:n]==base[:n],'Different incoming history')
        require(receipt['returncode']==100 and sha(p/'macrorate.f90')==receipt['modified'],'Intervention provenance')
        ref=original(root/'event0/obs_water',n,True,daily)
        test=original(p/'obs_water',n,False,daily,history=n)
        trial_run=trial(root/f'vO2-1/{n}',n,daily,None)
        reference=records[str(n)]['runs']['original']
        candidate=records[str(n)]['runs']['candidate']
        changed=metrics(test)
        deltas={}
        for field in ('gwl_cm','time_mean_cm','exchange_cm','rapid_cm','bottom_cm','top_cm'):
            deltas[field]=dict(change=changed[field]-reference[field],
                               original_gap=candidate[field]-reference[field],
                               residual_gap=candidate[field]-changed[field])
        report[n]=dict(receipt=receipt,exact_endpoint=rows[n]==base[n],modified=changed,
                       effect=deltas,original_to_modified=contrast(ref,test),
                       modified_to_trial=contrast(test,trial_run))
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('metrics',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--days',type=int,nargs='+',default=[104,301,410,438])
    args=parser.parse_args()
    args.output.write_text(json.dumps(effects(args.root,json.loads(args.metrics.read_text()),args.days),indent=2,allow_nan=False)+'\n')
