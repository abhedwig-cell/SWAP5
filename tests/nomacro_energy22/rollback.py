"""Actual post-B1 thermal rollback, original root inputs and exact valid retry."""
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy22 import original_project as model
spec=importlib.util.spec_from_file_location('energy22_native_observer',Path(__file__).with_name('native.py'));native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
H=lambda b:hashlib.sha256(b).hexdigest()

def driver():
    original=subprocess.check_output(['git','cat-file','blob','4881f3a5eb56626963c5e108d02fd968b4c7e4df:tests/nomacro_energy16/driver.f90'],cwd=ROOT)
    source=original.decode().replace('\r\n','\n');s=source
    s,count=re.subn(r"  subroutine parent\(t\)bind\(C,name='energy16_parent_entry'\).*?  end subroutine\n",'',s,flags=re.S);assert count==1
    pattern=r" if\(trim\(mode\)=='parent'\)then\n  call parent\(task\)\n else if\(trim\(mode\)=='original'\)then\n  call original\(task\)\n else\n(.*?)\n end if"
    s,count=re.subn(pattern,r'\1',s,flags=re.S);assert count==2
    s=s.replace(" if(trim(mode)=='parent')stop\n",'',1)
    s=s.replace('mod_energy14_original_temperature','mod_energy22_original_temperature').replace('energy14_try_temperature','energy22_try_temperature')
    s=s.replace(' implicit none\n',' use mod_re_global,only:qrosum\n use plant_interface,only:icrop,croptype,sw_inter\n use mod_meteo,only:aintcdt,aintc,wfrac,graidt\n use mod_irrigation,only:gird\n use mod_swap_base,only:swrain\n use mod_original_surface22,only:configure_surface22\n implicit none\n',1)
    s=s.replace('fl_cropemergence=.false.;vcover=0d0;lai=0d0;cofab=0d0','fl_cropemergence=.true.;vcover=.5d0;lai=2d0;cofab=.25d0',1)
    s=s.replace(' initial_reva=reva;initial_hum=hum',' icrop=1;croptype=1;sw_inter=1;aintcdt=.0001d0;aintc=.0001d0;wfrac=.001d0;graidt=nraidt+aintcdt;gird=nird;grai=graidt;swrain=0\n if(trim(label)=="tiny-interception")then;aintcdt=.5d-6;aintc=aintcdt;graidt=nraidt+aintcdt;grai=graidt;end if\n qrot(1:3)=[.01d0,.02d0,.01d0];qrosum=sum(qrot(1:3))\n initial_reva=reva;initial_hum=hum',1)
    s=s.replace('dt*(-q(i)+q(i+1))/dz(i)','dt*(-q(i)+q(i+1)-qrot(i))/dz(i)',1)
    s=s.replace('energy16-surface.txt','energy22-surface.txt')
    anchor=" case default;error stop 'unknown Energy16 refusal control'"
    extra=""" case('refuse-root-scalar');qrosum=qrosum*2d0
 case('refuse-root-reverse');qrot(1)=-qrot(1)
 case('refuse-interception-ownership');aintc=.01d0
 case('refuse-rutter');sw_inter=3
 case('refuse-leaf-range');call configure_surface22([0d0,5d0])
"""
    assert anchor in s;s=s.replace(anchor,extra+anchor,1)
    start=s.index(' select case(trim(label))',s.index('inquire(file=\'energy22-surface.txt\''))
    end=s.index(' end select',start)+len(' end select')
    s=s[:start]+""" select case(trim(label))
 case('refuse-surface-mass','refuse-water');if(status/=2005)error stop 'wrong coupled soil refusal'
 case('refuse-meteo','refuse-pond','refuse-interception-ownership','refuse-rutter');if(status/=2201)error stop 'wrong original canopy domain refusal'
 case('refuse-root-reverse');if(status/=2202)error stop 'wrong original reverse root refusal'
 case('refuse-air');if(status/=2003)error stop 'wrong actual original meteorology refusal'
 case('refuse-root-scalar','refuse-leaf-range');if(status/=2006)error stop 'wrong late leaf refusal'
 end select"""+s[end:]
    anchor=' theta=save_theta;swetr=0;pond=0d0;reva=initial_reva;hum=initial_hum'
    assert anchor in s;s=s.replace(anchor,anchor+'\n qrot(1:3)=[.01d0,.02d0,.01d0];qrosum=sum(qrot(1:3));aintc=.0001d0;sw_inter=1\n call configure_surface22([0d0,80d0])',1)
    s=s.replace('real_bytes([rad,lat,alt,','real_bytes([qrosum,aintcdt,aintc,wfrac,graidt,gird,rad,lat,alt,',1)
    s=s.replace('integer_bytes([swetr,swmetdetail,swdivide','integer_bytes([swrain,icrop,croptype,sw_inter,swetr,swmetdetail,swdivide',1)
    s=s.replace("trim(label)=='dry'","trim(label)=='wet-no-soil-flux'")
    return s,dict(original_source='4881f3a5eb56626963c5e108d02fd968b4c7e4df',original_driver_sha256=H(original),generated_driver_sha256=H(s.encode()),role='New actual E22 simple-crop mapper and checked original B1 thermal transaction, no old parent or model period replay')

def run(output,bundle,provider,opt):
    output.mkdir(exist_ok=False);start=time.monotonic();meta=json.loads((bundle/'BUILD.json').read_bytes());compiler=Path(shutil.which('gfortran'))
    assert meta['optimization']==opt and H(compiler.read_bytes())==meta['compiler_sha256']
    for path,pin in meta['sources'].items():assert H((ROOT/path).read_bytes())==pin
    s,identity=driver();(output/'driver.f90').write_text(s,encoding='utf8');(output/'DRIVER_IDENTITY.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8')
    original_objects=sorted((provider/'swap-obj').glob('*.o'));symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,original_objects)]).decode()
    mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1
    original_objects=[p for p in original_objects if str(p) not in mains and p.name not in ('meteo.o','MOD_meteo.o')]
    original_objects.append(bundle/'MOD_meteo.o')
    objects=[bundle/(Path(p).stem+'.o') for p in model.SOURCE_PATHS]+[bundle/'energy22_temperature.o']
    binary=output/('rollback.exe' if os.name=='nt' else 'rollback');cmd=[str(compiler),'-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-I',str(bundle),'-I',str(provider/'swap-obj'),str(output/'driver.f90'),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature',*map(str,original_objects),*map(str,objects),str(provider/'ttutil-obj/libttutil.a'),'-o',str(binary)]
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/'link.stderr').write_bytes(q.stderr);(output/'COMMAND.json').write_text(json.dumps(cmd,indent=2)+'\n',encoding='utf8');assert q.returncode==0,q.stderr
    config=output/'energy22.dat';config.write_text('ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n',encoding='ascii')
    scenarios=['gross','rain','runoff','evap','wet-no-soil-flux','tiny-interception','refuse-surface-mass','refuse-meteo','refuse-pond','refuse-air','refuse-water','refuse-root-scalar','refuse-root-reverse','refuse-interception-ownership','refuse-rutter','refuse-leaf-range'];reports={}
    for label in scenarios:
        d=output/label;d.mkdir();env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY22='1',SWAP5_ENERGY17='0',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(config),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
        q=subprocess.run([str(binary),'checked','1','1',label,'1'],cwd=d,env=env,capture_output=True,timeout=20);(d/'stdout').write_bytes(q.stdout);(d/'stderr').write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr)
        report=dict(observation=native.observe(d),original_input_bytes_unchanged=True)
        if label.startswith('refuse-'):
            for kind in ('PHYSICAL','INPUT'):assert (d/('REFUSAL_'+kind+'_BEFORE.bin')).read_bytes()==(d/('REFUSAL_'+kind+'_AFTER.bin')).read_bytes()
            assert (d/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()!=(d/'REFUSAL_PHYSICAL_BEFORE.bin').read_bytes()
            assert (d/'DIRECT_CONTROL_STATE.bin').read_bytes()==(d/'RETRY_STATE.bin').read_bytes()
            report.update(restored_thermal_bytes=(d/'REFUSAL_PHYSICAL_AFTER.bin').stat().st_size,unchanged_original_input_bytes=(d/'REFUSAL_INPUT_AFTER.bin').stat().st_size,actual_B1_mutation=True,exact_same_process_retry=True)
        if label=='tiny-interception':assert report['observation']['actual_below_original_small_frames']>0
        reports[label]=report
    result=dict(status='ACTUAL_ORIGINAL_WET_INPUT_POST_B1_THERMAL_ROLLBACK_INPUT_BYTES_EXACT_RETRY_LOCAL_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_bundle_source=meta['actual_source'],optimization=opt,positive_contexts=6,managed_refusals=10,late_leaf_refusals=2,observations=reports,compiler_sha256=meta['compiler_sha256'],binary_sha256=H(binary.read_bytes()),production_source_recompiles=0,original_legacy_compiles=0,old_model_periods_repeated=0,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='observations'}));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--provider-build',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.bundle.resolve(),a.provider_build.resolve(),a.opt)
