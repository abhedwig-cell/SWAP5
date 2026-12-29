"""Read actual restored Snow/crop68 thermal cache, hydraulic and mean7 inputs; zero days."""
from pathlib import Path
import argparse,hashlib,json,shutil,struct,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for key in ('inputs','reference-work','build','profile','work','output'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--original-build',type=Path);a=p.parse_args()
    assert a.work.is_dir() and not list(a.work.iterdir());a.output.mkdir()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=R)
    project=m.e.load(a.inputs,original_output=True)
    meta,inputs=m.validate_bundle(a.build,a.reference_work,project);br=(a.build/'BUILD.json').read_bytes()
    profile=(a.profile/'RESULT.json').read_bytes();prior=json.loads(profile)
    assert prior['status']=='SELECTED_SNOW_BOUNDARY69_EVENT_B_FOURDAY_LEDGER_FULL_NATIVE_COLD_AND_OUTPUT_PASS_INDEPENDENT_EVENT_CACHE_SCIENCE_PENDING'
    origin_meta=meta;adoption=None
    assert a.original_build is None and prior['actual_BUILD_sha256']==H(br)
    q=dict(status='RUNNING_READ_ONLY_ORIGINAL_NATIVE_THETA_DZ_WITNESS',actual_observer=head,
        actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(br),original_primary_BUILD_sha256=prior['actual_BUILD_sha256'],
        original_profile_sha256=H(profile),explicit_original_adoption=adoption,commands=[],observations=[],
        physical_model_days=0,uninstrumented_source_or_BUILD_rebound=False,canonical_admission=False)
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
        block="   block\n      integer::witness_unit\n      open(newunit=witness_unit,file='native-theta-dz-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      write(witness_unit)numnod,theta(1:numnod),dz(1:numnod)\n      close(witness_unit)\n      open(newunit=witness_unit,file='native-hydraulic-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      write(witness_unit)numnod,swmacro,swsolu,swbotb,swdra,swhea,swcalt\n      write(witness_unit)h(1:numnod),theta(1:numnod),k(1:numnod+1),kmean(1:numnod+1),dimoca(1:numnod)\n      write(witness_unit)dz(1:numnod),q(1:numnod+1),disnod(1:numnod+1),gwl,volact,qbot,t1900\n      write(witness_unit)layer(1:numnod)\n      close(witness_unit)\n      open(newunit=witness_unit,file='native-theta-dz-temperature-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      write(witness_unit)numnod,theta(1:numnod),dz(1:numnod),tsoil(1:numnod)\n      close(witness_unit)\n      open(newunit=witness_unit,file='native-mean7-input-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      call mean7_input_witness(witness_unit)\n      close(witness_unit)\n      open(newunit=witness_unit,file='native-snow-cache-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      write(witness_unit)numnod,heacon(1:numnod),heacap(1:numnod),tetop,tebot,ssnow,slw,gsnow,snrai\n      close(witness_unit)\n   end block\n   block\n      integer::witness_unit\n      open(newunit=witness_unit,file='native-crop-root-temperature-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      write(witness_unit)numnod,theta(1:numnod),dz(1:numnod),tsoil(1:numnod)\n      write(witness_unit)noddrz,croptype(1),icrop,rd,lai,dvs,wrt\n      write(witness_unit)wroot_node(1:numnod),wroot_node_top(1:numnod),cumdens_top(1:numnod+1),lrv_node(1:numnod)\n      write(witness_unit)s_act%wrt,s_act%lai\n      close(witness_unit)\n   end block\n"
        changed=original.replace(grid,grid+',dz,layer,disnod',1).replace(variables,variables+',theta,k,kmean,dimoca,q,volact,swbotb\nuse MOD_swap_base,only:swmacro,swsolu,swdra,swhea,swcalt\nuse MOD_SoilTemperature,only:tsoil,heacon,heacap,tetop,tebot\nuse MOD_snow,only:ssnow,slw,gsnow,snrai\nuse MOD_Kavg_Szym,only:mean7_input_witness\nuse plant_interface,only:rd,lai,dvs,wrt,noddrz,croptype,icrop\nuse MOD_cropdevelopment,only:wroot_node,wroot_node_top,cumdens_top,lrv_node\nuse MOD_wofost,only:s_act',1).replace(ready[0],block+ready[0],1)
        assert changed.replace(grid+',dz,layer,disnod',grid,1).replace(variables+',theta,k,kmean,dimoca,q,volact,swbotb\nuse MOD_swap_base,only:swmacro,swsolu,swdra,swhea,swcalt\nuse MOD_SoilTemperature,only:tsoil,heacon,heacap,tetop,tebot\nuse MOD_snow,only:ssnow,slw,gsnow,snrai\nuse MOD_Kavg_Szym,only:mean7_input_witness\nuse plant_interface,only:rd,lai,dvs,wrt,noddrz,croptype,icrop\nuse MOD_cropdevelopment,only:wroot_node,wroot_node_top,cumdens_top,lrv_node\nuse MOD_wofost,only:s_act',variables,1).replace(block+ready[0],ready[0],1)==original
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
        for day in (1,2,3,4):
            checkpoint=a.profile/'trajectory'/f'accepted-column-1-day-{day}.zip';checkpoint_raw=checkpoint.read_bytes()
            root=a.output/('day-'+str(day));root.mkdir();origin=root/'origin'
            receipt=m.h.verify_checkpoint(checkpoint,day,origin_meta['binding'],origin)
            worker=root/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',day,origin,receipt),True,True,project)
            run([exe,'./swap.swp'],'native-day-'+str(day),cwd=worker,input=b'0 0\n')
            body=(worker/'native-theta-dz-witness.bin').read_bytes();n=struct.unpack_from('<i',body)[0]
            assert n==project.nodes and len(body)==4+16*n
            extra_files={name:dict(sha256=H((worker/name).read_bytes()),bytes=(worker/name).stat().st_size) for name in ('native-hydraulic-witness.bin','native-mean7-input-witness.bin','native-theta-dz-temperature-witness.bin','native-snow-cache-witness.bin','native-crop-root-temperature-witness.bin')}
            assert extra_files['native-hydraulic-witness.bin']['bytes']==28+8*(8*n+8)+4*n
            assert extra_files['native-crop-root-temperature-witness.bin']['bytes']==4+24*n+44+8*(4*n+1)+16
            q['observations'].append(dict(additional_read_only_witnesses=extra_files,day=day,original_checkpoint_sha256=H(checkpoint_raw),native_theta_dz_sha256=H(body),native_theta_dz_bytes=len(body)));save()
            assert checkpoint.read_bytes()==checkpoint_raw
        for item in linked.values():assert H(Path(item['path']).read_bytes())==item['sha256']
        assert (a.build/'BUILD.json').read_bytes()==br and (a.build/'swap_main.f90').read_bytes()==raw
        assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
        q.update(status='REAL_ORIGINAL_RESTORED_SNOW_BOUNDARY69_CACHE_HYDRAULIC_MATRIX_WITNESS_PASS_ZERO_MODEL_DAYS',Fortran_compiler_commands=2,native_initializations=4)
    except Exception as error:q.update(status='FAILED_READ_ONLY_NATIVE_THETA_WITNESS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(q['status'],flush=True)


if __name__=='__main__':main()
