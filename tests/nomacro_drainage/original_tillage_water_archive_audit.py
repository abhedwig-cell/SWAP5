"""Independent actual-source/raw/store-ledger audit; no model or compiler runs."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
P='integration/f-ci/nomacro-complete01/'
PRODUCER='3c58e25f71bb85bead8045225e7fd27740268e69'
RAW_SOURCE='f127970fc18f07872e0e92cd6071aed6be50435f' # Original immutable archive-containing commit, not a projected current owner.
STEM='TILLAGE_COUPLED36_COMPONENT_DISCOVERY_WINDOWS_RAW_V1'


def physical_inverse(raw):
    declaration=b'   public :: hybrid_tillage_pond_preservation_witness\r\n'
    assert raw.count(declaration)==1
    pattern=br'   subroutine hybrid_tillage_pond_preservation_witness(?:\(mode\))?\r\n.*?   end subroutine hybrid_tillage_pond_preservation_witness\r\n\r\n'
    raw,count=re.subn(pattern,b'',raw,flags=re.S)
    assert count==1
    return raw.replace(declaration,b'',1)


def audit(provider):
    prepared_raw=(provider/'PREPARED.json').read_bytes()
    assert SHA(prepared_raw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
    prepared=json.loads(prepared_raw)
    raw_source=git('rev-parse',RAW_SOURCE).decode().strip()
    original=git('show',PRODUCER+':reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/original-tillage.f90')
    corrected=git('show',PRODUCER+':reference/swap-4.3.1/patches/NOMACRO-TILLAGE-WATER-01/reference-tillage.f90')
    assert SHA(original)=='731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'
    assert SHA(corrected)=='6b0a303eecf1581b7a8c5e9aa68e338949966f314a75bf7dcb796acecd1bda91'
    contexts=[]
    with ExitStack() as stack:
        z=Archive(GitArchiveSource(R,raw_source),STEM,stack)
        assert z.record['sha256']=='3f3cac9fb5faa38c2959e255fff124ce49df3bbd154a33d4c02032904d7532b2'
        for variant in ['original','water-reference']:
            observed=json.loads(z.get('observations/tillage-coupled36-'+variant+'-v3/RESULT.json'))
            assert observed['actual_source']==PRODUCER and observed['variant']==variant
            assert observed['physical_model_days']==observed['dynamic_SWAP_calls']==0
            assert observed['original_initialization_calls']==2 and observed['compiler_executions']==4 and observed['link_executions']==2
            controller=z.get('controllers/'+PRODUCER+'.py')
            assert controller==git('show',PRODUCER+':tests/nomacro_drainage/original_tillage_coupled36_discovery.py')
            assert SHA(controller)==observed['controller_sha256']
            assert observed['compiler_sha256']==prepared['toolchain']['gfortran']['sha256']
            for opt in ['O0','O2']:
                root='builds/tillage-coupled36-'+variant+'-'+opt+'-v3/'
                module=z.get(root+'build/tillage.f90')
                physical=physical_inverse(module)
                assert physical==(original if variant=='original' else corrected)
                assert SHA(module)==observed['diagnostic_source_sha256']
                build=json.loads(z.get(root+'build/BUILD.json'))
                assert build['actual_source']==PRODUCER and SHA(z.get(root+'build/original-component.exe'))==build['executable_sha256']
                for name,digest in build['original_linked_objects'].items():
                    assert digest==prepared['provider_files']['build/swap-obj/'+name]
                commands=build['commands']
                assert [v['kind'] for v in commands]==['compiler','compiler','link','original_initialization']
                for command in commands:
                    assert command['returncode']==0
                    z.get(root+'build/'+command['stdout']);assert not z.get(root+'build/'+command['stderr'])
                for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():
                    assert SHA(z.get(root+'original-input-initialization/'+name))==digest==observed['authentic_inputs'][name]
                output=z.get(root+'build/'+commands[-1]['stdout'])
                assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in output
                rows=[v.split() for v in output.decode().splitlines() if v.startswith('TILLAGE_POND_WITNESS')]
                assert len(rows)==3
                for row in rows:
                    role=int(row[1]);pond0,pond1,stock0,stock1,head_error,bounds=map(float,row[2:])
                    recorded=[v for v in observed['contexts'] if v['optimization']==opt and v['role']==role]
                    assert len(recorded)==1;v=recorded[0]
                    assert [v[k] for k in ['pond_before','pond_after','weighted_total_water_before','weighted_total_water_after','constitutive_water_residual','hydraulic_bounds_excess']]==[pond0,pond1,stock0,stock1,head_error,bounds]
                    assert v['positive_field_or_management_qualification'] is False
                    if variant=='original':
                        assert pond0==1 and pond1<=0 and stock1<stock0
                        if role==1:assert pond1==0 and stock0-stock1==1
                        else:assert pond1<0
                    else:
                        assert stock0==stock1 and pond0==1 and pond1>=1 and bounds<=0 and head_error<1e-12
                        if role==1:assert pond1==1
                        if role==3:assert pond1>1
                    contexts.append(dict(variant=variant,optimization=opt,role=role,actual_source=PRODUCER,water_stock_before=stock0,water_stock_after=stock1,pond_after=pond1))
        first=json.loads(z.get('observations/tillage-coupled36-original-discovery-v1/RESULT.json'))
        assert first['actual_source']=='4d3e24bcd9a81c5446a6583135532b38125ec54b'
        stderr=z.get('builds/tillage-coupled36-discovery-O0-v1/build/command-3.stderr')
        assert b'ERROR STOP unsaturated witness required' in stderr
        assert physical_inverse(z.get('builds/tillage-coupled36-discovery-O0-v1/build/tillage.f90'))==original
        for name in z.names:z.get(name)
    return dict(status='ACTUAL_ORIGINAL_FAILURE_AND_CORRECTED_WATER_REFERENCE_WINDOWS_COMPONENT_SOURCE_RAW_INPUT_SDK_LEDGER_INDEPENDENT_PASS',actual_archive_source=raw_source,actual_component_producer=PRODUCER,contexts=contexts,first_observer_precondition_failure_retained=True,original_failure_roles_relabelled=False,model_or_compiler_executions=0,field_or_management_scientific_qualification=False,active_SWTILL_admitted=False)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=audit(a.provider)
    with a.output.open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(result['status'])
