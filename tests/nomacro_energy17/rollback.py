"""Actual post-B1 refusal: complete thermal/pond bytes, input bytes and exact retry."""
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,time
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy17 import original_project as model
spec=importlib.util.spec_from_file_location('pond_native_observer',Path(__file__).with_name('native.py'));native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
H=lambda b:hashlib.sha256(b).hexdigest()

def driver():
    original=subprocess.check_output(['git','cat-file','blob','4881f3a5eb56626963c5e108d02fd968b4c7e4df:tests/nomacro_energy16/driver.f90'],cwd=ROOT)
    s=original.decode().replace('\r\n','\n')
    # This harness observes the new actual checked adapter only. Remove unused
    # old parent/original modes rather than linking a dummy comparison owner.
    s,count=re.subn(r"  subroutine parent\(t\)bind\(C,name='energy16_parent_entry'\).*?  end subroutine\n",'',s,flags=re.S);assert count==1
    pattern=r" if\(trim\(mode\)=='parent'\)then\n  call parent\(task\)\n else if\(trim\(mode\)=='original'\)then\n  call original\(task\)\n else\n(.*?)\n end if"
    s,count=re.subn(pattern,r'\1',s,flags=re.S);assert count==2
    s=s.replace(" if(trim(mode)=='parent')stop\n",'',1)
    s=s.replace('mod_energy14_original_temperature','mod_energy17_original_temperature').replace('energy14_try_temperature','energy17_try_temperature')
    s=s.replace(' implicit none\n',' use mod_original_surface17,only:checkpoint_surface17\n implicit none\n',1)
    s=s.replace('real(real64)::save_theta', 'real(real64)::owned_depth,initial_epd\n real(real64)::save_theta',1)
    s=s.replace(' initial_reva=reva;initial_hum=hum', ' pond=.2d0;pondm1=.2d0;owned_depth=.2d0\n epd=reva;reva=0d0;initial_epd=epd\n initial_reva=reva;initial_hum=hum',1)
    s=s.replace('q(1)=-(nraidt+nird+runon-reva-runots/dt)','q(1)=-(nraidt+nird+runon-reva-epd-runots/dt-(.21d0-.2d0)/dt)',1)
    anchor=' save_tsoil=tsoil;save_heacon=heacon;save_heacap=heacap'
    assert s.count(anchor)==1;s=s.replace(anchor," call write_bytes('INITIAL_POND_STATE.bin',pond_bytes())\n pond=.21d0\n"+anchor,1)
    anchor=" if(input_bytes()/=inputs)error stop 'valid control changed original input/material arrays'"
    s=s.replace(anchor,' owned_depth=pond\n'+anchor,1)
    s=s.replace('refuse-pond','refuse-depth')
    s=s.replace("case('refuse-depth');pond=.01d0","case('refuse-depth');pondm1=.21d0")
    s=s.replace("case('refuse-surface-mass');if(status/=103)","case('refuse-surface-mass');if(status/=173)")
    s=s.replace("case('refuse-meteo','refuse-depth');if(status/=201)error stop 'wrong actual surface domain refusal'", "case('refuse-meteo');if(status/=201)error stop 'wrong actual surface domain refusal'\n case('refuse-depth');if(status/=182)error stop 'wrong owned pond depth refusal'")
    s=s.replace('energy16-surface.txt','energy17-surface.txt')
    s=s.replace(' theta=save_theta;swetr=0;pond=0d0;reva=initial_reva;hum=initial_hum',' theta=save_theta;swetr=0;pond=.21d0;pondm1=.2d0;reva=initial_reva;epd=initial_epd;hum=initial_hum',1)
    anchor=" if(status/=E14_OK)error stop 'valid same-process retry refused'"
    s=s.replace(anchor,anchor+'\n owned_depth=pond',1)
    s=s.replace('  ipos_qtop=save_qtop;ipos_tetop=save_tetop_pos;ipos_tebot=save_tebot_pos\n','  ipos_qtop=save_qtop;ipos_tetop=save_tetop_pos;ipos_tebot=save_tebot_pos\n  call reset_pond()\n',1)
    s=s.replace('s=real_bytes([tsoil,heacon,heacap,tetop,tebot])//integer_bytes([ipos_qtop,ipos_tetop,ipos_tebot])','s=real_bytes([tsoil,heacon,heacap,tetop,tebot])//integer_bytes([ipos_qtop,ipos_tetop,ipos_tebot])//pond_bytes()',1)
    extra=''' subroutine reset_pond()
  integer::unit
  real(real64)::keep
  keep=pond;pond=.2d0
  open(newunit=unit,file='INITIAL_POND_STATE.bin',status='old',access='stream',form='unformatted')
  call checkpoint_surface17(unit,.true.);close(unit)
  pond=keep;owned_depth=.2d0
 end subroutine
 function pond_bytes()result(bytes)
  character(len=:),allocatable::bytes
  integer::unit,length
  real(real64)::keep
  keep=pond;pond=owned_depth
  open(newunit=unit,status='scratch',access='stream',form='unformatted',action='readwrite')
  call checkpoint_surface17(unit,.false.);inquire(unit=unit,size=length)
  if(length/=28)error stop 'INCOMPLETE_POND_NATIVE_SNAPSHOT'
  allocate(character(len=length)::bytes);read(unit,pos=1)bytes;close(unit)
  pond=keep
 end function
'''
    s=s.replace('contains\n','contains\n'+extra,1)
    return s,dict(original_driver_sha256=H(original),original_source='4881f3a5eb56626963c5e108d02fd968b4c7e4df',generated_driver_sha256=H(s.encode()),role='New finite pond original adapter observations; controlled initial-state reset uses the actual public pond codec, not a fake private-state replacement')

def observe(directory):
    rows=(directory/'energy17-surface.txt').read_text(encoding='ascii').splitlines();frames=list(native.frames(directory/'energy08-trace.txt'));assert len(rows)==len(frames)
    reports=[]
    for (time_,dt,c,r),row in zip(frames,rows):
        v=list(map(float,row.split()[1:]));assert len(v)==24 and v[:2]==[time_,dt]
        soil=native.reference_oracle.solve(c,r['temperature']);assert max(abs(D(x)) for x in soil['cell_residual']+[soil['column_residual']])<D('1e-9')
        with localcontext() as ctx:
            ctx.prec=100;ex=D.from_float;ts=v[12];cp=ex(4.18);vapor=ex(v[10])*(ex(2501.)+ex(1.819)*ex(ts))
            surface_delta=cp*(ex(v[21])*ex(ts)-ex(v[20])*ex(v[22]))
            external=ex(v[5])+ex(v[6])*(ex(v[4])-ex(ts))+cp*ex(v[8])*ex(v[9])-vapor-cp*ex(v[11])*ex(ts)
            ground=ex(v[7])*(ex(ts)-ex(r['temperature'][0]))+cp*(max(ex(c['water_face'][0]),D(0))*ex(ts)-max(-ex(c['water_face'][0]),D(0))*ex(r['temperature'][0]))
            pond=surface_delta-external+ground;combined=D(soil['column_residual'])+pond
            assert abs(pond)<=D('1e-9') and abs(combined)<=D('1e-9')
        reports.append(dict(independent_pond_residual_J_cm2=str(pond),independent_combined_J_cm2=str(combined)))
    return reports

def run(output,bundle,provider_build,opt):
    output.mkdir(exist_ok=False);start=time.monotonic();metadata=json.loads((bundle/'BUILD.json').read_bytes());compiler=Path(shutil.which('gfortran'))
    assert metadata['optimization']==opt and H(compiler.read_bytes())==metadata['compiler_sha256']
    for p,pin in metadata['sources'].items():assert H((ROOT/p).read_bytes())==pin
    old=json.loads((provider_build/'BUILD.json').read_bytes())
    for p,pin in old['recovered_provider'].items():assert H((provider_build/'provider'/p).read_bytes())==pin
    source,identity=driver();(output/'driver.f90').write_text(source,encoding='utf8');(output/'DRIVER_IDENTITY.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8')
    excluded={Path(p).name for p in old['original_main_excluded']}
    original_objects=[p for p in (provider_build/'provider/swap-obj').glob('*.o') if p.name not in excluded]
    objects=[bundle/(Path(p).stem+'.o') for p in model.SOURCE_PATHS]+[bundle/'energy17_temperature.o']
    binary=output/('rollback.exe' if os.name=='nt' else 'rollback');cmd=[str(compiler),'-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-I',str(bundle),'-I',str(provider_build/'provider/swap-obj'),str(output/'driver.f90'),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature',*map(str,original_objects),*map(str,objects),str(provider_build/'provider/ttutil-obj/libttutil.a'),'-o',str(binary)]
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    config=output/'energy17.dat';config.write_text('ENERGY17_POND_SURFACE_V1\n0\n15 12 10 8 7 9\n15 8\n14 0.0001\n',encoding='ascii')
    scenarios=[('gross',0,1),('gross',1,2),('rain',0,1),('runoff',1,2),('evap',1,1)]+[(s,b,k) for s,b,k in [('refuse-surface-mass',0,2),('refuse-meteo',1,2),('refuse-depth',0,1),('refuse-air',1,1),('refuse-water',0,2)]]
    reports={}
    for label,branch,bottom in scenarios:
        name=f'{label}-{branch}-{bottom}';d=output/name;d.mkdir();env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY17='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(config),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
        q=subprocess.run([str(binary),'checked','1',str(bottom),label,str(branch)],cwd=d,env=env,capture_output=True,timeout=20);(d/'stdout').write_bytes(q.stdout);(d/'stderr').write_bytes(q.stderr);assert q.returncode==0,(name,q.stdout,q.stderr)
        report=dict(observations=observe(d),original_input_bytes_unchanged=True)
        if label.startswith('refuse-'):
            for kind in ('PHYSICAL','INPUT'):assert (d/('REFUSAL_'+kind+'_BEFORE.bin')).read_bytes()==(d/('REFUSAL_'+kind+'_AFTER.bin')).read_bytes()
            assert (d/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()!=(d/'REFUSAL_PHYSICAL_BEFORE.bin').read_bytes()
            assert (d/'DIRECT_CONTROL_STATE.bin').read_bytes()==(d/'RETRY_STATE.bin').read_bytes()
            report.update(restored_thermal_and_pond_bytes=(d/'REFUSAL_PHYSICAL_AFTER.bin').stat().st_size,unchanged_input_bytes=(d/'REFUSAL_INPUT_AFTER.bin').stat().st_size,actual_original_B1_mutation=True,exact_same_process_retry=True)
        reports[name]=report
    result=dict(status='ACTUAL_ORIGINAL_FINITE_POND_ADAPTER_THERMAL_AND_POND_NATIVE_BYTES_ROLLBACK_RETRY_LOCAL_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_bundle_source=metadata['actual_source'],optimization=opt,positive_contexts=5,managed_refusals=5,observations=reports,command=cmd,compiler_sha256=metadata['compiler_sha256'],binary_sha256=H(binary.read_bytes()),production_source_recompiles=0,original_legacy_compiles=0,old_model_periods_repeated=0,wall_seconds=time.monotonic()-start,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('observations','command')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--provider-build',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.bundle.resolve(),a.provider_build.resolve(),a.opt)
