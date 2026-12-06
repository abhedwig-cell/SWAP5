"""Read restored original theta/dz through actual unchanged objects; zero model days."""
from pathlib import Path
import argparse,hashlib,json,shutil,struct,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for key in ('inputs','reference-work','build','profile','work','output'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--original-build',type=Path,required=True);p.add_argument('--build-observer',type=Path,required=True);a=p.parse_args()
    assert a.work.is_dir() and not list(a.work.iterdir());a.output.mkdir()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    selected_raw=(R/'integration/f-ci/nomacro-complete01/SWKMEAN70_NATIVE_THETA_LAW_B_SELECTION_V1.json').read_bytes();selected=json.loads(selected_raw)
    project=m.e.load(a.inputs,original_output=True,water_polish_policy=selected['water_polish_policy'])
    meta,inputs=m.validate_bundle(a.build,a.reference_work,project);br=(a.build/'BUILD.json').read_bytes()
    profile=(a.profile/'RESULT.json').read_bytes();prior=json.loads(profile)
    assert prior['status']=='SELECTED_FIXED_IRRIGATION70_SEVEN_DAY_LEDGER_MEASURED_ACTIVE_EVENTS_FULL_NATIVE_COLD_AND_OUTPUT_PASS_INDEPENDENT_NATIVE_INTERFACE_SCIENCE_PENDING'
    from mean7_irrigation70_native_bridge import compatibility,OLD_SOURCE,OLD_BUILD
    observer=json.loads(a.build_observer.read_bytes());origin_meta,_,adoption=compatibility(a.original_build,a.build,project,observer)
    assert prior['actual_source']==OLD_SOURCE and prior['actual_BUILD_sha256']==OLD_BUILD and a.inputs.name==selected['selected_case']
    q=dict(status='RUNNING_READ_ONLY_ORIGINAL_NATIVE_THETA_DZ_WITNESS',actual_observer=head,
        actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(br),original_primary_BUILD_sha256=prior['actual_BUILD_sha256'],
        original_profile_sha256=H(profile),explicit_original_adoption=adoption,commands=[],observations=[],
        physical_model_days=0,uninstrumented_source_or_BUILD_rebound=False,canonical_admission=False)
    q.update(actual_original_primary_source=prior['actual_source'],actual_base_model_compiled_source=observer['actual_source'],actual_diagnostic_observer_source=head,selection_sha256=H(selected_raw),actual_original_parent_method_sha256=selected['original_parent_method_sha256'])
    save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
    def run(cmd,role,**kw):
        tick=time.perf_counter();v=subprocess.run(list(map(str,cmd)),capture_output=True,timeout=60,**kw)
        (a.output/(role+'.stdout')).write_bytes(v.stdout);(a.output/(role+'.stderr')).write_bytes(v.stderr)
        q['commands'].append(dict(role=role,command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-tick,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save()
        if role.startswith('native-day-'):
            assert v.returncode==100 and b'HYBRID_READY' in v.stdout and b'HYBRID_DAY_RETURN' not in v.stdout and b'Swap normal completion!' in v.stdout
        else:v.check_returncode()
        return v
    try:
        identity=meta['identity'];compiler=shutil.which('gfortran');assert compiler and H(Path(compiler).read_bytes())==identity['compiler_sha256']
        raw=(a.build/'swap_main.f90').read_bytes();assert H(raw)==identity['donor_generated']['swap_main.f90']
        original=raw.decode('cp1252').replace('\r\n','\n');grid='use MOD_grid, only: numnod';variables='use Variables, only: t1900, flrunend, h, gwl, qbot'
        assert original.count(grid)==original.count(variables)==1
        ready=[line for line in original.splitlines(keepends=True) if "'HYBRID_READY'" in line];assert len(ready)==1
        block="   block\n      integer::witness_unit\n      open(newunit=witness_unit,file='native-theta-dz-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      write(witness_unit)numnod,theta(1:numnod),dz(1:numnod)\n      close(witness_unit)\n   end block\n"
        changed=original.replace(grid,grid+',dz',1).replace(variables,variables+',theta',1).replace(ready[0],block+ready[0],1)
        assert changed.replace(grid+',dz',grid,1).replace(variables+',theta',variables,1).replace(block+ready[0],ready[0],1)==original
        (a.output/'original-swap_main.f90').write_bytes(raw);source=a.work/'readonly-theta-main.f90';source.write_bytes(changed.encode('cp1252'));(a.output/source.name).write_bytes(source.read_bytes())
        q['source_inverse']=dict(original_raw_sha256=H(raw),original_LF_sha256=H(original.encode('cp1252')),probe_sha256=H(source.read_bytes()),whole_original_main_exact=True)
        provider=a.reference_work/'build/swap-obj';ttutil=a.reference_work/'build/ttutil-obj';objects=[];linked={}
        for name,pin in identity['donor_objects'].items():
            path=provider/name;assert H(path.read_bytes())==pin;objects.append(path);linked[name]=dict(path=str(path),sha256=pin)
        for path in sorted(a.build.glob('*.o')):
            if path.name=='swap_main.o':continue
            assert path.name not in linked;objects.append(path);linked[path.name]=dict(path=str(path),sha256=H(path.read_bytes()))
        library=ttutil/'libttutil.a';assert H(library.read_bytes())==identity['ttutil_library']
        q['actual_linked_objects']=linked;q['ttutil_library_sha256']=identity['ttutil_library'];save()
        obj=a.work/'readonly-main.o';exe=a.work/('readonly-theta.exe' if sys.platform=='win32' else 'readonly-theta')
        run([compiler,*identity['donor_flags'],'-I',a.build,'-I',provider,'-I',ttutil,'-c',source,'-o',obj],'compile-readonly-main',cwd=a.work)
        run([compiler,'-o',exe,*objects,obj,library],'link-readonly-main',cwd=a.work)
        q['probe_object_sha256']=H(obj.read_bytes());q['probe_executable_sha256']=H(exe.read_bytes())
        for day in selected['native_theta_days']:
            checkpoint=a.profile/'trajectory'/f'accepted-column-1-day-{day}.zip';checkpoint_raw=checkpoint.read_bytes()
            root=a.output/('day-'+str(day));root.mkdir();origin=root/'origin'
            receipt=m.h.verify_checkpoint(checkpoint,day,origin_meta['binding'],origin)
            worker=root/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',day,origin,receipt),True,True,project)
            run([exe,'./swap.swp'],'native-day-'+str(day),cwd=worker,input=b'0 0\n')
            body=(worker/'native-theta-dz-witness.bin').read_bytes();n=struct.unpack_from('<i',body)[0]
            assert n==project.nodes and len(body)==4+16*n
            q['observations'].append(dict(day=day,original_checkpoint_sha256=H(checkpoint_raw),native_theta_dz_sha256=H(body),native_theta_dz_bytes=len(body)));save()
            assert checkpoint.read_bytes()==checkpoint_raw
        for item in linked.values():assert H(Path(item['path']).read_bytes())==item['sha256']
        assert (a.build/'BUILD.json').read_bytes()==br and (a.build/'swap_main.f90').read_bytes()==raw
        assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
        q.update(status='REAL_ORIGINAL_RESTORED_NATIVE_THETA_DZ_READ_ONLY_WITNESS_PASS_ZERO_MODEL_DAYS',Fortran_compiler_commands=2,native_initializations=3)
    except Exception as error:q.update(status='FAILED_READ_ONLY_NATIVE_THETA_WITNESS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(q['status'],flush=True)


if __name__=='__main__':main()
