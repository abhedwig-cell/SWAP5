"""Whole generated lookup custody with explicit immutable composition guards."""
from pathlib import Path
import hashlib,json
H=lambda b:hashlib.sha256(b).hexdigest()
def prove(archive,science,bundle,kind,opt,actual_source):
 before=(bundle/'BUILD.json').read_bytes();new=json.loads(before)['identity'];index=0 if kind=='water' else 6;root=f'actual-Windows-primary-builds/{opt}/c{index}/bundle/'
 oldbr=archive.get(root+'BUILD.json');old=json.loads(oldbr)['identity'];key='mean7_table60' if kind=='water' else 'mean7_constituents61';a=old[key];b=new[key]
 assert old['compiler_sha256']==new['compiler_sha256'] and old['donor_flags']==new['donor_flags'] and a['header']==b['header'] and a['input_sha256']==b['input_sha256']
 x=archive.get(root+'MOD_Kavg_Szym.f90');y=(bundle/'MOD_Kavg_Szym.f90').read_bytes();assert H(x)==old['donor_generated']['MOD_Kavg_Szym.f90'] and H(y)==new['donor_generated']['MOD_Kavg_Szym.f90']
 xx=x.decode('cp1252').replace('\r\n','\n');yy=y.decode('cp1252').replace('\r\n','\n');assert yy.count(b['input_binding'])==xx.count(a['input_binding'])>0
 inverse=yy.replace(b['input_binding'],a['input_binding']);guard=None
 if kind=='age':
  oldguard='if(swmacro/=0.or.swsolu/=1.or.swtill/=0.or.swkmean/=7.or.swkimpl/=0) &';guard=oldguard.replace('swsolu/=1','swsolu/=2');assert xx.count(oldguard)==inverse.count(guard)==1;inverse=inverse.replace(guard,oldguard,1)
 assert inverse==xx
 raw=science.get('actual-independent-reports/SWKMEAN69_INDEPENDENT_NUMERIC_A_AND_MODULE_BINDINGS_V1.json');qualified=json.loads(raw);oldobj=archive.get(root+'MOD_Kavg_Szym.o');newobj=(bundle/'MOD_Kavg_Szym.o').read_bytes()
 assert qualified['unchanged_physical_interpolation_law'] and qualified['new_numeric_queries']==0 and any(v['host']=='Windows-'+opt and v['index']==index and v['actual_current_object_sha256']==H(oldobj) for v in qualified['module_comparisons'])
 return dict(status='EXACT_ADMITTED69_AND_ACTUAL_IRRIGATION70_LOOKUP_SOURCE_OBJECT_CUSTODY_PASS',kind=kind,optimization=opt,actual_model_producer=actual_source,actual_BUILD_sha256=H(before),original_admission_data='c8bb584f234b3b9fa98cec550548a85080b98b34',original_qualified_numeric_report_sha256=H(raw),original_BUILD_sha256=H(oldbr),actual_original_source_sha256=H(x),actual_current_source_sha256=H(y),actual_original_object_sha256=H(oldobj),actual_current_object_sha256=H(newobj),original_input_matrix_sha256=a['input_sha256'],original_header=a['header'],compiler_sha256=old['compiler_sha256'],donor_flags=old['donor_flags'],whole_generated_module_equal_after_explicit_project_binding_and_optional_static_AGE_guard_inverse=True,explicit_AGE_composition_guard=guard,physical_interpolation_source_unchanged=True,object_byte_equivalence_claimed=False,new_numeric_queries=0,compiler_executions=0,model_executions=0,original_actors_relabelled=False,canonical_admission=False)
