"""Read-only copies of real production decision routes; no production edits."""
from pathlib import Path
import argparse, hashlib, io, json, os, subprocess, sys, threading, time, zipfile

R=Path(__file__).resolve().parents[2]
W=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600')
E=W/'evidence/audit-response-spatial01/block-D-v1'
B=W/'evidence/audit-response-spatial01/block-B-v2'
P=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
S=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren')
TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
AUDIT='60527ce30ef106ba37dda708d5c56769e49ed6e7'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def env():
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
    os.environ['PATH']='C:/msys64/ucrt64/bin;'+os.environ['PATH']

def child(label):
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as h
    from experimental_project import load
    case=json.loads((E/(label+'-OBSERVED_BUILD.json')).read_text())
    output=E/(label+'-run');output.mkdir()
    project=load(B/(label+'-input'),time_step_policy=h.NO_MACRO_TIME_POLICY)
    workers=[];expired=threading.Event();original=h.start_process
    def track(*args,**kw):
        process,log=original(*args,**kw);workers.append(process);return process,log
    def stop():
        expired.set()
        for p in workers:
            if p.poll() is None:p.kill()
    h.start_process=track;timer=threading.Timer(60,stop);start=time.perf_counter();timer.start()
    result=dict(scope='READ_ONLY_RESEARCH_OBSERVER_NOT_CLI_OR_SCIENTIFIC_ADMISSION',source=case['source'],wall_cap_seconds=60)
    try:
        result.update(h.run(Path(case['donor']),Path(case['kernel']),B/(label+'-input'),output,case['days'],
            checkpoint_day=0,runtime=True,model=project.model,project=project))
        result['status']='EXECUTED' if result['first_refusal'] is None else 'MODEL_REFUSED_NOT_PROMOTED'
    except Exception as exc:
        result.update(status='MODEL_WALL_CAP_REACHED' if expired.is_set() else 'FAILED_OBSERVER_NOT_PROMOTED',error=repr(exc));raise
    finally:
        timer.cancel();h.start_process=original
        for p in workers:
            if p.poll() is None:p.kill()
            p.wait(timeout=5)
        result['seconds']=time.perf_counter()-start
        (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')

def main():
    env();parser=argparse.ArgumentParser();parser.add_argument('--child');a=parser.parse_args()
    if a.child:return child(a.child)
    assert not E.exists();E.mkdir(parents=True)
    def git(*args):return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    report=dict(source=head,protocol_commit='51b3f8fa9b',events=[],cases=[],status='RUNNING')
    def save():(E/'EXECUTION.json').write_text(json.dumps(report,indent=2)+'\n')
    def call(label,cmd,cwd,timeout):
        event=dict(label=label,command=list(map(str,cmd)),cwd=str(cwd));report['events'].append(event);save();start=time.perf_counter()
        with (E/(label+'.stdout')).open('wb') as out,(E/(label+'.stderr')).open('wb') as err:
            try:p=subprocess.run(event['command'],cwd=cwd,stdout=out,stderr=err,timeout=timeout)
            except Exception as exc:event.update(exception=repr(exc),seconds=time.perf_counter()-start);save();raise
        event.update(returncode=p.returncode,seconds=time.perf_counter()-start,
            stdout_sha256=SHA((E/(label+'.stdout')).read_bytes()),stderr_sha256=SHA((E/(label+'.stderr')).read_bytes()));save()
        assert p.returncode==0,(label,p.returncode)
    try:
        raw=git('show',AUDIT+':docs/audits/SWAP5-NOMACRO-SCIENCE-AUDIT01/evidence/RAW_AUDIT_OUTPUTS.zip')
        assert SHA(raw)=='b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a'
        z=zipfile.ZipFile(io.BytesIO(raw))
        br=json.loads((B/'EXECUTION.json').read_text())
        for project,days in [('grass',31),('hupsel',178)]:
            for factor in [2,4]:
                label=f'{project}-g{factor}';prior=next(c for c in br['cases'] if c['label']==label);bundle=Path(prior['build'])
                meta=json.loads((bundle/'BUILD.json').read_text())
                allocation=subprocess.check_output([sys.executable,'-B',S/'tools/storage/cleanup.py','allocate','--task',TASK,'--kind','build','--name','spatialD-'+label+'-O2-v1','--variant','O2','--source-ref',head,'--recipe','Read-only decision observer copies of three units; exact sources/object manifests/commands in protected block-D-v1 evidence'],cwd=S)
                (E/(label+'-allocation.json')).write_bytes(allocation);build=Path(json.loads(allocation)['path'])
                evidence=E/(label+'-sources');evidence.mkdir()
                obj=P/'build/swap-obj';tt=P/'build/ttutil-obj/libttutil.a'
                startclock=29220 if project=='grass' else 37255
                # Derive the actual calendar clock through the real input adapter.
                sys.path.insert(0,str(R/'app/hybrid_water'))
                import daily_host as h
                from experimental_project import load
                realproject=load(B/(label+'-input'),time_step_policy=h.NO_MACRO_TIME_POLICY)
                startclock=realproject.start_clock
                guard=f'(t1900>={startclock+days-1}d0.and.t1900<={startclock+days}d0+1d-8)'
                originals={name:(bundle/(name+'.f90') if (bundle/(name+'.f90')).exists() else P/('build/swap-selected/'+name+'.f90')).read_bytes() for name in ['swap_main','rootextraction','boundtop']}
                texts={k:v.decode('cp1252') for k,v in originals.items()}
                # Exact source insertions are recorded and reversible; no expression replacement.
                changes=[]
                def insert(unit,anchor,extra,before=False,count=1):
                    assert texts[unit].count(anchor)==count,(unit,anchor,texts[unit].count(anchor))
                    texts[unit]=texts[unit].replace(anchor,extra+anchor if before else anchor+extra)
                    changes.append(dict(unit=unit,anchor=anchor,extra=extra,before=before,count=count))
                insert('swap_main','use iso_fortran_env, only: output_unit',
                    '\nuse plant_interface,only:rd,noddrz\nuse MOD_cropdevelopment,only:cumdens_top,wroot_node\nuse Variables,only:theta,k\nuse MOD_SoilTemperature,only:tsoil')
                anchor="write(*,'(a,*(1x,es25.17e3))') 'HYBRID_HYDRAULIC'"
                extra="write(*,'(a,*(1x,es25.17e3))') 'SPATIAL_ROOT_SCALARS',t1900,rd,real(noddrz,8)\n   write(*,'(a,*(1x,es25.17e3))') 'SPATIAL_ROOT_DENS',cumdens_top(1:max(1,noddrz+1))\n   write(*,'(a,*(1x,es25.17e3))') 'SPATIAL_ROOT_WEIGHT',wroot_node(1:max(1,noddrz))\n   write(*,'(a,*(1x,es25.17e3))') 'SPATIAL_THETA',theta(1:numnod)\n   write(*,'(a,*(1x,es25.17e3))') 'SPATIAL_K',k(1:numnod)\n   write(*,'(a,*(1x,es25.17e3))') 'SPATIAL_TSOIL',tsoil(1:numnod)\n   "
                insert('swap_main',anchor,extra,True,2)
                insert('rootextraction','subroutine RootExtraction_MACRO(iTask)\n', '\nuse variables,only:t1900,dt\n')
                insert('rootextraction','               call OxygenStress(node,alpwet)',
                    f"\n               if{guard}write(*,'(a,1x,i0,*(1x,es25.17e3))') 'SPATIAL_OXY',node,t1900,dt,h(node),theta(node),tsoil(node),alpwet,rd,cumdens_top(node),cumdens_top(node+1),qrot(node)")
                insert('boundtop','      subroutine boundtop(iTask)\n','      use variables,only:t1900\n')
                insert('boundtop','!     H I G H   A T M O S P H E R I C   D E M A N D',
                    f"      if{guard}write(*,'(a,*(1x,es25.17e3))') 'SPATIAL_CAP',t1900,dt,peva,empreva,Emax,reva,h(1),disnod(1),k1Atm,hatm,pondm1,epd\n\n",True)
                for change in reversed(changes):
                    combined=change['extra']+change['anchor'] if change['before'] else change['anchor']+change['extra']
                    texts[change['unit']]=texts[change['unit']].replace(combined,change['anchor'])
                assert all(texts[k].encode('cp1252')==v for k,v in originals.items())
                # Reapply after reversible equality check.
                for c in changes:texts[c['unit']]=texts[c['unit']].replace(c['anchor'],c['extra']+c['anchor'] if c['before'] else c['anchor']+c['extra'])
                flags=['gfortran',*meta['identity']['donor_flags'],'-I'+str(build),'-I'+str(bundle),'-I'+str(obj),'-I'+str(P/'build/ttutil-obj')]
                for name in texts:
                    (evidence/(name+'-before.f90')).write_bytes(originals[name])
                    (evidence/(name+'-observer.f90')).write_bytes(texts[name].encode('cp1252'))
                    call(label+'-compile-'+name,flags+['-c',evidence/(name+'-observer.f90'),'-o',build/(name+'.o')],build,120)
                objects=[]
                for original in sorted(obj.glob('*.o')):
                    objects.append(build/original.name if original.stem in texts else bundle/original.name if (bundle/original.name).exists() else original)
                objects += [p for p in sorted(bundle.glob('*.o')) if not (obj/p.name).exists()]
                donor=build/'observed_donor.exe';kernel=bundle/'day_kernel.exe'
                call(label+'-link',['gfortran','-o',donor,*objects,tt],build,120)
                record=dict(source=head,label=label,days=days,donor=str(donor),kernel=str(kernel),
                    donor_sha256=SHA(donor.read_bytes()),kernel_sha256=SHA(kernel.read_bytes()),
                    modifications=changes,all_original_source_bytes_recovered_by_removing_insertions=True,
                    linked_objects={str(p):SHA(p.read_bytes()) for p in objects},
                    unchanged_provider_record_sha256=SHA((P/'PREPARED.json').read_bytes()),
                    actual_inputs=prior['inputs'],original_B_build_manifest_sha256=SHA((bundle/'BUILD.json').read_bytes()))
                (E/(label+'-OBSERVED_BUILD.json')).write_text(json.dumps(record,indent=2)+'\n')
                item=dict(label=label,days=days,status='OBSERVED_BUILD_READY');report['cases'].append(item);save()
                call(label+'-model',[sys.executable,'-B',Path(__file__),'--child',label],R,90)
                rows=(E/(label+'-run/daily.jsonl')).read_bytes().splitlines()
                historic=z.read(f'canonical-v2/{project}-dt0.01-grid{factor}-full/daily.jsonl').splitlines()[:days]
                assert len(rows)==len(historic)==days
                # JSON numeric tokens decode to original Python float values in both actual host runs.
                assert all(json.loads(a)==json.loads(b) for a,b in zip(rows,historic))
                item.update(status='EXACT_OBSERVED_PREFIX_MATCHES_ORIGINAL_AUDIT',
                    journal_sha256=SHA((E/(label+'-run/daily.jsonl')).read_bytes()),
                    donor_stdout_sha256=SHA((E/(label+'-run/original/donor.stdout')).read_bytes()))
                save()
        assert git('rev-parse','HEAD').decode().strip()==head
        report['status']='FOUR_READ_ONLY_OBSERVER_PREFIXES_EXACTLY_MATCH_ACTUAL_AUDIT_JOURNALS'
    except Exception as exc:report.update(status='FAILED_OR_CENSORED_OBSERVER_NOT_PROMOTED',error=repr(exc));raise
    finally:save()
    print(report['status'])

if __name__=='__main__':main()
