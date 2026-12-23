"""Bounded native composition checks; manufactured states, actual grass scalars."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
from native_build_snapshot import snapshot_sources
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt,packet=None,annual_packet=None):
 out.mkdir(exist_ok=True,parents=True)
 targets=['src/adapter/mod_b2_accepted_crop_root_binding.f90','src/adapter/mod_b2_micro_root_packet.f90','tests/b2-native/vegetation_contract.f90']
 closure=subprocess.check_output([sys.executable,'-B',str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',*targets],cwd=ROOT,text=True).splitlines()
 exe=out/'vegetation.exe'
 compile_files,source_hashes=snapshot_sources(ROOT,out,closure,'vegetation')
 cmd=['gfortran','-'+opt,'-ffree-line-length-none','-fopenmp','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*compile_files,'-o',str(exe)]
 t=time.perf_counter();a=subprocess.run(cmd,cwd=out,capture_output=True,text=True)
 if a.returncode:raise RuntimeError(a.stderr)
 compile_s=time.perf_counter()-t
 owner_packet=packet.parent/'grass_owners.in' if packet else None
 a=subprocess.run([str(exe),*([str(packet.resolve()),str(owner_packet.resolve()),str((packet.parent/'micro_roots.in').resolve())] if packet else [])],cwd=out,capture_output=True,text=True)
 if a.returncode:raise RuntimeError(a.stdout+a.stderr)
 assert 'B2_VEGETATION_COMPOSITION=PASS' in a.stdout
 if packet:
  assert 'ACTUAL_HELSINKI_GRASS_PARAMETER_PACKET=PASS' in a.stdout
  assert 'ACTUAL_HELSINKI_GRASS_OWNER_CONSTRUCTION=PASS' in a.stdout
  for tag,data in [('corrupt',packet.read_bytes().replace(b'KDIF ',b'WRONG ',1)),('trailing',packet.read_bytes()+b'EXTRA\n'),('truncated',packet.read_bytes()[:40])]:
   bad=out/(tag+'.in');bad.write_bytes(data)
   failure=subprocess.run([str(exe),str(bad)],cwd=out,capture_output=True,text=True)
   assert failure.returncode!=0,tag+' packet must fail'
  fixture_ref='85c0f7838d56c63d49f16af8242bdf4cbe4219d9:tests/fwof/test_fwof34_accepted_window_runtime_lineage.f90'
  original=subprocess.check_output(['git','show',fixture_ref],cwd=ROOT)
  fixture=out/'fwof34_model.f90'
  fixture_source=(original.split(b'\nprogram test_fwof34_accepted_window_runtime_lineage')[0]+b'\n').decode()
  # Old scalar fixture predates explicit mass completeness. Its ONLY storage
  # is water and its ONLY transfer is transfer_mass; declare those test facts.
  fixture_source=fixture_source.replace('procedure :: temporal_error => fwof34_temporal_error','procedure :: temporal_error => fwof34_temporal_error\n    procedure :: storage_accounting_status => scalar_complete')
  fixture_source=fixture_source.replace('outcome%mass_in = transfer_mass','outcome%mass_in = transfer_mass\n    outcome%mass_accounting_complete=.true.\n    outcome%missing_mass_contribution_mask=0')
  fixture_source=fixture_source.replace('end module mod_fwof34_test_model',"subroutine scalar_complete(self,state,complete,missing_mask)\n use iso_fortran_env,only:int64\n class(fwof34_model_t),intent(in)::self\n class(transaction_state_t),intent(in)::state\n logical,intent(out)::complete\n integer(int64),intent(out)::missing_mask\n complete=.true.;missing_mask=0_int64\n end subroutine\nend module mod_fwof34_test_model")
  fixture.write_text(fixture_source)
  daily_closure=subprocess.check_output([sys.executable,'-B',str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',str(fixture),'tests/b2-native/crop_daily_bridge_contract.f90'],cwd=ROOT,text=True).splitlines()
  daily_exe=out/'crop_daily.exe'
  daily_files,daily_hashes=snapshot_sources(ROOT,out,daily_closure,'crop_daily')
  daily_command=['gfortran','-'+opt,'-ffree-line-length-none','-fopenmp','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*daily_files,'-o',str(daily_exe)]
  compiled=subprocess.run(daily_command,cwd=out,capture_output=True,text=True)
  if compiled.returncode:raise RuntimeError(compiled.stderr)
  daily=subprocess.run([str(daily_exe),str(packet.resolve()),str(owner_packet.resolve())],cwd=out,capture_output=True,text=True)
  (out/'crop_daily_60d_stdout.txt').write_text(daily.stdout+daily.stderr)
  if daily.returncode:raise RuntimeError(daily.stdout+daily.stderr)
  assert 'B2_CROP_DAILY_BRIDGE_CONTROLLED_60D=PASS' in daily.stdout
  (out/'crop_daily_60d_receipt.json').write_text(json.dumps(dict(scope='controlled 60-day native crop transaction; F-WOF34 scalar physical test carrier; actual original grass parameters; manufactured weather and uptake rates; not regional coupled physics',opt=opt,stdout=daily.stdout,fixture_ref=fixture_ref,fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),source_sha256=daily_hashes),indent=2))
  if annual_packet:
   annual_closure=subprocess.check_output([sys.executable,'-B',str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',str(fixture),'tests/b2-native/annual_daily_bridge_contract.f90'],cwd=ROOT,text=True).splitlines()
   annual_files,annual_hashes=snapshot_sources(ROOT,out,annual_closure,'annual_daily')
   annual_exe=out/'annual_daily.exe'
   annual_command=['gfortran','-'+opt,'-ffree-line-length-none','-fopenmp','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*annual_files,'-o',str(annual_exe)]
   compiled=subprocess.run(annual_command,cwd=out,capture_output=True,text=True)
   if compiled.returncode:raise RuntimeError(compiled.stderr)
   annual=subprocess.run([str(annual_exe),str(annual_packet.resolve()),str((annual_packet.parent/'annual_owners.in').resolve())],cwd=out,capture_output=True,text=True)
   (out/'annual_daily_120d_stdout.txt').write_text(annual.stdout+annual.stderr)
   if annual.returncode:raise RuntimeError(annual.stdout+annual.stderr)
   assert 'B2_ANNUAL_DAILY_BRIDGE_CONTROLLED_120D=PASS' in annual.stdout
   (out/'annual_daily_120d_receipt.json').write_text(json.dumps(dict(scope='controlled 120-day native annual maize transaction; actual original Lemvig maize parameters; manufactured weather/head/uptake; F-WOF34 scalar physical test carrier; NOT regional coupled physics',opt=opt,stdout=annual.stdout,source_sha256=annual_hashes),indent=2))
 receipt=dict(status='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,scope='actual grass parameters; manufactured hydraulic/root states',compile_s=compile_s,stdout=a.stdout,closure=closure,source_sha256=source_hashes)
 (out/'vegetation_receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps({k:v for k,v in receipt.items() if k not in ('closure','source_sha256')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--packet',type=Path);p.add_argument('--annual-packet',type=Path);a=p.parse_args();run(a.output.resolve(),a.opt,a.packet,a.annual_packet)
