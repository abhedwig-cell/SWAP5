"""Current77 bounded owner plus unchanged actual admitted RossFast evidence."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science79.verify import verify
from tests.nomacro_science79.current_scope import BASE,tree
from tests.nomacro_science70.evidence import archive,member
def preserve(output):
 r=verify(output)
 z,mf=archive('f300667d0a23d00339c7334c04dbec406893ec3a','integration/nomacro-science68/AUDIT/SCIENCE68_CODE_ADMISSION_RAW_V1.zip','051aaefe9bb121d6b05382ac33a35ea0d92722dfb23a7bd028c3dc433add1f1a')
 selection=json.loads(member(z,mf,'M_SOURCE_LATEST_SELECTION.json'));assert selection['actual_head']=='b49194b89db3aa47b4f3edae0baae900abfdba04'
 gates=[v for v in selection['runs'] if v['selected'] and v['name']=='F-CI96 F-ROSS12 postimage preservation']
 assert len(gates)==1 and gates[0]['status_before']=='completed' and gates[0]['conclusion_before']=='success'
 old,now=tree(BASE),tree('HEAD')
 for path,entry in old.items():
  if 'rossfast' in path.lower():assert now.get(path)==entry
 r.update(status='CURRENT79_BOUNDED_TEMPORAL_COLD_EVAPORATION_ENERGY_WITH_UNCHANGED_ACTUAL_ROSSFAST_EVIDENCE',source_scope=r.pop('scope'),original_FCI96_actual_source=selection['actual_head'],original_FCI96_terminal_workflow_id=gates[0]['id'],original_FCI96_terminal_conclusion='success',current_FROSS_numerical_selection='NOT_SELECTED_IMPACT',current_new_FROSS_physical_PASS=False)
 output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);preserve(p.parse_args().output)
