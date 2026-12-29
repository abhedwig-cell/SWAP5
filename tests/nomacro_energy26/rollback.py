"""Current B1 refusal audit, additionally preserving the complete new heat owner.

This composes an explicitly changed neutral fixture with literal E25 observer
machinery. It does not replay the closed E25 source owner at a new HEAD.
"""
import argparse,ast,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy25 import run as prior
from tests.nomacro_energy25.render_driver import render as old_driver
from app.soil_energy24.render_original import transform

def driver():
 body,parent=old_driver()
 pairs=[('only:observe_inventory24,inventory24,checkpoint_state24','only:observe_inventory24,inventory24,checkpoint_state24,snapshot_export26,configure_export_model26,EXPORT26_LIQUID',1),
 (" call heat_file('INITIAL_CANOPY_HEAT.bin',.false.)"," call configure_export_model26([0d0,80d0],18d0,EXPORT26_LIQUID,status)\n if(status/=0)error stop 'Explicit liquid export configuration refused'\n call heat_file('INITIAL_CANOPY_HEAT.bin',.false.)",1),
 ('  write(unit)a,b,t,inflow,vapor,seq;close(unit)','  write(unit)a,b,t,inflow,vapor,seq\n  call snapshot_export26(unit);close(unit)',1)]
 body,inverse=transform(body,pairs,'New explicit liquid-export heat-owner configuration and complete204-byte semantic owner appended to the actual post-B1 refusal before/after observations; original physical retry and private workspace observations literal.');inverse['parent_fixture']=parent
 return body,inverse

def method():
 source=(ROOT/'tests/nomacro_energy25/run.py').read_text();n=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='run');body=('\n'.join(source.splitlines()[n.lineno-1:n.end_lineno])+'\n').encode()
 pairs=[("('tests/nomacro_energy25/','integration/nomacro-energy25/')","('tests/nomacro_energy26/','integration/nomacro-energy26/','app/soil_energy26/')",1),
 ("row.split('\\t')[1]=='.github/workflows/nomacro-energy25.yml'","row.split('\\t')[1]=='.github/workflows/nomacro-energy26.yml'",1),
 ("meta['original_temperature_object_sha256']","meta['previous_energy_BUILD']['original_temperature_object_sha256']",1),
 ("bundle/'energy24_temperature.o'","bundle/'energy26_temperature.o'",1),
 ("'-Wl,--wrap=__mod_integral_MOD_integral',","'-Wl,--wrap=__mod_integral_MOD_integral','-Wl,--wrap=__mod_cropdevelopment_MOD_reset_crop','-Wl,--wrap=__mod_cropdevelopment_MOD_cropdevelopment',",1),
 ('ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1\\n0\\n15 12 10 8 7 9\\n15 8\\n0 80\\n18\\n','ENERGY26_FINITE_RUTTER_LIQUID_EXPORT_SIMPLE_CROP_V1\\n0\\n15 12 10 8 7 9\\n15 8\\n0 80\\n18\\nLIQUID_EXPORT\\n',1),
 ("SWAP5_ENERGY24='1'","SWAP5_ENERGY24='1',SWAP5_ENERGY26='1'",1),
 ('reused_actual_energy24_bundle_source=','actual_energy26_bundle_source=',1),
 ('workspace_source_overwrite_before_use_not_yet_admitted=True','closed_E25_workspace_ownership_reused_without_recompiling_original_B1=True,new_complete_export_owner_refusal_bytes=204',1)]
 body,inverse=transform(body,pairs,'New current-source rollback fixture composed over unchanged original B1 observer operations; named Energy26 forcing/binary and complete export owner. No old owner HEAD projection.')
 ns=dict(prior.__dict__);ns.update(BASE='ea434fb4c107e5c4c4556e8847ca5a7feaa212d2',render=driver);exec(body,ns);return ns['run'],body,inverse

def run(output,bundle,provider):
 output.mkdir(exist_ok=False);fn,body,inverse=method();(output/'METHOD.py').write_bytes(body);(output/'METHOD_INVERSE.json').write_text(json.dumps(inverse,indent=2)+'\n')
 reports={}
 for bottom in (1,2):
  directory=output/('bottom'+str(bottom));r=fn(directory,bundle,provider,bottom,None if bottom==1 else output/'bottom1')
  for label in ('refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership'):
   for mode in ('baseline','visible'):
    a=(directory/(label+'-'+mode)/'CANOPY_REFUSAL_BEFORE.bin').read_bytes();b=(directory/(label+'-'+mode)/'CANOPY_REFUSAL_AFTER.bin').read_bytes()
    assert len(a)==len(b)==248 and a==b
  reports[str(bottom)]=r
 result=dict(status='CURRENT_REAL_B1_REFUSAL_COMPLETE_EXPORT_OWNER_PRESERVATION_AND_EXACT_RETRY_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),bottoms=reports,complete_semantic_export_owner_refusal_bytes=204,strict_private_B1_workspace_restored=False,original_B1_compiles=0,original_model_periods_executed=0,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--provider-build',type=Path,required=True);a=p.parse_args();run(a.output.resolve(),a.bundle.resolve(),a.provider_build.resolve())
