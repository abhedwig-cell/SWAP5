"""Current composed101 source owner with unchanged actual admitted RossFast evidence."""
import argparse,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science101.verify import verify
from tests.nomacro_science101.current_scope import BASE,tree
from tests.nomacro_science70.evidence import archive,member
def preserve(output):
 r=verify(output);z,mf=archive('f300667d0a23d00339c7334c04dbec406893ec3a','integration/nomacro-science68/AUDIT/SCIENCE68_CODE_ADMISSION_RAW_V1.zip','051aaefe9bb121d6b05382ac33a35ea0d92722dfb23a7bd028c3dc433add1f1a')
 selection=json.loads(member(z,mf,'M_SOURCE_LATEST_SELECTION.json'));assert selection['actual_head']=='b49194b89db3aa47b4f3edae0baae900abfdba04';gates=[x for x in selection['runs'] if x['selected'] and x['name']=='F-CI96 F-ROSS12 postimage preservation'];assert len(gates)==1 and gates[0]['status_before']=='completed' and gates[0]['conclusion_before']=='success'
 before,now=tree(BASE),tree('HEAD')
 for p,entry in before.items():
  if 'rossfast' in p.lower():assert now.get(p)==entry
 r.update(status='CURRENT101_ORIGINAL_FULL_CONSERVATIVE_WARM_ENERGY_NATIVE_CONTINUATION_SCOPED_RETRY_AND_UNCHANGED92_WITH_ACTUAL_ROSSFAST_EVIDENCE',source_scope=r.pop('scope'),original_FCI96_actual_source=selection['actual_head'],original_FCI96_terminal_workflow_id=gates[0]['id'],original_FCI96_terminal_conclusion='success',current_FROSS_numerical_selection='NOT_SELECTED_IMPACT',current_new_FROSS_physical_PASS=False)
 output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);preserve(p.parse_args().output)
