"""Actual unchanged production CLI probes; preserve every invocation/result."""
from pathlib import Path
import hashlib, io, json, os, subprocess, sys, time, zipfile

R = Path(__file__).resolve().parents[2]
W = Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600')
D = W/'evidence/audit-response-spatial01/block-B-v1'
SHARED = Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren')
TASK = '01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
PROVIDER = Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
AUDIT = '60527ce30ef106ba37dda708d5c56769e49ed6e7'
RAW = 'docs/audits/SWAP5-NOMACRO-SCIENCE-AUDIT01/evidence/RAW_AUDIT_OUTPUTS.zip'
SHA = lambda b:hashlib.sha256(b).hexdigest()

def git(*args):
    return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=R)

def main():
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
    os.environ['PATH']='C:/msys64/ucrt64/bin;'+os.environ['PATH']
    assert not D.exists(), 'Never overwrite an earlier observation'
    D.mkdir(parents=True)
    head=git('rev-parse','HEAD').decode().strip()
    report=dict(source=head, protocol_commit='0148bd62c8', audit=AUDIT,
                compiler_invocations=0, model_invocations=0, events=[],cases=[],status='RUNNING')
    def save(): (D/'EXECUTION.json').write_text(json.dumps(report,indent=2)+'\n')
    def call(label,cmd,timeout):
        event=dict(label=label,command=list(map(str,cmd)),cwd=str(R));report['events'].append(event);save()
        start=time.perf_counter()
        with (D/(label+'.stdout')).open('wb') as out,(D/(label+'.stderr')).open('wb') as err:
            try:
                p=subprocess.run(event['command'],cwd=R,stdout=out,stderr=err,timeout=timeout)
                event['returncode']=p.returncode
            except Exception as exc:
                event['exception']=repr(exc);event['seconds']=time.perf_counter()-start;save();raise
        event.update(seconds=time.perf_counter()-start,stdout_sha256=SHA((D/(label+'.stdout')).read_bytes()),
                     stderr_sha256=SHA((D/(label+'.stderr')).read_bytes()));save()
        if p.returncode:raise RuntimeError('Original invocation failed: '+label)
    try:
        raw=git('show',AUDIT+':'+RAW)
        assert SHA(raw)=='b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a'
        z=zipfile.ZipFile(io.BytesIO(raw))
        for project in ['grass','hupsel']:
            for factor in [1,2,4]:
                label=f'{project}-g{factor}'
                src=f'canonical-v2/{project}-dt0.01-grid{factor}-input/'
                inp=D/(label+'-input');inp.mkdir()
                hashes={}
                for name in z.namelist():
                    if name.startswith(src) and not name.endswith('/'):
                        relative=name[len(src):];target=inp/relative
                        assert not Path(relative).is_absolute() and '..' not in Path(relative).parts
                        target.parent.mkdir(parents=True,exist_ok=True);data=z.read(name);target.write_bytes(data);hashes[relative]=SHA(data)
                assert len(hashes)==(10 if project=='grass' else 9)
                recipe='python -B tools/solute/run_water.py --model HYBRID_NOMACRO_WATER --experimental-project '+str(inp)+' --reference-work '+str(PROVIDER)+' --experimental-time-step-policy configured-dtmax-daily-v1 --kernel-opt O2 --donor-opt O2 --build-only --output <allocated>'
                allocation=subprocess.check_output([sys.executable,'-B',str(SHARED/'tools/storage/cleanup.py'),'allocate','--task',TASK,'--kind','build','--name','spatialB-'+label+'-O2-v1','--variant','O2','--source-ref',head,'--recipe',recipe],cwd=SHARED)
                (D/(label+'-allocation.json')).write_bytes(allocation)
                meta=json.loads(allocation)
                build=Path(meta.get('path',meta.get('directory',meta.get('resource',{}).get('path',''))))
                assert build.is_absolute() and build.is_relative_to(W),meta
                # The allocator creates the container; production creates its output child.
                bundle=build/'bundle'
                case=dict(label=label,inputs=hashes,build=str(bundle),output=str(D/(label+'-day1')))
                report['cases'].append(case);save()
                base=[sys.executable,'-B','tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',str(inp),'--reference-work',str(PROVIDER),'--experimental-time-step-policy','configured-dtmax-daily-v1','--kernel-opt','O2','--donor-opt','O2']
                report['compiler_invocations']+=1
                call(label+'-build',base+['--build-only','--output',str(bundle)],300)
                report['model_invocations']+=1
                call(label+'-day1',base+['--build-bundle',str(bundle),'--days','1','--output',case['output']],120)
                case['status']='EXECUTED';save()
        assert git('rev-parse','HEAD').decode().strip()==head
        report['status']='SIX_AUTHENTIC_PRODUCTION_INTERFACE_DAY1_PROBES_EXECUTED'
    except Exception as exc:
        report.update(status='FAILED_OR_CENSORED_NOT_PROMOTED',error=repr(exc));raise
    finally: save()
    print(report['status'])

if __name__=='__main__':main()
