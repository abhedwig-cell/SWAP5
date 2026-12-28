"""Generate read-only MOD36 observations from verified MOD35 restarts or regenerate their chain."""
from observe import *
import tempfile, tarfile
HERE=Path(__file__).resolve().parent
M35=HERE.parent/'andelst-pond35'
M34=HERE.parent/'andelst-pond34'

def replay(o2,o0,archive,prior,output,seeds=None,with_bounds=False):
    sys.path.insert(0,str(prior))
    import test_301 as study
    check(sha(archive)==study.ARCHIVE,'MOD34 archive')
    expected=[json.loads(l) for l in (prior/'accepted.jsonl').read_text().splitlines()]
    check(sha(prior/'accepted.jsonl')==json.loads((prior/'audit.json').read_text())['accepted_sha256'],'MOD35 ledger')
    proof=json.loads((HERE/'audit.json').read_text())
    meta,base=project.verify_bundle(o2)
    native=o2/'input/native-input'
    with tempfile.TemporaryDirectory() as td,tarfile.open(archive) as tar:
        holder=Path(td)
        plain=study.compile_trial(holder,o2,tar,meta['build'],base,'both',False)
        method=holder/study.EXCHANGE
        driver=holder/'trial.f90'
        targets=[104,299,300,301,302,410,438]
        if seeds is None:
            seed=None
            for i in range(1,max(targets)):
                target=holder/f'{i}.bin'
                p=sp.run([str(plain),str(native),str(seed) if seed else '-',str(target),str(meta['project']['material_id']),str(i)],
                         cwd=holder,capture_output=True,timeout=20)
                check(p.returncode==0 and sha(target)==expected[i-1]['final'],f'predecessor {i}')
                check(sha(Path(str(target)+'-initial.bin'))==expected[i-1]['initial'],'handoff')
                seed=target
            seeds=holder
        for opt,bundle,factor,days in [('O2',o2,1,targets),('O0',o0,1,[104,300,301,410,438]),
                                      ('O2',o2,2,[104,301,410,438]),('O2',o2,4,[301])]:
            key=f'v{opt}-{factor}'
            branch=output/key
            branch.mkdir()
            config,exe=build(bundle,holder/key,driver,method,factor)
            for i in days:
                seed=seeds/f'{i-1}.bin'
                check(sha(seed)==expected[i-1]['initial'],'unregistered seed')
                sandbox=exe.parent/str(i)
                day(bundle,config,exe,seed,i,sandbox,expected[i-1] if factor==1 else None)
                check(json.loads((sandbox/'check.json').read_text())['day']==i,'day')
                for k in ('flux','state','final','start','stdout','residual_cm'):
                    check(json.loads((sandbox/'check.json').read_text())[k]==proof[f'{key}/{i}'][k],f'{key} day {i} {k}')
                # Only portable observations and hash receipts leave the diagnostic.
                import shutil
                dest=branch/str(i)
                dest.mkdir()
                for name in ('flux.bin','state.bin','stdout','check.json'):
                    shutil.copyfile(sandbox/name,dest/name)

            if with_bounds and factor==1:
                import bounds
                cases=json.loads((HERE/'bounds.json').read_text())
                bounds.run(holder,exe.parent,config,bundle,seeds,opt,proof,cases[opt])
                (branch/'bounds_checked.txt').write_text('Full pressure, flux and rollback check passed.\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('o2',type=Path)
    p.add_argument('o0',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--archive',type=Path,default=M34/'MOD34_NATIVE.tar.xz')
    p.add_argument('--prior',type=Path,default=M35)
    p.add_argument('--seeds',type=Path,help='Optional private MOD35 replay folder')
    p.add_argument('--bounds',action='store_true',help='Also check both active and passive ceiling experiments')
    a=p.parse_args()
    replay(a.o2.resolve(),a.o0.resolve(),a.archive.resolve(),a.prior.resolve(),a.output.resolve(),a.seeds.resolve() if a.seeds else None,a.bounds)
