"""Exercise B2 F-KT custody with an ACTUAL native coupled caloric solve.

Reuses the existing manufactured four-cell coupled driver, without changing
its physical assertions. Adds publication and corruption controls afterward.
"""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from native_build_snapshot import snapshot_sources
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt,seasonal=False):
 out.mkdir(exist_ok=True,parents=True)
 label='kernel_seasonal' if seasonal else 'kernel_warm'
 original=(ROOT/('app/b2_native/seasonal_probe.f90' if seasonal else 'tests/b2-native/caloric_driver.f90')).read_text()
 source=original.replace(' use mod_b2_coupled_interval',' use mod_b2_kernel_state_adapter\n use mod_b2_interval_state\n use mod_kernel_transactions\n use mod_fmr_wofost_accepted_window_lineage\n use mod_b2_coupled_interval',1)
 source=source.replace(' integer::status',' type(b2_interval_state_t)::initial_b2,staged_b2,observed_b2,bad_b2\n type(kernel_committed_state_t)::committed_b2,budget_committed_b2\n type(kernel_checkpoint_t)::before_b2\n type(fmr_wofost_accepted_interval_certificate_t)::certificate_b2\n type(b2_winter_state_t)::canopy_b2,next_canopy_b2\n type(b2_winter_heat_result_t)::stageheat_b2\n integer::publication_status\n integer::status' if seasonal else ' type(b2_interval_state_t)::initial_b2,staged_b2,observed_b2,bad_b2\n type(kernel_committed_state_t)::committed_b2,budget_committed_b2\n type(kernel_checkpoint_t)::before_b2\n type(fmr_wofost_accepted_interval_certificate_t)::certificate_b2\n integer::publication_status\n integer::status',1)
 anchor=' mass=10*sum('
 if seasonal:anchor=" call trial_b2_seasonal_interval(solver,workspace,r,atmosphere,heat_base,capacity,hp,season,winter,canopy0, &\n  snowfall,-5d0,again)"
 assert source.count(anchor)==1
 added='''
 initial_b2%water=r%base_state;initial_b2%soil_temperature_c=heat_base%temperature0
 initial_b2%canopy_storage_mm=atmosphere%storage_mm
 initial_b2%canopy_temperature_c=atmosphere%canopy_water_temperature0_c
 initial_b2%boesten=atmosphere%boesten_state;initial_b2%identity=repeat('a',64)
 call stage_b2_interval_candidate(initial_b2,result%water%candidate_state,result%heat%temperature, &
  result%surface%storage_end_mm,result%surface%canopy_water_temperature1_c,result%surface%boesten_candidate, &
  seconds,result%produced,staged_b2,publication_status)
 if(publication_status/=B2_STATE_OK)error stop 'kernel staging'
 call initialize_b2_kernel_state(initial_b2,p%dz,heat_base%material,991_int64,0d0,committed_b2,publication_status)
 if(publication_status/=0)error stop 'kernel initialize'
 negative=result;negative%produced=.false.
 call commit_b2_kernel_candidate(committed_b2,staged_b2,negative,atmosphere,before_b2,publication_status)
 if(publication_status==0)error stop 'failed trial published'
 negative=result;negative%whole_external_j_m2=negative%whole_external_j_m2+100d0
 call commit_b2_kernel_candidate(committed_b2,staged_b2,negative,atmosphere,before_b2,publication_status)
 if(publication_status==0)error stop 'caloric corruption published'
 bad_b2=staged_b2;bad_b2%water%water_content(1)=bad_b2%water%water_content(1)+.0001d0
 call commit_b2_kernel_candidate(committed_b2,bad_b2,result,atmosphere,before_b2,publication_status)
 if(publication_status==0)error stop 'candidate corruption published'
 call snapshot_b2_kernel_state(committed_b2,observed_b2,ok)
 if(.not.ok.or.b2_state_fingerprint(observed_b2)/=b2_state_fingerprint(initial_b2))error stop 'rejected state changed'
 call commit_b2_kernel_candidate(committed_b2,staged_b2,result,atmosphere,before_b2,publication_status)
 if(publication_status/=0)error stop 'real native result not published'
 call certify_fkt_accepted_interval(before_b2,committed_b2,certificate_b2,publication_status)
 if(publication_status/=FMR_WOFOST_LINEAGE_OK.or..not.certificate_b2%ready())error stop 'native certificate unavailable'
 call snapshot_b2_kernel_state(committed_b2,observed_b2,ok)
 if(.not.ok.or.b2_state_fingerprint(observed_b2)/=b2_state_fingerprint(staged_b2))error stop 'published bytes drift'
 call commit_b2_kernel_candidate(committed_b2,staged_b2,result,atmosphere,before_b2,publication_status)
 if(publication_status==0)error stop 'duplicate stale state published'
 print *, 'B2_REAL_COUPLED_FKT_PUBLICATION=PASS'
'''
 if seasonal:
  added='''
 initial_b2%water=r%base_state;initial_b2%soil_temperature_c=heat_base%temperature0
 initial_b2%canopy_storage_mm=canopy0%water%liquid+canopy0%water%ice
 initial_b2%canopy_temperature_c=canopy0%water%temperature
 initial_b2%boesten=atmosphere%boesten_state;initial_b2%identity=winter%identity
 canopy_b2=winter;canopy_b2%surface=canopy0
 call stage_b2_interval_candidate(initial_b2,result%accepted_water,result%heat%temperature_c, &
  result%canopy%phase%candidate%water%liquid+result%canopy%phase%candidate%water%ice, &
  result%canopy%phase%candidate%water%temperature,result%surface%boesten_candidate,seconds,result%produced,staged_b2,publication_status)
 if(publication_status/=0)error stop 'seasonal kernel staging'
 stageheat_b2%produced=.true.;stageheat_b2%liquid_theta=result%heat%liquid_theta;stageheat_b2%ice_theta=result%heat%ice_theta
 call stage_b2_winter_candidate(canopy_b2,stageheat_b2,result%canopy%phase,seconds,next_canopy_b2,publication_status)
 if(publication_status/=0)error stop 'seasonal canopy staging'
 call initialize_b2_kernel_state(initial_b2,p%dz,heat_base%material,992_int64,0d0,committed_b2,publication_status, &
  winter,canopy_b2,season%pool%phase%ice_cp)
 if(publication_status/=0)error stop 'seasonal kernel initialize'
 again=result;again%whole_external_j_m2=again%whole_external_j_m2+100d0
 call commit_b2_seasonal_kernel_candidate(committed_b2,staged_b2,next_canopy_b2,again,atmosphere,snowfall,before_b2,publication_status)
 if(publication_status==0)error stop 'corrupt seasonal caloric published'
 call snapshot_b2_kernel_state(committed_b2,observed_b2,ok)
 if(.not.ok.or.b2_state_fingerprint(observed_b2)/=b2_state_fingerprint(initial_b2))error stop 'seasonal rejection changed state'
 call commit_b2_seasonal_kernel_candidate(committed_b2,staged_b2,next_canopy_b2,result,atmosphere,snowfall,before_b2,publication_status,'UNKNOWN')
 if(publication_status==0)error stop 'unknown numerical profile published'
 budget_committed_b2=committed_b2
 call commit_b2_seasonal_kernel_candidate(budget_committed_b2,staged_b2,next_canopy_b2,result,atmosphere,snowfall,before_b2,publication_status,'budget')
 if(publication_status/=0)error stop 'explicit native budget profile not published'
 call snapshot_b2_kernel_state(budget_committed_b2,observed_b2,ok)
 if(.not.ok.or.b2_state_fingerprint(observed_b2)/=b2_state_fingerprint(staged_b2))error stop 'budget publication physical bytes drift'
 call commit_b2_seasonal_kernel_candidate(committed_b2,staged_b2,next_canopy_b2,result,atmosphere,snowfall,before_b2,publication_status)
 if(publication_status/=0)error stop 'native seasonal result not published'
 call certify_fkt_accepted_interval(before_b2,committed_b2,certificate_b2,publication_status)
 if(publication_status/=0.or..not.certificate_b2%ready())error stop 'seasonal lineage certificate unavailable'
 print *, 'B2_REAL_SEASONAL_FKT_PUBLICATION=PASS'
'''
 source=source.replace(anchor,added+anchor,1)
 driver=out/(label+'_driver.f90');driver.write_text(source)
 targets=['tests/fsi/fsi04_real_headcalc_stubs.f90','src/adapter/mod_reference_richards_legacy_binding.f90','src/legacy/b1_10_port/headcalc.f90',str(driver)]
 closure=subprocess.check_output([sys.executable,'-B',str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',*targets],cwd=ROOT,text=True).splitlines()
 exe=out/(label+'.exe')
 compile_files,source_hashes=snapshot_sources(ROOT,out,closure,label)
 command=['gfortran','-'+opt,'-ffree-line-length-none','-fopenmp','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*compile_files,'-o',str(exe)]
 compiled=subprocess.run(command,cwd=out,capture_output=True,text=True)
 if compiled.returncode:raise RuntimeError(compiled.stderr)
 native=subprocess.run([str(exe),'60'],cwd=out,capture_output=True,text=True)
 (out/(label+'_stdout.txt')).write_text(native.stdout+native.stderr)
 if native.returncode:raise RuntimeError(native.stdout+native.stderr)
 assert ('B2_REAL_SEASONAL_FKT_PUBLICATION=PASS' if seasonal else 'B2_REAL_COUPLED_FKT_PUBLICATION=PASS') in native.stdout
 receipt=dict(scope=('ACTUAL native seasonal snow/ice coupled solve' if seasonal else 'ACTUAL native warm coupled solve')+' on manufactured four-cell caloric fixture; reference-floor F-KT publication, no temporal accuracy certificate',opt=opt,stdout=native.stdout,source_sha256=source_hashes)
 (out/(label+'_receipt.json')).write_text(json.dumps(receipt,indent=2));print(json.dumps({k:v for k,v in receipt.items() if k!='source_sha256'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--seasonal',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.seasonal)
