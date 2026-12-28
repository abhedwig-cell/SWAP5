"""Reproduce the two private storage experiments and retain exact refusal evidence."""
from observe import *
import shadow, limit36

DAYS=[104,300,301,410,438]

def receipt(p,n,record):
    lines=(p/'stdout').read_text().splitlines()
    check(sha(p/'end.bin-initial.bin')==record['initial'],'start')
    raw=dict(stdout=sha(p/'stdout'),initial=record['initial'])
    if n in [300,301]:
        check(sha(p/'end.bin')==record['final'],'wet endpoint')
        check(sha(p/'flux.bin')==record['flux'] and sha(p/'state.bin')==record['state'],'wet trace')
        return dict(**raw,accepted=True,final=record['final'])
    check('PROJECT_REFUSAL accepted complete interval' in lines[-1] and not (p/'end.bin').exists(),'refusal')
    last=lines[-2].split()
    check(last[0]=='PROJECT_INTERVAL' and int(last[4])==10 and int(last[6])==int(last[8])==0 and int(last[7])>0,'temporal failure')
    splits=[line.split() for line in lines if 'OBS34_SPLIT' in line]
    check(1<=len(splits)<=32,'bounded subdivisions')
    digests=[]
    for j,row in enumerate(splits,1):
        a,b=[p/f'end.bin.{side}{j}' for side in ('pre','post')]
        check(a.read_bytes()==b.read_bytes() and int(row[1])==j,'rollback')
        digests.append(sha(a))
    retained=p/'end.bin-retained.bin'
    check(sha(retained)==digests[-1],'last retained bytes')
    return dict(**raw,accepted=False,start=float(last[2]),attempted_end=float(last[3]),temporal_rejections=int(last[7]),
                solver_rejections=int(last[6]),mass_rejections=int(last[8]),rollback=digests)

def extract(root,proof,opt):
    result={}
    for n in DAYS:
        k=str(n)
        row=proof[f'v{opt}-1/{n}']
        record=dict(initial=row['start'],**{i:row[i] for i in ('final','state','flux')})
        obs=root/('shadow'+opt)/k
        for name,field in [('state.bin','state'),('flux.bin','flux'),('end.bin','final'),('stdout','stdout')]:
            check(sha(obs/name)==row[field],'observer altered trajectory')
        result[k]=dict(shadow=sha(obs/'shadow.bin'),hypothetical=shadow.match(obs),
                       historical=receipt(root/('limit'+opt)/k,n,record),
                       zero_deadband=receipt(root/('continuous'+opt)/k,n,record))
    return result

def run(root,host,meta,bundle,seeds,opt,proof,expected):
    for kind in ('shadow','limit','continuous'):
        wd=root/(kind+opt)
        if kind=='shadow':
            _,exe=shadow.instrument(bundle,host,wd)
        else:
            _,exe=limit36.instrument(bundle,host,wd,kind=='continuous')
        for n in DAYS:
            p=wd/str(n)
            seed=seeds/f'{n-1}.bin'
            check(sha(seed)==proof[f'v{opt}-1/{n}']['start'],'seed')
            try:
                day(bundle,meta,exe,seed,n,p,None)
            except ValueError:
                if kind=='shadow' or n in (300,301) or not (p/'stdout').is_file():
                    raise
                check(b'PROJECT_REFUSAL accepted complete interval' in (p/'stdout').read_bytes(),'wrong refusal')
    check(extract(root,proof,opt)==expected,'changed bounds evidence')
