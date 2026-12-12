"""Restore literal retained input/probe bytes; never restamp original producers."""
from pathlib import Path
from contextlib import ExitStack
import json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
DATA='44ef764eb59ab38f7924bf08c3c2dc94d308ce64'
SPECS={
 'named':('TILLAGE54_INTERIOR_RETAINED49_DEPTH3_INPUTS_AND_EXACT_FACTORY_CODE_RAW_V9','faa49c210002b468b8c9a2a56dd2a61fe54948e6a854b72a04950574f5ec5365','work/t54ii1/','TILLAGE54_FOUR_ORIGINAL_INTERIOR_ACCEPTANCES_IMPORT_FAILURE_AND_CURRENT_CONTROLLER_CODE_RAW_V10','evidence/tillage54-interior-original-v1/RESULT.json'),
 'optional':('TILLAGE54_EFFECTIVE_WEATHER_NINE_REACHABILITY_INPUTS_FACTORY_AND_PROBE_CODE_RAW_V11','dd56b899278d0fee11c04abf385dddcfbb32f2114a84062c015ceb392cae7343','work/t54efi1/','TILLAGE54_FOUR_INTERIOR_CURRENT_CONTEXTS_AND_ORIGINAL_OPTIONAL_WEATHER_DEFAULTS_RAW_V12','evidence/tillage54-effective-weather-original-v1/RESULT.json'),
 'inline':('TILLAGE54_INTERIOR_INLINE_BOUNDARY_UNITS_AND_LITERAL_FACTORY_ORIGINAL_CURRENT_CONTROLLER_CODE_RAW_V16','1088d0050d21b356a9f858506f7a391db55f7fe6c728ec77ffa814ca61e21475','work/t54inl1/','TILLAGE54_FOUR_CURRENT_INLINE_INTERIOR_NATIVE_PUBLIC_CONTEXTS_AND_ORIGINAL_WITNESSES_RAW_V17','evidence/tillage54-inline-interior-original-v1/RESULT.json')}

def materialize(repository,output,family):
 repository,output=Path(repository),Path(output);assert output.is_dir() and not list(output.iterdir());stem,sha,prefix,probe_stem,probe_path=SPECS[family]
 with ExitStack() as stack:
  proof=GitArchiveSource(repository,subprocess.check_output(['git','rev-parse','HEAD'],cwd=repository).decode().strip());a=Archive(proof,stem,stack);assert a.record['sha256']==sha
  for name in sorted(a.names):
   if name.startswith(prefix):
    p=output/name[len(prefix):];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(a.get(name))
  source=json.loads((output/'SOURCE.json').read_bytes());assert len(source['rows'])==(9 if family=='optional' else 2)
  probe=Archive(proof,probe_stem,stack);raw=probe.get(probe_path);q=json.loads(raw);assert q['accepted_original_component_initializations']==4 and q['original_density_observations']==140
  for row in q['records']:
   seed=next(v for v in source['rows'] if v['case']==row['mode']);assert row['input_inventory']==seed['inventory']
   if family!='optional':assert row['original_reader_accepted']
  (output/'ORIGINAL_PROBES.json').write_bytes(raw)
  record=dict(status='EXACT_RETAINED_INPUT_AND_ORIGINAL_PROBE_BYTES_RESTORED',family=family,data=DATA,original_source_records_unchanged=True,actual_materializer_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repository).decode().strip(),compiler_executions=0,model_executions=0)
  (output/'MATERIALIZATION.json').write_text(json.dumps(record,indent=2)+'\n');return record
