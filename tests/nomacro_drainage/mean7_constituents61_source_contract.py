"""Read exact current constituent emitters and retained admitted water60 bytes."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from experimental_project import load
from mean7_constituents61_native import inverse_macro,module_source,BASE_MACRO
from mean7_constituents61_chemical_state import parent as chemical_parent,metadata as chemical_metadata
from mean7_constituents61_age_state import parent as age_parent,metadata as age_metadata
from mean7_constituents61_age_numeric import parent as age_provider_parent
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
H=lambda b:hashlib.sha256(b).hexdigest()
PARENT='a7487e29266cdd93a50072e6e973a428eb6c5f59'


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference','new-record','new-output','parent-record','parent-output','report']:p.add_argument('--'+key,type=Path,required=True)
 for key in ['prior-record','prior-output']:p.add_argument('--'+key,type=Path)
 p.add_argument('--core-only',action='store_true')
 a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R);head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 current=json.loads(a.new_record.read_bytes());parent=json.loads(a.parent_record.read_bytes());prior=None if a.core_only else json.loads(a.prior_record.read_bytes());assert len(current['contexts'])==len(parent['contexts'])==6
 if prior is not None:assert len(prior['contexts'])==3
 assert current['status']=='SIX_CONSTITUENT61_SOURCE_INTERFACES_PASS_NOT_RUNTIME_QUALIFIED' and parent['source_only_mean2_parent']
 for v in [current,parent]+([] if prior is None else [prior]):
  assert v['compiler_executions']==v['model_executions']==0 and not v['blocked_calls']
  if v is not parent:assert not g('diff','--name-only',v['actual_source'],'HEAD','--','app','src','tools','reference')
 for name in ['mean7_table60.py','mean7_table60_native.py']:
  path='app/hybrid_water/'+name;assert g('cat-file','blob','HEAD:'+path)==g('cat-file','blob',PARENT+':'+path)
 original=(a.reference/'build/swap-selected/MOD_Kavg_Szym.f90').read_bytes();assert H(original)=='8fbde60630f9af3c49daaf0c07d1ff3c763c730e107e515d3c00ae5f70980a91';original_text=original.decode('cp1252').replace('\r\n','\n');contexts=[]
 for i,(new,old) in enumerate(zip(current['contexts'],parent['contexts'])):
  assert new['name']==old['name'];inputs=a.inputs/new['name'];project=load(inputs,original_output=True);root=a.new_output/('c'+str(i));baseline=a.parent_output/('c'+str(i));e=new['emission'];before=old['emission']
  assert set(e['generated'])==set(before['generated'])|{'MOD_Kavg_Szym.f90'}
  for name,pin in e['generated'].items():
   b=(root/name).read_bytes();assert H(b)==pin
   if name=='solute.f90' and chemical_metadata(project) is not None:
    assert chemical_parent(b.decode('cp1252'))==(baseline/name).read_text(encoding='cp1252')
   elif name=='solute.f90' and age_metadata(project) is not None:
    assert age_parent(b.decode('cp1252'))==(baseline/name).read_text(encoding='cp1252')
   elif name=='mod_b111_age_tracer_substep.f90' and age_metadata(project) is not None:
    assert age_provider_parent(b.decode('cp1252'))==(baseline/name).read_text(encoding='cp1252')
   elif name not in ['MOD_Kavg_Szym.f90','macropore.f90']:assert b==(baseline/name).read_bytes() and pin==before['generated'][name]
  source=(root/'MOD_Kavg_Szym.f90').read_text(encoding='cp1252');assert source==module_source(original,project)
  begin=source.index('\nsubroutine mean7_capture_inputs()');end=source.index('\nend module MOD_Kavg_Szym',begin);inverse=source[:begin]+source[end+1:]
  decl='\npublic :: mean7_capture_inputs,mean7_checkpoint,mean7_input_witness\ninteger(kind=8),allocatable,save :: mean7_input_bits(:)\n';assert inverse.count(decl)==1;inverse=inverse.replace(decl,'',1)
  assert inverse==original_text
  macro=inverse_macro((root/'macropore.f90').read_text(encoding='cp1252'),project);assert macro==(baseline/'macropore.f90').read_text(encoding='cp1252');kind='age' if project.age else 'cde';assert H(macro.encode('cp1252'))==BASE_MACRO[kind]
  assert set(before['unchanged_donor_objects'])-set(e['unchanged_donor_objects'])=={'MOD_Kavg_Szym.o'}
  assert e['unchanged_donor_objects']=={k:v for k,v in before['unchanged_donor_objects'].items() if k!='MOD_Kavg_Szym.o'}
  for key in ['donor_flags','donor_modules','ttutil_modules','ttutil_library']:assert e[key]==before[key]
  contexts.append(dict(name=new['name'],actual_source_emission=current['actual_source'],actual_mean2_parent_emission=parent['actual_source'],actual_original_numeric_module_LF_sha256=H(original_text.encode('cp1252')),whole_original_numeric_module_inverse_exact=True,whole_original_constituent_native_parent_inverse_exact=True,actual_native_parent_LF_sha256=BASE_MACRO[kind],read_only_CDE_stock_witness=chemical_metadata(project),bounded_AGE_numerical_cache=age_metadata(project),all_other_generated_sources_exact=True,all_actually_unpatched_provider_objects_modules_and_flags_exact=True,original_MOD_Kavg_object_explicitly_replaced_by_fresh_wrapped_original_module=True,original_provider_MOD_Kavg_object_sha256=before['unchanged_donor_objects']['MOD_Kavg_Szym.o'],source_only_report_does_not_claim_new_object_execution=True))
 inherited=[]
 if not a.core_only:
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,'634bcc90edcf2105726a8acd9729fe878a8fee44'),'SWKMEAN60_WINDOWS_FOUR_CONTEXT_NATIVE_PUBLIC_COLD_AND_ORIGINAL_PROBE_OBSERVER_RAW_V1',stack)
   for i,name in enumerate(['ordinary','log81']):
    row=prior['contexts'][i];assert row['name']==name;build='original-Windows-builds/'+('m60w0c0v3/bundle' if i==0 else 'm60w0restv1/c1/bundle');br=archive.get(build+'/BUILD.json');meta=json.loads(br);e=row['emission'];assert e['generated']==meta['identity']['donor_generated'] and e['donor_flags']==meta['identity']['donor_flags'] and e['unchanged_donor_objects']==meta['identity']['donor_objects']
    for file,pin in e['generated'].items():assert (a.prior_output/('c'+str(i))/file).read_bytes()==archive.get(build+'/'+file) and H(archive.get(build+'/'+file))==pin
    for key,folder in [('donor_objects','swap-obj'),('donor_modules','swap-obj'),('ttutil_modules','ttutil-obj')]:
     for file,pin in meta['identity'][key].items():assert H((a.reference/'build'/folder/file).read_bytes())==pin
    assert H((a.reference/'build/ttutil-obj/libttutil.a').read_bytes())==meta['identity']['ttutil_library']
    inherited.append(dict(name=name,actual_new_source_emission=prior['actual_source'],actual_admitted_data='634bcc90edcf2105726a8acd9729fe878a8fee44',actual_original_BUILD_sha256=H(br),complete_generated_source_and_provider_object_module_and_numerical_flag_bytes_exact=True,original_BUILD_not_rebound=True))
 q=dict(status='SIX_MEAN7_CONSTITUENT_SOURCE_NATIVE_INVERSES_AND_TWO_ACTUAL_WATER60_COMPLETE_GENERATED_PROVIDER_CONTRACTS_PASS',actual_candidate=head,actual_parent=PARENT,actual_current_source=current['actual_source'],actual_source_only_mean2_parent=parent['actual_source'],contexts=contexts,prior60_contexts=inherited,admitted_water60_decoder_and_native_generator_Git_blobs_unchanged=True,original_interpolation_and_reader_procedures_unchanged=True,A_decision='OLD_NUMERIC_A_AND_UNCHANGED_DECODER_DOMAIN_SOURCE_PROOF_BOUND_TO_ACTUAL_POSTIMAGE_REQUIRES_ACTUAL_COMPILER_PROVIDER_AND_NEW_B_C',new_CDE_AGE_native_flux_state_or_reaction_qualification_inherited=False,old_SOURCE_BUILD_or_HEAD_rebound=False,compiler_executions=0,model_executions=0,excluded_tillage9_model_selections=0,canonical_admission=False)
 if a.core_only:q.update(status='SIX_CONSTITUENT61_WHOLE_ORIGINAL_SOURCE_INVERSES_CURRENT_PROVIDER_PASS_NOT_PRIOR60_INHERITANCE',A_decision='CURRENT_FRESH_PROVIDER_INVERSE_PROOF_REQUIRES_SEPARATE_ACTUAL_A_B_C')
 a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],flush=True)


if __name__=='__main__':main()
