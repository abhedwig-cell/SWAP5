"""Replay the private MOD34-key experiment, with no export of restart files."""
from test_301 import *


def replay(bundle, archive, records, limit, cross=None, reference=None):
    require(digest(archive)==ARCHIVE,'MOD34 archive mismatch')
    meta, base = project.verify_bundle(bundle)
    config = meta['build']
    native = bundle/'input/native-input'
    mat = (native/'material.bin').read_bytes()
    for row in config['compile']:
        require(digest(Path(row['object']))==row['object_sha256'],row['source'])
    expected = [json.loads(l) for l in records.read_text().splitlines()]
    require(1<=limit<=len(expected)<=481,'Invalid period')
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(archive) as tar:
        work = Path(tmp)
        exe = compile_trial(work,bundle,tar,config,base,'both',False)
        experiments = []
        if cross is not None:
            auxiliary, binary = project.verify_bundle(cross)
            for row in auxiliary['build']['compile']:
                require(digest(Path(row['object']))==row['object_sha256'],row['source'])
            for half in [False, True]:
                directory = work/('short' if half else 'normal')
                directory.mkdir()
                other = compile_trial(directory,bundle if half else cross,tar,config if half else auxiliary['build'],
                                      base if half else binary,'both',False,half)
                experiments.append((half,other))
            audit = json.loads((HERE/'audit.json').read_text())
        previous = None
        for n, ref in enumerate(expected[:limit],1):
            target = work/f'day{n}'
            def trial(program, result, seed=previous, expected_start=ref['initial']):
                proc = sp.run([str(program),str(native),str(seed) if seed else '-',str(result),
                               str(meta['project']['material_id']),str(n)],cwd=work,capture_output=True,timeout=20)
                require(proc.returncode==0 and result.is_file(),f'Refusal on day {n}')
                start = Path(str(result)+'-initial.bin')
                require(ref['day']==n and digest(start)==expected_start,'start')
                if seed:
                    require(start.read_bytes()==seed.read_bytes(),'handoff')
                old, new = [read_native(f.read_bytes(),mat) for f in (start,result)]
                require(old['clock']==n-1 and new['clock']==n,'clock')
                lines = proc.stdout.decode().splitlines()
                c, = [list(map(float,x.split()[1:])) for x in lines if 'PROJECT_COMPONENTS' in x]
                v, = [list(map(float,x.split()[1:])) for x in lines if 'PROJECT_INVENTORY' in x]
                project.check_components(c[2:12],old['stocks_cm'],new['stocks_cm'],c[-1])
                res = new['stock_cm']-old['stock_cm']-v[10]+v[11]
                require(abs(res)<=1e-9,'balance')
                splits = [l.split() for l in lines if 'OBS34_SPLIT' in l]
                for j, info in enumerate(splits,1):
                    a,b = [Path(str(result)+'.'+side+str(j)).read_bytes() for side in ('pre','post')]
                    require(a==b and read_native(a,mat)['clock']==float(info[2]),'rollback')
                row = dict(day=n,initial=digest(start),final=digest(result),stocks_cm=new['stocks_cm'],
                           groundwater_cm=new['groundwater_cm'],components_cm=c[2:12],residual_cm=res,splits=len(splits))
                return row, hashlib.sha256(proc.stdout).hexdigest()
            actual, trace = trial(exe,target)
            require(actual==ref,f'Replay differed on day {n}')
            for half, other in experiments:
                if half and n in (300,301):
                    seed = previous if n==300 else other.parent/'day300'
                    short, _ = trial(other,other.parent/target.name,seed,digest(seed))
                    require(short==audit['pair_half_window'][str(n)],'Two-day sensitivity')
                if half and str(n) in audit['window_sensitivity_cm']:
                    alt, _ = trial(other,other.parent/('single'+target.name))
                    require(alt['groundwater_cm']==audit['window_sensitivity_cm'][str(n)]['half_window'],'sensitivity')
                if not half and str(n) in audit['cross_O0_byte_identical']:
                    alt, out = trial(other,other.parent/target.name)
                    require(alt==actual and out==trace==audit['cross_O0_byte_identical'][str(n)]['stdout'],'O0 replay')
            previous = target
            print(n,actual['groundwater_cm'],flush=True)
        if reference is not None:
            from profile35 import profiles
            require(limit>=438,'Profile checks require day 438')
            observed = profiles(work,reference,expected)
            require(json.loads(json.dumps(observed))==json.loads((HERE/'profiles.json').read_text()),'profiles')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle',type=Path)
    parser.add_argument('--archive',type=Path,default=HERE.parent/'andelst-pond34/MOD34_NATIVE.tar.xz')
    parser.add_argument('--records',type=Path,default=HERE/'accepted.jsonl')
    parser.add_argument('--cross',type=Path,help='Optional O0 public build for cross-checks and O2 sensitivity trials')
    parser.add_argument('--days',type=int,default=481)
    parser.add_argument('--reference',type=Path,help='Optional MOD34 daily34.txt to check pressure profiles')
    args = parser.parse_args()
    replay(args.bundle.resolve(),args.archive.resolve(),args.records,args.days,args.cross.resolve() if args.cross else None,args.reference)
