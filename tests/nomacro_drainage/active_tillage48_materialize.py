"""Materialize exact retained synthetic inputs, preserving original SOURCE bytes."""
from contextlib import ExitStack
from pathlib import Path
import argparse, hashlib, json, subprocess
SHA=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=[
 ('deep','cfb0527cbe653c075ae9bd41ebe6e2ae66858d71','TILLAGE48_DISCOVERY_AND_REFERENCE_COMPONENT_RAW_V1','work/tillage48-inputs-v1/'),
 ('tail','7c52678c54761c99df58fe479c83f2ec5190a2e0','TILLAGE48_TARGETED_CACHE_SUCCESS_TIGHT_CENSORS_AND_POND_DIAGNOSTICS_RAW_V1','work/tillage48-cauchy-unchanged-tail-inputs-v1/')]

def materialize(repository,output):
 from optional_selector33_archives import Archive
 from frost_boundary_git_archive import GitArchiveSource
 assert output.is_dir() and not list(output.iterdir())
 records=[]
 with ExitStack() as stack:
  for kind,revision,stem,prefix in SOURCES:
   archive=Archive(GitArchiveSource(repository,revision),stem,stack)
   source=archive.get(prefix+'SOURCE.json');original=json.loads(source);root=output/kind;root.mkdir()
   (root/'SOURCE.json').write_bytes(source)
   for row in original['rows']:
    target=root/row['case'];target.mkdir()
    for name,digest in row['inventory'].items():
     raw=archive.get(prefix+row['case']+'/'+name);assert SHA(raw)==digest
     path=target/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
   records.append(dict(kind=kind,retained_data=revision,archive=stem,archive_manifest_sha256=archive.manifest_sha256,original_SOURCE_sha256=SHA(source),cases=len(original['rows']),original_SOURCE_rewritten=False))
 cases=[]
 deep=json.loads((output/'deep/SOURCE.json').read_bytes());tail=json.loads((output/'tail/SOURCE.json').read_bytes());tails={(v['original47_seed'].replace('depths3','depths5'),v['drainage'],v['bottom']):v for v in tail['rows']}
 for row in deep['rows']:
  if row['creation_role'].startswith('UNCHANGED'):continue
  bottom=row['bottom'];use_tail=bottom in (3,4);selected=tails[(row['original47_seed'],row['drainage'],bottom)] if use_tail else row
  policy=('tillage-cauchy-strict-water-1e-12-pond-jacobian48-v3' if bottom==3 else 'tillage-strict-water-1e-12-pond-jacobian48-v2' if bottom in (2,4,6,7) else 'strict-water-always-polish-v1')
  cases.append(dict(case=selected['case'],seed=row['original47_seed'],relative_input=('tail/' if use_tail else 'deep/')+selected['case'],inventory=selected['inventory'],drainage=row['drainage'],bottom=bottom,water_polish_policy=policy,depths=3 if use_tail else 5))
 assert len(cases)==105 and len({v['case'] for v in cases})==105
 q=dict(status='EXACT_RETAINED_SYNTHETIC_INPUT_BYTES_MATERIALIZED_COHERENT_SELECTION_NOT_HOST_QUALIFIED',actual_materializer_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repository).decode().strip(),sources=records,cases=cases,unchanged47_periods_selected=0,all_new_boundary_parameters_declared_synthetic=True,authentic_field_calibration=False,model_executions=0,compiler_executions=0)
 (output/'MATERIALIZATION.json').write_text(json.dumps(q,indent=2)+'\n');return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repository',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(materialize(a.repository,a.output)['status'])
