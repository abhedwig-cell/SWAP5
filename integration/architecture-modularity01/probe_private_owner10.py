"""Compile/link an observer against actual owner objects; run independent processes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('bundle','provider','case','output'):p.add_argument('--'+n,required=True,type=Path)
    p.add_argument('--day',type=int,default=150)
    p.add_argument('--compact',action='store_true',help='Use compact thermal owner; manufacture only heaps still owned by persistent codecs')
    a=p.parse_args();out=a.output.resolve();out.mkdir()
    sys.path.insert(0,str(R/'app/hybrid_water'))
    from daily_coupling import validate_bundle
    from experimental_project import load
    from private_process_state10 import POLICY,module_region
    meta,_=validate_bundle(a.bundle,a.provider,load(a.case,original_output=True));identity=meta['identity']
    assert identity['private_process_state10']['policy']==('compact-module-state-v1' if a.compact else POLICY)
    assert H(shutil.which('gfortran'))==identity['compiler_sha256']
    flags=identity['donor_flags'];report=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
        BUILD_sha256=H(a.bundle/'BUILD.json'),original_owner_objects={p.name:H(p) for p in a.bundle.glob('*.o')},
        events=[],scope='Actual process-owner calls and existing transaction engine; synthetic missing-accounting fault, not a second water solve')
    def save():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    def compile(label,argv):
        row=dict(label=label,argv=list(map(str,argv)));report['events'].append(row);save()
        tick=time.monotonic()
        q=subprocess.run(argv,cwd=out,capture_output=True,timeout=20 if a.compact else 60)
        (out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr)
        row['returncode']=q.returncode;row['seconds']=time.monotonic()-tick;save()
        if a.compact:assert row['seconds']<=20
        if q.returncode:raise RuntimeError((label,q.stderr.decode(errors='replace')[-2500:]))
    save()
    try:
        includes=['-I'+str(out),'-I'+str(a.bundle),'-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
        if a.compact:
            for directory in(a.provider/'build/ttutil-obj',a.provider/'build/swap-obj',a.bundle):
                for module in directory.glob('*.mod'):shutil.copyfile(module,out/module.name)
            includes=['-I'+str(out),'-J'+str(out)]
        common=['gfortran',*flags,'-fcheck=all',*includes]
        # Manufactured storage control ONLY: expose a diagnostic heap mutator
        # within each owner. Original procedures and production codecs remain
        # literal; the helper is not emitted by the production builder.
        inventory=json.loads((a.bundle/'PRIVATE_PROCESS_INVENTORY10.json').read_text())
        filenames={'plant_interface':'interface_plant','MOD_re_global':'variables','MOD_fixed':'fixed',
                   'MOD_wofost_nut':'wofostnut','MOD_wofost':'wofost','MOD_cropdevelopment':'MOD_cropdevelopment',
                   'O2_pars':'oxygenstress','mod_RWU_micro':'RWU_micro','MOD_rootextraction':'rootextraction',
                   'MOD_SoilTemperature':'temperature'}
        heap_objects={};imports=[];calls=[];heap_count=0
        for owner in inventory['owners']:
            fields=[f for f in owner['fields'] if f['allocatable']]
            if a.compact:
                scratch=set(owner.get('compact_roles',{}).get('worker_workspace',[]))
                fields=[f for f in fields if f['name']not in scratch]
            if not fields:continue
            module=owner['module'];filename=filenames[module];name='hps_heap_'+module.lower()
            source=(a.bundle/(filename+'.f90')).read_text(encoding='cp1252')
            begin,end=module_region(source,module);region=source[begin:end]
            import re
            c=re.search(r'(?im)^\s*contains\b',region);assert c
            region=region[:c.start()]+'\npublic :: '+name+'\n'+region[c.start():]
            lines=['subroutine '+name+'(mode)','integer,intent(in)::mode']
            for i,f in enumerate(fields,1):
                heap_count+=1;n=f['name'];rank=f['rank']
                seed=','.join(['-3:4']+['2:4']*(rank-1));changed=','.join(['1:3']*rank)
                lines += [f'if(allocated({n}))deallocate({n})','if(mode==1)then',f'allocate({n}({seed}))',
                          f'{n}='+ (str(i) if f['declaration'].lower().startswith('integer') else str(i)+'/7d0'),
                          'else']
                if i%2==0:lines += [f'allocate({n}({changed}))',f'{n}=0']
                lines += ['end if']
            lines+=['end subroutine']
            e=re.search(r'(?im)^\s*end\s*module',region);region=region[:e.start()]+'\n'+'\n'.join(lines)+'\n'+region[e.start():]
            (out/(filename+'.f90')).write_text(source[:begin]+region+source[end:],encoding='cp1252')
            compile('heap-'+filename,[*common,'-c',filename+'.f90'])
            heap_objects[filename+'.o']=out/(filename+'.o');imports.append('use '+module+',only:'+name);calls.append('call '+name+'(mode)')
        helper='subroutine poison_owner_heaps10(mode)\n'+'\n'.join(imports)+'\nimplicit none\ninteger,intent(in)::mode\n'+'\n'.join(calls)+'\nend subroutine\n'
        (out/'heap_helper10.f90').write_text(helper);compile('heap-helper',[*common,'-c','heap_helper10.f90'])
        report['manufactured_heap_slots']=heap_count
        engine=R/'src/transaction/mod_transaction_reference.f90';observer=R/'integration/architecture-modularity01/private_owner_probe10.f90'
        compile('engine',[*common,'-c',str(engine)])
        compile('observer',[*common,'-c',str(observer)])
        main=(a.bundle/'swap_main.f90').read_text(encoding='cp1252')
        anchor='use hybrid_day_window, only: return_at_day_end';assert main.count(anchor)==1
        main=main.replace(anchor,'use private_owner_probe10,only:run_owner_probe10\n'+anchor)
        anchor='      call swap(iCaller, iTask, tstart_in, tend_in)';assert main.count(anchor)==1
        main=main.replace(anchor,anchor+f'\n      if(window=={a.day})call run_owner_probe10()')
        (out/'swap_main.f90').write_text(main,encoding='cp1252')
        compile('main',[*common,'-c','swap_main.f90'])
        original=list(sorted((a.provider/'build/swap-obj').glob('*.o')))
        replacements={p.name:p for p in a.bundle.glob('*.o')};replacements.update(heap_objects);replacements['swap_main.o']=out/'swap_main.o'
        objects=[replacements.get(p.name,p) for p in original]
        extras=[p for name,p in replacements.items() if name not in {o.name for o in original}]
        executable=out/'private_owner_probe.exe'
        compile('link',['gfortran','-o',str(executable),*map(str,objects),*map(str,extras),
                        str(out/'mod_transaction_reference.o'),str(out/'private_owner_probe10.o'),str(out/'heap_helper10.o'),str(a.provider/'build/ttutil-obj/libttutil.a')])
        report['observer_executable_sha256']=H(executable)
        for mode in ('retry','direct'):
            run=out/mode;shutil.copytree(a.case,run)
            text=''.join(f'{day} -1\n' for day in range(1,a.day+1))
            tick=time.monotonic()
            with (out/(mode+'.stdout')).open('wb') as stdout,(out/(mode+'.stderr')).open('wb') as stderr:
                q=subprocess.run([str(executable)],cwd=run,input=text.encode(),stdout=stdout,stderr=stderr,
                                 timeout=20,env={**os.environ,'PVT10_MODE':mode})
            report['events'].append(dict(label=mode,returncode=q.returncode,seconds=time.monotonic()-tick));save()
            assert q.returncode==0,(mode,q.returncode)
            stdout=(out/(mode+'.stdout')).read_text();stderr=(out/(mode+'.stderr')).read_text()
            assert 'PVT10_VALID_ORIGINAL_OWNER_CONTINUATION' in stdout and 'PVT10_OBSERVER_COMPLETE' in stderr
        retry=out/'retry';direct=out/'direct'
        assert (retry/'owner-origin.bin').read_bytes()==(retry/'owner-rollback.bin').read_bytes()
        assert (retry/'owner-origin.bin').read_bytes()==(retry/'owner-after-engine-refusal.bin').read_bytes()
        assert (retry/'owner-end.bin').read_bytes()==(direct/'owner-end.bin').read_bytes()
        assert (retry/'owner-public-qrot.bin').read_bytes()==(direct/'owner-public-qrot.bin').read_bytes()
        assert (retry/'owner-origin.bin').read_bytes()!=(retry/'owner-mutated.bin').read_bytes()
        assert (retry/'owner-heap-seed.bin').read_bytes()==(retry/'owner-heap-rollback.bin').read_bytes()
        assert (retry/'owner-heap-seed.bin').read_bytes()==(direct/'owner-heap-cold.bin').read_bytes()
        assert (retry/'owner-heap-seed.bin').read_bytes()!=(retry/'owner-heap-mutated.bin').read_bytes()
        report.update(status='ACTUAL_OWNER_ROLLBACK_ENGINE_REFUSAL_AND_INDEPENDENT_RETRY_PASS',
                      owner_image_bytes=(retry/'owner-origin.bin').stat().st_size,
                      images={str(p.relative_to(out)):dict(sha256=H(p),bytes=p.stat().st_size) for folder in (retry,direct) for p in folder.glob('owner-*.bin')})
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(report['status'])


if __name__=='__main__':main()
