"""Recover literal112 warm bundles and accepted day1 without model replay."""
import argparse,json,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science112.custody import Archive
from app.soil_energy112.original_project import identity,preflight,host

R=Path(__file__).resolve().parents[2]


def prepare(cache,output,resume_input_only=False):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    if not resume_input_only:assert not list(cache.iterdir())
    pin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['local112']
    assert pin['data']=='1688d5eed12b2794a6b8f0663a9df221a588fc45'
    archive=Archive(pin);records={}
    if resume_input_only:
        expected={'application/'+n[len('input-cache/application/'):] for n in archive.manifest['files'] if n.startswith('input-cache/application/')}
        present={p.relative_to(cache).as_posix() for p in cache.rglob('*') if p.is_file()}
        assert present and present<=expected
    def put(logical,target):
        assert target.resolve().is_relative_to(cache.resolve())
        body=archive.read(logical);target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():assert target.read_bytes()==body
        else:target.write_bytes(body)
        records[target.relative_to(cache).as_posix()]=dict(logical=logical,bytes=len(body),sha256=H(body),original_locator=archive.manifest['files'][logical])
    prefix='input-cache/application/'
    for logical in archive.manifest['files']:
        if logical.startswith(prefix):put(logical,cache/'application'/logical[len(prefix):])
    selected=preflight(cache/'application/case',cache/'application/energy26.dat')
    assert selected.get('SWMACRO')==0 and selected.get('SWTILL',0)==0 and selected.get('SWSOLU') in (0,1)
    origins={}
    for opt in ['O0','O2']:
        prefix='local/'+opt+'/build/selected/'
        for logical in archive.manifest['files']:
            if logical.startswith(prefix):put(logical,cache/opt/'selected'/logical[len(prefix):])
        logical='local/'+opt+'/public/application/selected/full/accepted-column-1-day-1.zip'
        checkpoint=cache/opt/'accepted-day1.zip';put(logical,checkpoint)
        binding,project=identity(cache/opt/'selected',cache/'application/case',cache/'application/energy26.dat')
        origin=cache/opt/'day1-origin';receipt=host.verify_checkpoint(checkpoint,1,binding,origin)
        origins[opt]=dict(checkpoint_sha256=H(checkpoint.read_bytes()),binding=binding,receipt=receipt,
            accepted_native_member_sha256={p.name:H(p.read_bytes()) for p in origin.iterdir()},
            model=project.model,nodes=project.nodes,start_clock=project.start_clock,solute=project.solute,age=project.age)
    q=dict(status='ACTUAL_RETAINED112_WARM_PRIVATE_BUNDLES_AND_ACCEPTED_DAY1_IDENTITIES_VERIFIED_NO_MODEL_REPLAY',
        actual_reader_source=actor,retained=pin,materialized=records,original_origins=origins,
        original_manufactured_model_role_preserved=True,original_binding_not_relabelled_as_new_control_binding=True,
        original_SWSOLU=selected.get('SWSOLU'),source_only_preparation_refusal='Initial helper assumed water-only, but the original admitted warm application is CDE1. Scope was corrected to preserve original active CDE and require its state in the worker replacement. No input changed.' if resume_input_only else None,
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,root_task_active=True)
    (cache/'MATERIALIZATION116.json').write_text(json.dumps(q,indent=2)+'\n')
    output.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(dict(status=q['status'],profiles=list(origins),materialized_files=len(records),nodes={k:v['nodes'] for k,v in origins.items()},model_executions=0)))
    return q


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--resume-input-only',action='store_true');a=p.parse_args();prepare(a.cache,a.output,a.resume_input_only)
