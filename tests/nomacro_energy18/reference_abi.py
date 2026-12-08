"""Actual original snow witnesses and old compiled public-caller ABI preservation."""
import argparse,hashlib,io,json,shutil,subprocess,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='39ce2fde07fe21b2bc2a6110566eb9ab06d5b29d';H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def original_probe():
    raw=blob(BASE,'reference/swap-4.3.1/source-archives/SWAP.ZIP');assert H(raw)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    with zipfile.ZipFile(io.BytesIO(raw)) as z:member=z.read('SWAP/snow.f90')
    original=member.decode('cp1252').replace('\r\n','\n').replace('\r','');s=original;edits=[]
    def replace(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1);edits.append((a,b))
    replace('   public\n','   real(8),save::reference_phi18=0d0,reference_drain18=0d0\n   public\n')
    replace('      subl = 0.0d0\n','      subl = 0.0d0\n      reference_phi18=0d0;reference_drain18=0d0\n')
    replace('        melt = gsnow\n','        melt = gsnow\n        reference_phi18=melt\n')
    replace('        melt = max(0.0d0,(smelt + smeltr))\n','        melt = max(0.0d0,(smelt + smeltr))\n        reference_phi18=melt\n')
    replace('        melt = melt + qlw\n','        melt = melt + qlw\n        reference_drain18=qlw\n')
    restored=s
    for a,b in reversed(edits):assert restored.count(b)==1;restored=restored.replace(b,a,1)
    assert restored==original
    return s,dict(original_archive_sha256=H(raw),original_member_sha256=H(member),test_probe_sha256=H(s.encode()),complete_normalized_source_inverse=True,physical_statement_changes=0,edits=[dict(old=a,new=b) for a,b in edits])

def driver(query):
    fixture=(ROOT/'tests/nomacro_energy18/driver.f90').read_text(encoding='utf8').split(' subroutine fixture(k)',1)[1].split(' end subroutine',1)[0]
    lines=[]
    for line in fixture.splitlines():
        # Reuse only the explicit physical fixture, not a copied snow formula.
        kept=[part for part in line.split(';') if 'c%' not in part and 'c=snow_caloric18_inputs_t()' not in part]
        if kept:lines.append(';'.join(kept))
    fixture=' subroutine fixture(k)'+'\n'.join(lines)+'\n end subroutine\n'
    capture=(ROOT/'tests/nomacro_energy18/driver.f90').read_text(encoding='utf8').split(' function capture_snow(',1)[1].split(' end function',1)[0]
    capture=' function capture_snow('+capture+' end function\n'
    declarations=' type(snow_phase_observation18_t)::phase\n' if query else ''
    call=('call evaluate_snow_phase_reference_call(p,s,f,t0,t1,observed,flux,diag,phase)' if query else 'call evaluate_snow_reference_call(p,s,f,t0,t1,observed,flux,diag)')
    extra='''
 if(t1-t0==1d0)then
   if(transfer(phase%ice_melt_cm,0_int64)/=transfer(reference_phi18,0_int64).or. &
      transfer(phase%liquid_drainage_cm,0_int64)/=transfer(reference_drain18,0_int64)) &
      error stop 'OBSERVED_ORIGINAL_PHASE_OPERATION_CHANGED'
   write(*,'(a,1x,i0,1x,*(es26.17e3,1x))')'ACTUAL_ORIGINAL_PHASE',k,reference_phi18,reference_drain18
 endif
''' if query else ''
    return '''program abi_driver
 use iso_fortran_env,only:real64,int64
 use mod_snow_process
 use mod_snow,only:original_snow=>snow,ssnow,slw,gsnow,snrai,snowcoef,swsublim, &
   original_melt=>melt,original_sub=>subl,reference_phi18,reference_drain18
 implicit none
 type(snow_parameters_t)::p
 type(snow_state_t)::s,observed
 type(snow_forcing_t)::f
 type(snow_flux_result_t)::flux
 type(snow_diagnostics_t)::diag
 real(real64)::t0,t1,peva,emp,pond,actual(7),reference(7)
 integer::j,k,u
 integer,parameter::cases(10)=[1,4,5,6,7,8,9,10,11,18]
'''+declarations+'''
 open(newunit=u,file='ABI_RESULTS.bin',status='replace',access='stream',form='unformatted')
 do j=1,size(cases)
   k=cases(j);call fixture(k)
   '''+call+'''
   actual=[observed%snow_water_storage,observed%liquid_water_storage,flux%melt,flux%sublimation, &
     flux%potential_soil_evaporation,flux%reduced_soil_evaporation,flux%ponding_evaporation]
   if(t1-t0==1d0)then
     ssnow=s%snow_water_storage;slw=s%liquid_water_storage;gsnow=f%snowfall_input;snrai=f%rain_on_snow_input
     snowcoef=p%melt_coefficient;swsublim=p%suppress_sublimation
     peva=f%potential_soil_evaporation;emp=f%reduced_soil_evaporation;pond=f%ponding_evaporation
     call original_snow(2,f%soil_surface_temperature,f%mean_air_temperature,pond,peva,emp)
     reference=[ssnow,slw,original_melt,original_sub,peva,emp,pond]
     if(any(transfer(actual,[0_int64],7)/=transfer(reference,[0_int64],7)))error stop 'ACTUAL_ORIGINAL_SNOW_CHANGED'
   else
     if(diag%status/=SNOW_UNADMITTED_DURATION)error stop 'OLD_DURATION_GATE_CHANGED'
   endif
   write(u)k,capture_snow(observed,flux,diag)
'''+extra+'''
 enddo
 close(u)
 write(*,*)'ACTUAL_ORIGINAL_AND_PUBLIC_SNOW_OUTPUTS_PASS'
contains
'''+fixture+capture+'''end program
'''

def run(output,feedback,opt):
    output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    old_meta=json.loads((feedback/'RESULT.json').read_bytes());assert old_meta['optimization']==opt and H(compiler.read_bytes())==old_meta['compiler_sha256']
    for name,pin in old_meta['sources'].items():assert H((ROOT/name).read_bytes())==pin
    probe,identity=original_probe();(output/'original_snow_probe.f90').write_text(probe,encoding='utf8');(output/'ORIGINAL_SOURCE_INVERSE.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8')
    (output/'swap_base_flag.f90').write_text('module MOD_swap_base\nlogical::fl_initialize=.true.\nend module\nsubroutine swap_error(where,message)\ncharacter(*),intent(in)::where,message\nerror stop "UNEXPECTED_ORIGINAL_FATAL_ERROR_PATH"\nend subroutine\n',encoding='utf8')
    baseline=output/'baseline';baseline.mkdir();(baseline/'mod_snow_process.f90').write_bytes(blob(BASE,'src/process/mod_snow_process.f90'))
    (baseline/'driver.f90').write_text(driver(False),encoding='utf8');(output/'query_driver.f90').write_text(driver(True),encoding='utf8')
    def command(cmd,cwd,label):
        commands.append(cmd);q=subprocess.run(cmd,cwd=cwd,capture_output=True,timeout=45);(cwd/(label+'.stdout')).write_bytes(q.stdout);(cwd/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr)
    for name in ('swap_base_flag','original_snow_probe'):
        command([str(compiler),*flags,'-I',str(output),'-J',str(output),'-c',str(output/(name+'.f90'))],output,name)
    command([str(compiler),*flags,'-J',str(baseline),'-c',str(baseline/'mod_snow_process.f90')],baseline,'baseline')
    command([str(compiler),'-O0',*flags[1:],'-I',str(baseline),'-I',str(output),'-J',str(baseline),'-c',str(baseline/'driver.f90')],baseline,'old-caller')
    original=[str(output/(n+'.o')) for n in ('swap_base_flag','original_snow_probe')]
    binary='abi.exe' if __import__('os').name=='nt' else 'abi'
    direct=baseline/binary;command([str(compiler),*flags,str(baseline/'driver.o'),str(baseline/'mod_snow_process.o'),*original,'-o',str(direct)],baseline,'baseline-link')
    command([str(direct)],baseline,'baseline-run')
    replacement=output/'replacement';replacement.mkdir();target=replacement/binary
    command([str(compiler),*flags,str(baseline/'driver.o'),str(feedback/'mod_snow_process.o'),*original,'-o',str(target)],replacement,'replacement-link');command([str(target)],replacement,'replacement-run')
    assert (baseline/'ABI_RESULTS.bin').read_bytes()==(replacement/'ABI_RESULTS.bin').read_bytes()
    query=output/'query';query.mkdir();target=query/binary
    command([str(compiler),'-O0',*flags[1:],'-I',str(feedback),'-I',str(output),str(output/'query_driver.f90'),str(feedback/'mod_snow_process.o'),*original,'-o',str(target)],query,'query-link');command([str(target)],query,'query-run')
    assert (baseline/'ABI_RESULTS.bin').read_bytes()==(query/'ABI_RESULTS.bin').read_bytes()
    rows=[line for line in (query/'query-run.stdout').read_text().splitlines() if line.startswith('ACTUAL_ORIGINAL_PHASE')];assert len(rows)==9
    report=dict(status='ACTUAL_ORIGINAL_SNOW_PHASE_OPERATIONS_AND_UNCHANGED_OLD_COMPILED_PUBLIC_CALLER_ABI_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_production_source=old_meta['actual_source'],baseline=BASE,optimization=opt,compiler_sha256=old_meta['compiler_sha256'],original_source=identity,actual_original_comparisons=9,unchanged_old_caller_cases=10,queried_default_full_result_bytes_exact=True,old_caller_object_sha256=H((baseline/'driver.o').read_bytes()),result_sha256=H((query/'ABI_RESULTS.bin').read_bytes()),commands=commands,modern_production_recompiles=0,original_reference_units_compiled=1,test_flag_stub_units=1,wall_seconds=time.monotonic()-start,whole_snow_application_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,old_model_periods_repeated=0,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k not in ('commands','original_source')}));return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--feedback',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.feedback.resolve(),a.opt)
