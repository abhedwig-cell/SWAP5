"""Independent exact-source Windows hydraulic/native archive reader; no replay."""
from contextlib import ExitStack
from pathlib import Path
import argparse,ast,hashlib,json,math,re,subprocess,sys
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from original_tillage_hydraulic37_native_audit import native,crc64,PHYSICAL
R=Path(__file__).resolve().parents[2]
RAW_SOURCE='28ea1dee6ed89f2dbb95ff00ce9d5a639c03a9e6'
ORIGINAL_SOURCE='f962988ef0eb9d3385d9461341a16cb71e511134'
REFERENCE_SOURCE='7d19bdc3ae05863e79508e1cbc672c0dd6a6ad43'
NATIVE_SOURCE='89cac208f116b64ec26135f8cfd70c780eea75d9'
STEM='TILLAGE_HYDRAULIC37_WINDOWS_RAW_V1'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def inverse_diagnostic(raw,name):
    declaration=('   public :: '+name+'\r\n').encode();assert raw.count(declaration)==1
    pattern=('   subroutine '+name+r'[^\r]*\r\n.*?   end subroutine '+name+r'\r\n\r\n').encode()
    result,count=re.subn(pattern,b'',raw,flags=re.S);assert count==1
    return result.replace(declaration,b'',1)


def function_text(raw,name):
    nodes=[n for n in ast.parse(raw.decode()).body if isinstance(n,ast.FunctionDef) and n.name==name]
    assert len(nodes)==1;return ast.dump(nodes[0],include_attributes=False)


def independent_equations(stdout,model):
    lines=stdout.decode().splitlines()
    rows=lambda prefix:[list(map(float,line.split()[1:])) for line in lines if line.startswith(prefix+' ')]
    before,=rows('HYDRAULIC_BEFORE');updated,=rows('HYDRAULIC_AFTER');aliases,=rows('HYDRAULIC_ALIASES');water,=rows('HYDRAULIC_WATER_COMPOSITION')
    assert len(before)==14 and len(updated)==10 and aliases==[0,0]
    p=before[:10];rho,target,silt,clay=before[10:];q=p.copy();ratio=target/rho
    q[0]=p[0]*ratio;q[1]=p[1]*(2650-target)/(2650-rho)
    q[2]=p[2]*(q[1]/p[1])**3*ratio**(-3);q[3]=p[3]*ratio**(-3.97)
    if model==2:q[5]=1+(p[5]-1)*ratio**(-.97+1.28*silt/clay)
    q[6]=1-1/q[5]
    assert max(abs(a-b)/max(1,abs(b)) for a,b in zip(updated,q))<2e-14
    r,s,k,alpha,lam,n,m=q[:7];points=rows('HYDRAULIC_FUNCTION');assert len(points)==3
    for head,theta,capacity,conductivity,step,plus,minus,entry in points:
        assert entry==0 and head<-.01 and n>1 and 0<m<1
        v=abs(alpha*head);se=math.pow(1+math.pow(v,n),-m)
        expected_theta=r+(s-r)*se
        expected_cap=(s-r)*m*n*alpha*math.pow(v,n-1)*math.pow(1+math.pow(v,n),-1-m)
        expected_k=k*math.pow(se,lam)*math.pow(1-math.pow(1-math.pow(se,1/m),m),2)
        assert abs(theta-expected_theta)<2e-13 and abs(capacity-expected_cap)<2e-13
        assert abs(conductivity-expected_k)/max(1,abs(expected_k))<2e-13
        assert abs((plus-minus)/(2*step)-capacity)<max(1e-14,abs(capacity)*2e-8)
    assert abs(water[0]-water[1])<1e-12 and water[2]>=0 and water[3]<1e-12 and water[4]<=0
    assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in stdout
    return dict(model=model,density=target,independent_constitutive_points=3,weighted_water_residual=abs(water[0]-water[1]),cache_alias_residuals=aliases)


def audit():
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import original_tillage_hydraulic_reference as factory
    import original_tillage_hydraulic37_discovery as original_controller
    import original_tillage_hydraulic37_probe as reference_controller
    import original_tillage_hydraulic37_state_probe as native_controller
    original=git('show',ORIGINAL_SOURCE+':reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/original-tillage.f90')
    assert SHA(original)=='731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'
    physical=factory.reference(original);assert SHA(physical)==PHYSICAL
    # Exact inverse retains all earlier process expressions and namespaces.
    previous=factory.water.reference(original);observed=physical
    for old,new in reversed(factory.patches()):assert observed.count(new)==1;observed=observed.replace(new,old,1)
    assert observed==previous
    for name in ['original_tillage_checkpoint.py','original_tillage_initial_checkpoint.py','original_tillage_workspace_checkpoint.py','original_tillage_matching_reference.py','original_tillage_water_reference.py','original_tillage_coupled_checkpoint.py','original_tillage_hydraulic_reference.py']:
        path='app/hybrid_water/'+name;assert git('show','HEAD:'+path)==git('show',REFERENCE_SOURCE+':'+path)
        assert (R/path).read_bytes().replace(b'\r\n',b'\n')==git('show',REFERENCE_SOURCE+':'+path)
    records=[];natives=[]
    with ExitStack() as stack:
        z=Archive(GitArchiveSource(R,RAW_SOURCE),STEM,stack);assert z.record['sha256']=='0c4588e8847f26b52e9012bee5a109d39c024bc1fd1dc68dcc32c480ce1f98b7'
        prepared_raw=z.get('original-provider/PREPARED.json');assert SHA(prepared_raw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5';prepared=json.loads(prepared_raw)
        assert z.get('original-physical-source/tillage.f90')==original
        old=json.loads(z.get('observations/tillage-hydraulic37-original-windows-v1/RESULT.json'))
        assert old['actual_source']==ORIGINAL_SOURCE and old['physical_model_days']==old['dynamic_SWAP_calls']==0 and len(old['contexts'])==2
        new=json.loads(z.get('observations/tillage-hydraulic37-native-windows-v1/RESULT.json'))
        assert new['actual_source']==NATIVE_SOURCE and new['physical_model_days']==new['dynamic_SWAP_calls']==0 and len(new['contexts'])==12
        for opt in ['O0','O2']:
            base='builds/tillage-hydraulic37-original-'+opt+'-v1/'
            build=json.loads(z.get(base+'build/BUILD.json'));assert build['actual_source']==ORIGINAL_SOURCE
            module=z.get(base+'build/tillage.f90');assert inverse_diagnostic(module,'hybrid_tillage_hydraulic_cache_witness')==original
            assert module==original_controller.diagnostic(original)
            for command in build['commands']:assert command['returncode']==0 and not z.get(base+'build/'+command['stderr'])
            output=z.get(base+'build/'+build['commands'][-1]['stdout'])
            row,=[list(map(float,v.split()[1:])) for v in output.decode().splitlines() if v.startswith('TILLAGE_HYDRAULIC_WITNESS ')]
            assert row[0]>0 and row[1]>0 and row[2]!=row[3] and b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in output
            obs='observations/tillage-hydraulic37-composition-windows-'+opt+'-v2/'
            q=json.loads(z.get(obs+'RESULT.json'));assert q['actual_source']==REFERENCE_SOURCE and len(q['contexts'])==6
            assert q['physical_model_days']==q['dynamic_SWAP_calls']==0 and q['compiler_executions']==2 and q['link_executions']==1
            base='builds/tillage-hydraulic37-composition-'+opt+'-v2/'
            module=z.get(base+'build/tillage.f90');assert inverse_diagnostic(module,'hybrid_tillage_hydraulic_cache_witness')==factory.source(original)
            assert module==reference_controller.diagnostic(factory.source(original))
            build=json.loads(z.get(base+'build/BUILD.json'));assert build['actual_source']==REFERENCE_SOURCE and SHA(z.get(base+'build/hydraulic-reference.exe'))==build['executable_sha256']
            path='tests/nomacro_drainage/original_tillage_hydraulic37_probe.py'
            actual_git=git('show',REFERENCE_SOURCE+':'+path)
            captured=z.get('source/'+REFERENCE_SOURCE+'/'+path)
            # Windows git archive applies checkout EOL attributes. Preserve that
            # captured representation literally; compare the producer's actual
            # working-file digest separately to its genuine LF Git blob.
            assert captured in (actual_git,actual_git.replace(b'\n',b'\r\n'))
            assert SHA(actual_git)==q['controller_sha256']
            for command in build['commands']:
                assert command['returncode']==0 and not z.get(obs+command['stderr'])
                if command['kind']=='original_initialization':
                    model=int(command['command'][-1]);records.append(dict(optimization=opt,actual_source=REFERENCE_SOURCE,**independent_equations(z.get(obs+command['stdout']),model)))
                    folder=base+'density-'+command['command'][-2]+'-model-'+str(model)+'/'
                    for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(z.get(folder+name))==digest
            for name,digest in build['original_linked_objects'].items():assert digest==prepared['provider_files']['build/swap-obj/'+name]
            base='builds/tillage-hydraulic37-native-'+opt+'-v1/'
            module=z.get(base+'build/tillage.f90');assert inverse_diagnostic(module,'hybrid_tillage_hydraulic_native_setup')==factory.source(original)
            assert module==native_controller.setup_source(factory.source(original)) and z.get(base+'build/driver.f90')==native_controller.driver().encode()
            build=json.loads(z.get(base+'build/BUILD.json'));assert build['actual_source']==NATIVE_SOURCE and SHA(module)==build['generated_sha256'] and SHA(z.get(base+'build/coupled-state.exe'))==build['executable_sha256']
            assert len(build['commands'])==81
            for command in build['commands']:
                assert command['returncode']==0 and not z.get(base+'build/'+command['stderr'])
                if command['kind']=='compiler':assert all(flag in command['command'] for flag in ['-'+opt,'-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic'])
            for item in [v for v in new['contexts'] if v['optimization']==opt]:
                phase,model=item['phase'],item['model'];label=str(phase)+'-'+str(model);raw=z.get(base+'build/'+label+'.bin');parsed=native(raw,phase,model)
                assert SHA(raw)==item['native_sha256'] and raw==z.get(base+'build/'+label+'.bin.cold.bin')
                for role,digest in item['native_refusals'].items():
                    poison=z.get(base+'build/'+label+'-'+role+'.bin');assert SHA(poison)==digest and poison!=raw
                    matches=[c for c in build['commands'] if c['kind']=='native_negative' and c['command'][1:4]==[str(phase),str(model),'cold_reject'] and c['command'][-1].endswith(label+'-'+role+'.bin')]
                    assert len(matches)==1 and b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in z.get(base+'build/'+matches[0]['stdout'])
                assert item['restore_refusals']==8 and len(item['native_refusals'])==11 and item['all_owned_fields_overwritten_then_restored']
                parsed.update(optimization=opt,actual_source=NATIVE_SOURCE);natives.append(parsed)
            for name,digest in build['original_linked_objects'].items():assert digest==prepared['provider_files']['build/swap-obj/'+name]
            failed='builds/tillage-hydraulic37-composition-'+opt+'-v1/density-1000-model-1/swap.err'
            assert b'Option iRedist = 0 only allowed in combination with TEST option' in z.get(failed)
        for name in z.names:z.get(name)
    assert len(records)==len(natives)==12
    return dict(status='INDEPENDENT_WINDOWS_ORIGINAL_DEFECT_DENSITY_HYDRAULIC_WATER_AND_ALL_FIELD_NATIVE_COMPONENT_CUSTODY_PASS',raw_source=RAW_SOURCE,actual_original_source=ORIGINAL_SOURCE,actual_reference_source=REFERENCE_SOURCE,actual_native_source=NATIVE_SOURCE,physical_source_sha256=PHYSICAL,original_provider_sha256=SHA(prepared_raw),density_water_contexts=records,native_contexts=natives,fresh_cold_contexts=12,native_refusals=132,restore_refusals=96,original_defect_and_harness_failure_roles_preserved=True,active_management_or_field_trajectory_qualified=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit();a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(q['status'])
