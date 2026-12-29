"""Extend exact prior local proof with only the newly executed34-node witness."""
import argparse,ast,json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science108.inspect import witness

def main(audit,out):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');raw=(audit/'fresh-local-v1/FRESH_LOCAL108.json').read_bytes();prior=json.loads(raw);assert prior['status']=='INDEPENDENT_LOCAL108_CURRENT_PUBLIC_FULL_ENERGY_OWN_NATIVE_COLD_LITERAL_PRESERVATION_AND_N34_PRIVATE_ROLLBACK_PASS';source=prior['actual_reader_source'];paths=['app/soil_energy108/backend.py','app/soil_energy108/original_project.py','app/soil_energy107/bridge_source.py','app/soil_energy105/private_source.py','tests/nomacro_science108/application.py','tests/nomacro_science108/build.py','tests/nomacro_science108/components.py','tests/nomacro_science108/driver_source.py','tests/nomacro_science108/rollback.py','tests/nomacro_science108/fresh_local.py'];assert blobs(source,paths)==blobs(actor,paths)
 p='tests/nomacro_science108/inspect.py';before=ast.parse(git('show',source+':'+p).decode()).body;now=ast.parse((R/p).read_text()).body;assert len(now)==len(before)+1 and isinstance(now[-1],ast.FunctionDef) and now[-1].name=='witness';assert all(ast.dump(a)==ast.dump(b) for a,b in zip(before,now))
 read=lambda n:(audit/n).read_bytes();contexts={opt:witness(read,'witness-'+opt+'-v1','rollback-'+opt+'-v1') for opt in ['O0','O2']};result=dict(status='CURRENT_LOCAL108_FULL_PUBLIC_ENERGY_NATIVE_COLD_LITERAL_PRESERVATION_AND_N34_ORIGINAL_GAP_SELECTED_PRIVATE_RESTORE_QUALIFIED',actual_reader_source=actor,inherited_actual_local_read=dict(path='fresh-local-v1/FRESH_LOCAL108.json',bytes=len(raw),sha256=H(raw),actual_source=source,compiled_application_and_original_reader_bodies_literal=True,only_new_witness_definition_appended=True),unchanged_local_read=prior,new_shape_gap_witness=contexts,model_executions=0,compiler_executions=0,unchanged_completed_models_or_shape_drivers_reexecuted=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(out/'FRESH_LOCAL_COMPLETE108.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.audit,a.output)
