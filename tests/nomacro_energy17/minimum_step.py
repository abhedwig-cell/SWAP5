"""Force one exhausted original production call: no unconverged accepted day."""
import argparse,copy,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy17 import original_project as model
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,bundle,origin,opt):
    output.mkdir(exist_ok=False);meta=json.loads((bundle/'BUILD.json').read_bytes());compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==meta['compiler_sha256']
    for path,pin in meta['sources'].items():assert H((ROOT/path).read_bytes())==pin
    source='''subroutine force_minimum_call()bind(C,name='__wrap_headcalc_')
use variables,only:maxit,fldtmin,dt,dtmin
implicit none
interface
 subroutine production_headcalc()bind(C,name='__real_headcalc_')
 end subroutine
end interface
! Labelled numerical failure injection AFTER original input validation.
! Zero allowed iterations and minimum-step flag force actual exhausted path.
maxit=0;fldtmin=.true.;dt=dtmin
call production_headcalc()
error stop 'FORCED_UNCONVERGED_CALL_RETURNED_WITHOUT_REFUSAL'
end subroutine
'''
    unit=output/'forced-headcalc.f90';unit.write_text(source,encoding='utf8')
    cmd=[str(compiler),'-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-I',str(bundle),'-I',str(origin/'parent'),'-I',str(origin/'provider/build/swap-obj'),'-J',str(output),'-c',str(unit)]
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=30);(output/'compile.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    control=output/'control-bundle';control.mkdir()
    for name in ['day_kernel.exe' if os.name=='nt' else 'day_kernel','restart_publish.dll' if os.name=='nt' else 'restart_publish.so']:shutil.copy2(bundle/name,control/name)
    donor=control/('energy17-donor.exe' if os.name=='nt' else 'energy17-donor');link=meta['commands'][-1][:];link[link.index('-o')+1]=str(donor);link+=['-Wl,--wrap=headcalc_',str(output/'forced-headcalc.o')]
    q=subprocess.run(link,cwd=output,capture_output=True,timeout=45);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    instrumented=copy.deepcopy(meta);instrumented['donor_sha256']=H(donor.read_bytes());instrumented['test_control']=dict(role='Actual original minimum-step exhausted-iteration refusal only; no physical model period',wrapper_sha256=H(unit.read_bytes()),compile_command=cmd,link_command=link,actual_control_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip())
    (control/'BUILD.json').write_text(json.dumps(instrumented,indent=2)+'\n',encoding='utf8')
    refusal=None
    try:model.run(control,origin/'case',origin/'energy17.dat',output/'attempt',1)
    except RuntimeError as ex:refusal=str(ex)
    assert refusal is not None
    stderr=(output/'attempt/original/donor.stderr').read_bytes();assert b'ENERGY17_UNCONVERGED_MINIMUM_STEP_REFUSED' in stderr
    assert not list((output/'attempt').glob('accepted-column-*-day-1.zip'))
    journal=output/'attempt/daily.jsonl';assert not journal.exists() or journal.read_bytes()==b''
    for name in ('energy08-trace.txt','energy17-surface.txt'):
        p=output/'attempt/original'/name;assert not p.exists() or p.stat().st_size==0
    result=dict(status='ACTUAL_PRODUCTION_UNCONVERGED_MINIMUM_STEP_REFUSED_BEFORE_HEAT_OR_DAY_PUBLICATION_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_bundle_source=meta['actual_source'],optimization=opt,one_controlled_production_call=True,production_source_recompiles=0,test_wrapper_units=1,accepted_physical_model_days=0,accepted_thermal_frames=0,refusal=refusal,controlled_donor_sha256=H(donor.read_bytes()),original_bundle_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--origin',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.bundle.resolve(),a.origin.resolve(),a.opt)
