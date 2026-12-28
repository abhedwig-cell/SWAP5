"""Reproduce the two historical day 301 failures in a disposable process tree.

Only this diagnostic uses the prior study's material id to import the two
archived states. Never emit its snapshots as study or public restart files.
"""
import tarfile
import tempfile
from run import *

ARCHIVE = 'aa9787b1dcd124f463a7f60e369a3c7e0688df9a9c186e2c9cd93797c5300bab'
PROVIDER = 'src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90'


def compile_trial(work,bundle,tar,config,base,mode,checked,half=False):
    # Exact guarded trial driver from MOD34. The standard inputs and id
    # stay fixed here to compare the same states on both paths.
    driver = work / 'trial.f90'
    old = tar.extractfile('solvercarriedO2/driver.f90').read().decode()
    if mode in ('both','limiter'):
        old=old.replace(' c%surface_pond_inflow_enabled=.true.',
            ' c%rate_template%limiter%conservative_storage_bounds=.true.\n c%surface_pond_inflow_enabled=.true.')
        old=old.replace(' call app%initialize(config',
            ' config%tiles(1)%base_forcing%experimental_process_combinations=.true.\n  call app%initialize(config')
        old=old.replace('  call app%run_standalone_with_forcing',
            '  forcing%experimental_process_combinations=.true.\n  call app%run_standalone_with_forcing')
    if half:
        key='dt=material%values(3)/1d0'
        require(old.count(key)==1,'interval control')
        old=old.replace(key,'dt=material%values(3)/2d0')
    driver.write_text(old)
    if mode=='both' and not half:
        require(digest(driver)=='c04d6d4136a86ee2a401bba001b931587031668cbe4a401a579123c86172c9ea','trial driver')
    replacement={290:driver}
    if mode in ('both','preserve'):
        exchange = work/EXCHANGE
        exchange.parent.mkdir(parents=True)
        shutil.copyfile(ROOT/EXCHANGE,exchange)
        sp.run(['git','apply',str(HERE/(exchange.stem+'.patch'))],cwd=work,check=True)
        require(digest(exchange)=='38b56cc554f8d8de042bfcb256cba59bab269c4ade0667856027618936ede017','exchange module')
        replacement[275]=exchange
    if mode=='both' and checked:
        provider=work/'provider.f90'
        src=(ROOT/PROVIDER).read_text()
        guard='    if(.not.derivative%valid)return'
        require(src.count(guard)==1,'derivative insertion')
        end='end module mod_ppa_wu05a16_inner_macropore_provider'
        provider.write_text(src.replace(guard,guard+'\n    call check35(request,rates,capacity,derivative)')
                          .replace(end,(HERE/'check.inc').read_text()+'\n'+end))
        replacement[276]=provider
    exe=work/'window'
    rsp=(bundle/'native-build/link.rsp').read_text()
    for i,path in replacement.items():
        obj=config['compile'][i]['object']
        require(rsp.count(obj)==1,'build object')
        rsp=rsp.replace(obj,str(path))
    (work/'link.rsp').write_text(rsp.replace(str(base),str(exe)).replace('-J'+str(bundle/'native-build'),'-J'+str(work)))
    sp.run(['gfortran','@link.rsp'],cwd=work,check=True)
    return exe


def case(bundle, archive, mode, checked=True):
    require(digest(archive)==ARCHIVE, 'MOD34 archive mismatch')
    meta, base = project.verify_bundle(bundle)
    config = meta['build']
    native = bundle / 'input/native-input'
    mat = (native/'material.bin').read_bytes()
    for row in config['compile']:
        require(digest(Path(row['object']))==row['object_sha256'],row['source'])
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(archive) as tar:
        work = Path(tmp)
        exe=compile_trial(work,bundle,tar,config,base,mode,checked)
        for label in ('carried','registered'):
            prefix='solver'+label+'O2/'
            seed=work/(label+'.seed')
            seed.write_bytes(tar.extractfile(prefix+'301.bin-initial.bin').read())
            target=work/(label+'.bin')
            proc=sp.run([str(exe),str(native),str(seed),str(target),str(meta['project']['material_id']),'301'],
                        cwd=work,capture_output=True,timeout=20)
            require(Path(str(target)+'-initial.bin').read_bytes()==seed.read_bytes(),'initial state')
            if mode!='both':
                require(proc.returncode==1 and not target.exists() and
                        b'PROJECT_REFUSAL accepted complete interval' in proc.stdout,'Expected refusal')
                if mode=='preserve':
                    require(proc.stdout==tar.extractfile(prefix+'301.log').read(),'legacy history changed')
                    require(Path(str(target)+'-retained.bin').read_bytes()==tar.extractfile(prefix+'301.bin-retained.bin').read(),'rollback')
                print(mode,label,'expected refusal')
                continue
            require(proc.returncode==0 and target.is_file(),str(proc.stderr[-350:]))
            expected=json.loads((HERE/'reference301.json').read_text())[label]
            require(digest(target)==expected['state'] and hashlib.sha256(proc.stdout).hexdigest()==expected['log'],'endpoint or trace mismatch')
            old_state,final=[read_native(p.read_bytes(),mat) for p in (seed,target)]
            require(final['clock']==301 and old_state['clock']==300,'bad clock')
            lines=proc.stdout.decode().splitlines()
            for l in lines:
                if 'OBS34_SPLIT' in l:
                    j=l.split()[1]
                    require(Path(str(target)+'.pre'+j).read_bytes()==Path(str(target)+'.post'+j).read_bytes(),'rollback bytes')
            c,=[list(map(float,x.split()[1:])) for x in lines if 'PROJECT_COMPONENTS' in x]
            project.check_components(c[2:12],old_state['stocks_cm'],final['stocks_cm'],c[-1])
            v,=[list(map(float,x.split()[1:])) for x in lines if 'PROJECT_INVENTORY' in x]
            require(abs(final['stock_cm']-old_state['stock_cm']-v[10]+v[11])<=1e-9,'independent balance')
            if checked:
                rows=[list(map(float,l.split()[1:])) for l in proc.stderr.decode().splitlines() if 'FD35' in l]
                require(len(rows)==(6 if label=='carried' else 4),'FD coverage')
                for row in rows:
                    require(len(row)==10 and all(map(math.isfinite,row)) and row[3]>0 and
                            max(row[4:6])<1e-8 and max(row[6:8])<1e-9 and min(row[8:])>0,'FD mismatch')
            print(mode,label,'accepted',final['groundwater_cm'],digest(target))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle',type=Path)
    parser.add_argument('--archive',type=Path,default=HERE.parent/'andelst-pond34/MOD34_NATIVE.tar.xz')
    parser.add_argument('--mode',choices=['preserve','limiter','both','all'],default='all')
    args=parser.parse_args()
    for mode in ('preserve','limiter','both') if args.mode=='all' else [args.mode]:
        case(args.bundle.resolve(),args.archive.resolve(),mode)
