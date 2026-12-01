"""Actual production emissions versus immutable original and corrected producers."""
from pathlib import Path
import argparse,hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import daily_host as h
from experimental_project import load
from root_mass_reference import POLICY,MAGIC
SHA=lambda b:hashlib.sha256(b).hexdigest()
RAW='research/nomacro-audit-response-spatial01/evidence/A_G_RAW_V1.zip'
EXPECTED='8036d6d21cd8ebe41dc20d4ee585855352cdeb42f69a8388233344ec92f2f799'


def main():
    p=argparse.ArgumentParser()
    for key in ['reference-work','inputs','output']:p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();a.output.mkdir()
    git=lambda *v:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();raw=git('show','HEAD:'+RAW);assert SHA(raw)==EXPECTED
    z=zipfile.ZipFile(io.BytesIO(raw));q=dict(status='RUNNING',actual_source=head,original_raw_sha256=EXPECTED,contexts=[],compiler_executions=0,model_executions=0)
    def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    original_run=h.subprocess.run
    def no_compilation(cmd,*args,**kw):
        values=list(map(str,cmd))
        if any(v in ['-c','-o'] for v in values):raise AssertionError('Unexpected compilation in actual source-only contract')
        return original_run(cmd,*args,**kw)
    try:
        h.subprocess.run=no_compilation
        for opt in ['O0','O2']:
            for factor in [1,2,4]:
                literal=json.loads(z.read(f'block-B-v2/grass-g{factor}-day1/BUILD.json'))['identity']
                prefix=f'block-F-v1/grass-g1-O0/' if factor==1 and opt=='O0' else f'block-F-v2/grass-g{factor}-{opt}/'
                corrected_raw=z.read(prefix+'ACTUAL_RESEARCH_BUILD.json');corrected=json.loads(corrected_raw)['identity']
                # Literal audit/B producers are O2. Their unselected bytes are
                # compared atO2; corrected F producers own both actual profiles.
                for selected in ([False,True] if opt=='O2' else [True]):
                    label=f'g{factor}-{opt}-'+('corrected' if selected else 'literal')
                    project=load(a.inputs/f'grid{factor}',time_step_policy=h.NO_MACRO_TIME_POLICY,root_mass_reference=POLICY if selected else None)
                    target=a.output/label;target.mkdir()
                    current=h.build(a.reference_work,target,budget_retry=False,shared_pond_transfer=False,refresh_macro_final=False,
                        runtime_checkpoint=True,kernel_opt=opt,donor_opt=opt,project=project,source_only=True)
                    old=corrected if selected else literal
                    assert set(current['generated'])==set(old['donor_generated'])
                    for name,expected in old['donor_generated'].items():
                        actual=(target/name).read_bytes()
                        if selected and name=='macropore.f90':
                            assert actual.count(MAGIC)==2
                            actual=actual.replace(MAGIC,b'S5WAT007')
                        assert SHA(actual)==expected,(label,name,SHA(actual),expected)
                    assert current['donor_flags']==old['donor_flags']
                    for key in ['donor_modules','ttutil_modules','ttutil_library']:
                        assert current[key]==old[key],(label,key)
                    assert current['unchanged_donor_objects']==old['donor_objects']
                    item=dict(label=label,actual_project_case=project.case,actual_source_emission=current,
                        whole_generated_Fortran_exact_after_declared_native_magic_inverse=True,
                        actual_original_flags_and_SDK_exact=True,
                        reference_role='CORRECTED_PHYSICAL_REFERENCE' if selected else 'LITERAL_ORIGINAL_UNSELECTED',
                        original_corrected_producer_build_member=prefix+'ACTUAL_RESEARCH_BUILD.json' if selected else None,
                        original_corrected_producer_build_sha256=SHA(corrected_raw) if selected else None,
                        original_source_and_BUILD_rebound=False)
                    q['contexts'].append(item);save()
        q['status']='NINE_ACTUAL_DEFAULT_AND_CORRECTED_PRODUCTION_EMISSIONS_EXACT_WITH_GENUINE_PRODUCER_FLAGS_SDK_AND_NATIVE_INVERSE'
    except Exception as exc:q.update(status='FAILED_SOURCE_INHERITANCE_NOT_QUALIFIED',error=repr(exc));raise
    finally:h.subprocess.run=original_run;save()
    print(q['status'])

if __name__=='__main__':main()
