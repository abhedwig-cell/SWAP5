"""Run unchanged original native physics continuously with read-only season witnesses."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import struct
import sys
import time
import threading
import traceback

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def water_rows(path,nodes,tolerance):
    current={};rows=[]
    for line in path.read_text(errors='replace').splitlines():
        v=line.split()
        if not v:continue
        if v[0] in ('HYBRID_STOCK_FLUX','HYBRID_EXTERNAL_FLUX','HYBRID_HYDRAULIC'):
            current[v[0]]=list(map(float,v[1:]))
        if v[0]=='HYBRID_DAY_RETURN':
            s=current['HYBRID_STOCK_FLUX'];f=current['HYBRID_EXTERNAL_FLUX'];h=current['HYBRID_HYDRAULIC']
            assert len(s)==12 and len(f)==16 and len(h)==nodes+2 and all(map(math.isfinite,s+f+h))
            residual=math.fsum([*f[:7],*(-q for q in f[7:]),*s[6:],*(-q for q in s[:6])])
            assert abs(residual)<=tolerance
            if rows:assert rows[-1]['stock_end_cm']==s[6:]
            rows.append(dict(day=int(v[1]),stock_end_cm=s[:6],stock_start_cm=s[6:],external_flux_cm=f,
                             pressure_head_cm=h[2:],groundwater_cm=h[0],independent_residual_cm=residual))
            current={}
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('provider','bundle','case','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--last',type=int,default=1827)
    p.add_argument('--origin',type=Path)
    p.add_argument('--annual-warm',action='store_true',help='Five bounded annual requests on one continuous warm worker; no whole1827 speed claim')
    p.add_argument('--compact-daily-restore',action='store_true',help='Actual compact private-owner rollback and poisoned thermal workspace after every accepted original day')
    p.add_argument('--original-temperature-opt',choices=('O0','O2'),help='Diagnostic only: recompile literal original temperature owner at explicit matched flags; never rebind BUILD')
    a=p.parse_args();out=a.output.resolve();out.mkdir()
    sys.path.insert(0,str(R/'app/hybrid_water'))
    from daily_coupling import validate_bundle
    from experimental_project import load
    import daily_host as host
    project=load(a.case,original_output=True);meta,_=validate_bundle(a.bundle,a.provider,project)
    assert 0<=a.first<a.last<=1827 and (a.first==0)==(a.origin is None)
    report=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
                BUILD_sha256=H(a.bundle/'BUILD.json'),first=a.first,last=a.last,annual_warm=a.annual_warm,events=[],scope='Unchanged original worker physics over declared interval; no second public water solve or whole1827 CLI speed claim')
    def save():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    def command(label,argv):
        q=subprocess.run(list(map(str,argv)),cwd=out,capture_output=True,timeout=60)
        (out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr)
        report['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode));save()
        if q.returncode:raise RuntimeError((label,q.returncode))
    save()
    try:
        flags=meta['identity']['donor_flags'];include=['-I'+str(out),'-I'+str(a.bundle),'-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
        witness=R/'integration/architecture-modularity01/season_witness11.f90'
        if a.compact_daily_restore:
            assert meta['identity']['private_process_state10']['policy']=='compact-module-state-v1'
            # One selected provider per module, generated owners override their
            # literal source preimages. The unchanged historical gate keeps its
            # old compilation route and the new witness is opt-in only.
            for directory in (a.provider/'build/ttutil-obj',a.provider/'build/swap-obj',a.bundle):
                for module in directory.glob('*.mod'):shutil.copyfile(module,out/module.name)
            include=['-I'+str(out),'-J'+str(out)]
            source=witness.read_text()
            source=source.replace(' use iso_fortran_env,only:int8',' use iso_fortran_env,only:int8\n use private_process_state10,only:private_capture,private_rollback\n use MOD_SoilTemperature,only:hps_poison_workspace14')
            anchor=' if(any(window==[366,731,1096,1461,1827]))then'
            assert source.count(anchor)==1
            source=source.replace(anchor,' call private_capture()\n call hps_poison_workspace14()\n call private_rollback()\n'+anchor)
            witness=out/'season_witness11.f90';witness.write_text(source)
            report['compact_daily_restore']=dict(days=a.last-a.first,witness_sha256=H(witness),scope='All ten private owners capture/rollback; thermal worker scratch poisoned each accepted day, physical continuation by unchanged original solver')
        command('observer',['gfortran',*flags,*include,'-c',witness])
        main=(a.bundle/'swap_main.f90').read_text(encoding='cp1252')
        anchor='use hybrid_day_window, only: return_at_day_end';assert main.count(anchor)==1
        main=main.replace(anchor,'use season_witness11,only:observe_season\n'+anchor)
        anchor='      call swap(iCaller, iTask, tstart_in, tend_in)';assert main.count(anchor)==1
        main=main.replace(anchor,anchor+'\n      call observe_season(window)')
        (out/'swap_main.f90').write_text(main,encoding='cp1252')
        command('main',['gfortran',*flags,*include,'-c','swap_main.f90'])
        original=sorted((a.provider/'build/swap-obj').glob('*.o'))
        replacement={f.name:f for f in a.bundle.glob('*.o')};replacement['swap_main.o']=out/'swap_main.o'
        objects=[replacement.get(f.name,f) for f in original]
        objects += [f for n,f in replacement.items() if n not in {x.name for x in original}]
        if a.original_temperature_opt:
            assert 'private_process_state10' not in meta['identity'], 'Only a default reference may use this diagnostic'
            source=a.provider/'build/swap-selected/temperature.f90'
            raw=source.read_bytes();(out/'original_temperature.f90').write_bytes(raw)
            matched=list(flags);assert matched[0] in ('-O0','-O2');matched[0]='-'+a.original_temperature_opt
            command('original-temperature',['gfortran',*matched,*include,'-c','original_temperature.f90','-o','original_temperature.o'])
            objects=[out/'original_temperature.o' if f.name=='temperature.o' else f for f in objects]
            report['original_temperature_control']=dict(source=str(source),sha256=H(source),flags=matched,
                normal_provider_object_sha256=H(a.provider/'build/swap-obj/temperature.o'),
                diagnostic_object_sha256=H(out/'original_temperature.o'),BUILD_rebound=False,
                scope='Literal original selected source; isolate provider O2 versus requested owner optimization. No production source or flags changed.')
            save()
        executable=out/'season_witness.exe'
        command('link',['gfortran','-o',executable,*objects,out/'season_witness11.o',a.provider/'build/ttutil-obj/libttutil.a'])
        run=out/'actual'
        origin=None;origin_receipt=None
        if a.origin is not None:
            origin=out/'verified-origin';origin_receipt=host.verify_checkpoint(a.origin,a.first,meta['binding'],origin)
            report['origin_sha256']=H(a.origin)
        host.prepare_column(a.case,run,host.ColumnStart('original',a.first,origin,origin_receipt),True,True,project)
        cuts={366,731,1096,1461,1827}
        # Same day commands as the public adapter. Only annual snapshots ask
        # the existing original checkpoint owner to write its native state.
        text=''.join(f'{d} {project.start_clock+d if d in cuts else -1}\n' for d in range(a.first+1,a.last+1))+'0 -1\n'
        (out/'stdin.txt').write_text(text);tick=time.monotonic()
        with (out/'native.stdout').open('wb') as stdout,(out/'native.stderr').open('wb') as stderr:
            if not a.annual_warm:
                q=subprocess.run([str(executable)],cwd=run,input=text.encode(),stdout=stdout,stderr=stderr,timeout=20)
                code=q.returncode
            else:
                assert a.first==0 and a.last==1827
                # The original worker API accepts day requests. Keep its actual
                # state warm across five complete annual caller windows. Each
                # window includes its readback and remains capped at20s.
                process=subprocess.Popen([str(executable)],cwd=run,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr)
                report['warm_annual_requests']=[];previous=0
                try:
                    for end in sorted(cuts):
                        started=time.monotonic();expired=threading.Event()
                        def stop():expired.set();process.kill()
                        timer=threading.Timer(20,stop);timer.start()
                        try:
                            payload=''.join(f'{d} {project.start_clock+d if d==end else -1}\n' for d in range(previous+1,end+1))
                            process.stdin.write(payload.encode());process.stdin.flush();observed=False
                            for line in process.stdout:
                                stdout.write(line)
                                words=line.split()
                                if words[:1]==[b'PVT11_ANNUAL_NATIVE'] and int(words[1])==end:observed=True;break
                            if not observed or expired.is_set():raise RuntimeError(('Annual native request did not complete',previous,end))
                            if end==1827:
                                process.stdin.write(b'0 -1\n');process.stdin.flush()
                                for line in process.stdout:stdout.write(line)
                                process.wait(timeout=max(0.01,20-(time.monotonic()-started)))
                            seconds=time.monotonic()-started
                            assert seconds<20
                            report['warm_annual_requests'].append(dict(first=previous,last=end,seconds=seconds,worker_pid=process.pid))
                            save();previous=end
                        finally:timer.cancel()
                    code=process.returncode
                finally:
                    if process.poll() is None:process.kill()
                    process.wait(timeout=5)
        report.update(native_returncode=code,native_seconds=time.monotonic()-tick,executable_sha256=H(executable));save()
        assert code==100,code
        body=(run/'season-observations.bin').read_bytes();nodes=struct.unpack_from('<i',body)[0]
        assert nodes==project.nodes and sys.byteorder=='little'
        grid=list(struct.unpack_from('<'+str(nodes)+'d',body,4));offset=4+8*nodes
        count=a.last-a.first
        layout=struct.Struct('<6i'+str(7+nodes)+'d');assert len(body)==offset+count*layout.size
        rows={}
        for i in range(count):
            v=layout.unpack_from(body,offset+i*layout.size);d,doy,crop,cohorts,emerged,harvest=v[:6];values=list(v[6:13]);t=list(v[13:])
            assert all(map(math.isfinite,values+t))
            rows[d]=dict(day=d,day_of_year=doy,crop=crop,cohorts=cohorts,emerged=bool(emerged),harvest=bool(harvest),lai=values[0],root_depth_cm=values[1],dvs=values[2],live_leaf=values[3],live_root=values[4],live_stem=values[5],storage=values[6],temperature_C=t)
        assert set(rows)==set(range(a.first+1,a.last+1)) and len(grid)==project.nodes
        if a.first==0 and a.last==1827:assert {v['crop'] for v in rows.values()}=={1,2,3,4,5}
        for v in rows.values():assert len(v['temperature_C'])==project.nodes
        (out/'SEASON_ROWS.json').write_text(json.dumps(dict(grid_cm=grid,rows=list(rows.values())),indent=2)+'\n')
        water=water_rows(out/'native.stdout',project.nodes,project.water_tolerance)
        assert [r['day'] for r in water]==list(range(a.first+1,a.last+1))
        (out/'WATER_ROWS.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in water))
        report.update(status='ACTUAL_NATIVE_SEASON_INTERVAL_WITNESS_PASS',days=len(rows),nodes=project.nodes,
                      max_independent_residual_cm=max(abs(r['independent_residual_cm']) for r in water),
                      annual_native={str(d):{n:H(run/f'witness-day-{d}.{ext}') for n,ext in [('result.end','end'),('macro.bin','bin')]} for d in sorted(cuts) if a.first<d<=a.last})
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(report['status'])


if __name__=='__main__':main()
