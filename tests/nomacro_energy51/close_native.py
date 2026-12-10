"""Close actual native4 science only after genuine API and original-byte readback."""
import argparse,hashlib,json,pathlib,sys
from decimal import Decimal as D
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check
from tests.nomacro_energy51.read_http import SCI,RUN,PINS
H=lambda b:hashlib.sha256(b).hexdigest()
def close(directory):
    scope=check();api=json.loads((directory/'API.json').read_bytes());run=api['run'];assert run['id']==RUN and run['head_sha']==SCI and run['status']=='completed'and run['conclusion']=='success'
    assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs']);rows=[]
    for a in api['artifacts']:
        b=(directory/f'read-{a["id"]}-v2/RESULT.json').read_bytes();q=json.loads(b);e=q['independent_full_energy_summary'];platform=a['name'].removeprefix('ENERGY51-').rsplit('-',1)[0]
        assert q['original_scientific_actor']==SCI and q['original_run_id']==RUN and q['compiler_sha256']==PINS[platform]and q['original_archive_sha256']==a['digest'][7:]
        assert q['all_original_members_crc_sha_read']and q['independent_arithmetic_equal_to_original_witness']and not q['downloaded_binaries_executed']and not q['bulk_extraction']
        assert q['compiler_executions']==q['model_executions']==q['excluded_pair_actual_selections']==0
        assert e['all_cold_state_and_actual_parent_bytes_exact']and e['refusal_snapshot']['full_accepted_pending_and_declared_original_public_thermal_bytes_exact']
        assert D(e['maximum_full_origin_J_cm2'])<=D('1e-9')and D(e['maximum_origin_mass_kg_m2'])<=D('1e-12')
        rows.append(dict(artifact_id=a['id'],artifact_name=a['name'],bytes=q['original_archive_bytes'],sha256=q['original_archive_sha256'],compiler_sha256=q['compiler_sha256'],optimization=q['optimization'],actual_reader_source=q['actual_reader_source'],fresh_report_sha256=H(b),actual_intervals=e['actual_intervals'],cold_intervals=e['actual_cold_intervals'],actual_phase_parents=e['actual_hot_phase_parents'],actual_soil_parents=e['actual_hot_soil_parents'],maximum_full_origin_J_cm2=e['maximum_full_origin_J_cm2'],maximum_origin_mass_kg_m2=e['maximum_origin_mass_kg_m2'],all_original_HTTP_and_fresh_arithmetic_pass=True))
    assert {r['artifact_name']for r in rows}=={'ENERGY51-'+os+'-'+opt for os in PINS for opt in['O0','O2']}
    result=dict(status='FOUR_GENUINE_NATIVE_CONTEXTS_AND_ALL_ORIGINAL_HTTP_BYTES_INDEPENDENTLY_QUALIFIED_PARTIAL_DRAIN_FULL_ENERGY_BOUNDED',actual_closure_source=scope['actual_source'],scientific_actor=SCI,run_id=RUN,run_terminal_success=True,actual_native_jobs_terminal_success=4,native_four_contexts_qualified=True,contexts=rows,total_hot_intervals=sum(r['actual_intervals']for r in rows),total_hot_phase_parents=sum(r['actual_phase_parents']for r in rows),total_hot_soil_parents=sum(r['actual_soil_parents']for r in rows),maximum_origin_J_cm2=str(max(D(r['maximum_full_origin_J_cm2'])for r in rows)),maximum_origin_mass_kg_m2=str(max(D(r['maximum_origin_mass_kg_m2'])for r in rows)),new_compile_link_calls_each_context=13,original_numerical_compiles=0,original_periods_reexecuted=0,downloaded_binaries_executed=False,all_actual_original_native_hot_cold_files_exact=True,all_own_accepted_pending_and_declared_original_public_thermal_refusal_bytes_exact=True,original_B1_default_unchanged=True,original_B1_numerical_defect_established=False,universal_private_water_crop_rollback_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    (directory/'NATIVE4_CLOSURE_V1.json').write_text(json.dumps(result,indent=2)+chr(10));print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);a=p.parse_args();close(a.directory)
