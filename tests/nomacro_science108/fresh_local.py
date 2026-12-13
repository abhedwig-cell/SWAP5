"""Independent local current public/34-node actual-byte read, no model replay."""
import argparse,json,pathlib,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science108.inspect import binding,public,rollback
from tests.nomacro_science71.git_bytes import git

def main(work,audit,out):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');result=dict(status='BEFORE_INDEPENDENT_LOCAL108_READ',actual_reader_source=actor,contexts={},model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def save():(out/'FRESH_LOCAL108.json').write_text(json.dumps(result,indent=2)+'\n')
 save()
 try:
  for opt in ['O0','O2']:
   read=lambda n:(work/n).read_bytes();build='science108-public-canopy-'+opt+'-v1';inputs=work/'science108-original-finite-canopy-input-cache-v1/case';b=binding(read,build,lambda n:(inputs/n).read_bytes());a=lambda n:(audit/n).read_bytes();p=public(a,'public-'+opt+'-v1');r=rollback(a,'rollback-'+opt+'-v1');result['contexts'][opt]=dict(actual_build_binding=b,current_public=p,current_actual_bundle_34node_rollback=r);save()
  assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');result.update(status='INDEPENDENT_LOCAL108_CURRENT_PUBLIC_FULL_ENERGY_OWN_NATIVE_COLD_LITERAL_PRESERVATION_AND_N34_PRIVATE_ROLLBACK_PASS');save();print(json.dumps(dict(status=result['status'],profiles=len(result['contexts']),public_prefixes=sum(q['current_public']['total_actual_energy_prefixes'] for q in result['contexts'].values()),private_callback_prefixes=sum(q['current_actual_bundle_34node_rollback']['actual_energy_prefixes'] for q in result['contexts'].values()))))
 except BaseException as e:result.update(status='INDEPENDENT_LOCAL108_ORIGINAL_READER_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION108.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=pathlib.Path,required=True);p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.work,a.audit,a.output)
