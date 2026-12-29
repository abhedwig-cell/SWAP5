"""Read exact admitted68 lookup evidence and new actual object/module bindings."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,subprocess
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_snow_crop68_numeric_A_custody import compare
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
OLD='c39268fd418374f920bf0f495e561c75bbf1fdf7'
WIN='SWKMEAN69_ORIGINAL_WINDOWS_B_JOINT_SNOW_LOWER_BOUNDARY_CROP_EVENT_NATIVE_CACHE_PUBLIC_AND_SOURCE_ROLES_RAW_V2'
OLDWIN='SWKMEAN68_ORIGINAL_WINDOWS_B_JOINT_SNOW_CROP_EVENT_NATIVE_CACHE_ROOT_PUBLIC_AND_SOURCE_ROLES_RAW_V2'
SCI='SWKMEAN68_QUALIFIED_FOUR_HOST_INDEPENDENT_SNOW_CROP_ROOT_EVENT_NATIVE_PUBLIC_NUMERIC_A_SOURCE_AND_PARENT_ROLES_RAW_V4'


def main():
    p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--windows-only',action='store_true');a=p.parse_args();assert not a.output.exists()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();rows=[];numeric=[]
    with ExitStack() as stack:
        current=GitArchiveSource(R,a.data);old=GitArchiveSource(R,OLD)
        win=Archive(current,WIN,stack);before=Archive(old,OLDWIN,stack);science=Archive(old,SCI,stack)
        original= science.get('actual-independent-reports/SWKMEAN68_INDEPENDENT_NUMERIC_A_AND_MODULE_BINDINGS_V1.json')
        assert H(original)=='43445b748a22414128d45b890a881652e89eb7534489a6d1aac00465ee3789fe'
        qualified=json.loads(original)
        assert qualified['unchanged_physical_interpolation_law'] and qualified['original_SOURCE_BUILD_and_object_bytes_relabelled'] is False
        assert qualified['new_numeric_queries']==0 and len(qualified['module_comparisons'])==16
        fixtures=json.loads(win.get('actual-event-inputs/INPUTS.json'));assert len(fixtures['cases'])==12
        for opt in ('O0','O2'):
            oldlinux=linux=None
            if not a.windows_only:
                oldlinux=Archive(old,'SWKMEAN68_UBUNTU_'+opt+'_ORIGINAL_EVENT_CACHE_C_ARTIFACT_V3',stack)
                linux=Archive(current,'SWKMEAN69_UBUNTU_'+opt+'_ORIGINAL_EVENT_CACHE_C_ARTIFACT_V3',stack)
            for i,item in enumerate(fixtures['cases']):
                kind='water' if item['kind']=='water' else 'cde'
                j=(0 if kind=='water' else 2)+(item['crop_type']-1)
                oldroot='actual-Windows-primary-builds/'+opt+'/c'+str(j)+'/bundle'
                newroot='actual-Windows-primary-builds/'+opt+'/c'+str(i)+'/bundle'
                row=compare(before,oldroot,win,newroot)
                assert any(v['host']=='Windows-'+opt and v['index']==j and v['actual_current_object_sha256']==row['actual_original_object_sha256'] for v in qualified['module_comparisons'])
                rows.append(dict(host='Windows-'+opt,index=i,bottom=item['bottom'],**row))
                if linux is not None:
                    key=kind+'-'+item['crop'];newkey=key+'-b'+str(item['bottom'])
                    row=compare(oldlinux,'builds/'+key+'/bundle',linux,'builds/'+newkey+'/bundle')
                    assert any(v['host']=='Ubuntu-'+opt and v['index']==j and v['actual_current_object_sha256']==row['actual_original_object_sha256'] for v in qualified['module_comparisons'])
                    rows.append(dict(host='Ubuntu-'+opt,index=i,bottom=item['bottom'],**row))
            if linux is not None:
                port=json.loads(linux.get('PORTABLE.json'));assert port['original_numeric_A_recovery']['toolchain_exact'] and port['inherited_original_numeric_A']['new_queries']==0
                raw=linux.get('retained-first-attempt/numeric-A/RESULT.json');q=json.loads(raw)
                assert H(raw)==port['inherited_original_numeric_A']['original_result_sha256'] and q['actual_source']==port['inherited_original_numeric_A']['actual_source']
                inherited=next(v for v in qualified['inherited_original_numeric_A'] if v['optimization']==opt)
                assert H(raw)==inherited['original_result_sha256'] and q['actual_source']==inherited['actual_original_numeric_source']
                assert q['source_or_HEAD_projected'] is False and q['primary_model_periods']==0 and sum(v['queries'] for v in q['tables'])==20100
                prep=linux.get('retained-first-attempt/original-provider/PREPARED.json');pq=json.loads(prep)
                assert H(prep)==port['actual_PREPARED_sha256']==q['actual_provider_sha256']
                for name,pin in q['objects'].items():assert H(linux.get('retained-first-attempt/numeric-A-build/'+name))==pin
                for name,pin in q['actual_module_files'].items():assert H(linux.get('retained-first-attempt/numeric-A-build/'+name))==pin
                for name,pin in pq['provider_files'].items():
                    if name.startswith('build/swap-selected/') and name.split('/')[-1] in ('MOD_Kavg_Szym.f90','headcalc.f90','MOD_MvG_functions.f90'):
                        assert H(linux.get('retained-first-attempt/original-provider/'+name))==pin
                assert q['compiler']['sha256']==next(v['compiler_sha256'] for v in rows if v['host']=='Ubuntu-'+opt)
                numeric.append(dict(optimization=opt,actual_original_numeric_source=q['actual_source'],original_result_sha256=H(raw),original_queries=20100,new_queries=0,new_compiler_executions=0,exact_original_objects_modules_provider_and_toolchain_retained=True))
    assert len(rows)==(24 if a.windows_only else 48)
    q=dict(status='EXACT_ADMITTED68_ORIGINAL_NUMERIC_A_AND_CURRENT_LOOKUP_MODULE_INPUT_COMPILER_OBJECT_CUSTODY_PASS',actual_observer=head,actual_data=a.data,actual_reader_sha256=H(Path(__file__).read_bytes()),scope='Windows24' if a.windows_only else 'WindowsUbuntu48',module_comparisons=rows,original_admitted68_report_sha256=H(original),original_admission_data=OLD,inherited_original_numeric_A=numeric,new_numeric_queries=0,compiler_executions=0,model_executions=0,unchanged_physical_interpolation_law=True,new_binding_guards_qualified_separately_by_current_B=True,object_byte_equivalence_claimed=False,old_original_roles_or_bytes_relabelled=False,canonical_admission=False)
    a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],len(rows),flush=True)


if __name__=='__main__':main()
