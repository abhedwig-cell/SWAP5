"""Actual bundle reuse refuses foreign correction identity before any model call."""
from pathlib import Path
import argparse,copy,hashlib,json,shutil,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from experimental_project import load
from daily_coupling import validate_bundle
from corrected_tspack import POLICY
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for n in ['build','input','reference-work','work','output']:p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    assert a.work.exists() and not list(a.work.iterdir()) and not a.output.exists();a.output.mkdir()
    before=(a.build/'BUILD.json').read_bytes();project=load(a.input,soil_table_policy=POLICY)
    validate_bundle(a.build,a.reference_work,project)
    clone=a.work/'bundle';shutil.copytree(a.build,clone);validate_bundle(clone,a.reference_work,project)
    original=(clone/'BUILD.json').read_bytes();meta=json.loads(original);controls=[]
    for role in ['generator','patch_source','patch_manifest','order','policy']:
        poison=copy.deepcopy(meta);identity=poison['identity'];correction=identity['soil_table_correction']
        if role=='generator':correction['generator_sha256']='0'*64
        elif role=='patch_source':correction['ordered_patches'][0]['source_sha256']='0'*64
        elif role=='patch_manifest':correction['ordered_patches'][0]['manifest_sha256']='0'*64
        elif role=='order':correction['ordered_patches'].reverse()
        else:identity['soil_table_policy']='original-tspack-v1'
        raw=(json.dumps(poison,indent=2)+'\n').encode();(clone/'BUILD.json').write_bytes(raw)
        try:validate_bundle(clone,a.reference_work,project)
        except ValueError as failure:
            expected='Bundle soil-table interpolation policy differs' if role=='policy' else 'Bundle ordered original TSPACK correction differs'
            assert str(failure)==expected,(role,str(failure));controls.append(dict(role=role,refusal=str(failure),mutated_BUILD_sha256=SHA(raw),model_executions=0));(a.output/(role+'-BUILD.json')).write_bytes(raw)
        else:raise AssertionError('Foreign original TSPACK correction accepted: '+role)
        (clone/'BUILD.json').write_bytes(original);validate_bundle(clone,a.reference_work,project)
    try:load(R/'reference/swap-4.3.1/projects/1.hupselbrook',soil_table_policy=POLICY)
    except ValueError as failure:controls.append(dict(role='inactive_table',refusal=str(failure),model_executions=0))
    else:raise AssertionError('Corrected table policy accepted for an inactive table')
    assert (a.build/'BUILD.json').read_bytes()==before and (clone/'BUILD.json').read_bytes()==original
    q=dict(status='SIX_ACTUAL_CORRECTED_TSPACK_REUSE_AND_INACTIVE_DOMAIN_CONTROLS_REFUSED',actual_observer=head,actual_original_BUILD_sha256=SHA(before),actual_clone_positive=True,original_build_unchanged=True,controls=controls,compiler_executions=0,model_executions=0)
    (a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status'],len(controls),flush=True)


if __name__=='__main__':main()
