"""Independently read genuine HTTP ZIPs; never execute/extract their binaries."""
import argparse,copy,hashlib,io,json,pathlib,re,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check,git
from tests.nomacro_energy51 import reference,read_owned,read_application
from tests.nomacro_energy50.zip_tree import ZipTree
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2)+chr(10)).encode()
SCI='bce38ccbc1e49a6ef771f0fb1e7afea2981d3c60';RUN=48464456289;DATA='53e0f6b2f871a3cdbf2961ebefab2ea743e64009'
PINS={'windows-latest':'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','ubuntu-latest':'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
def same_science(fresh,original):
    a,b=copy.deepcopy(fresh),copy.deepcopy(original)
    assert a.pop('actual_reader_source')and b.pop('actual_reader_source')==SCI
    assert a==b,'Independent arithmetic differs from original producer witness'
def read(archive,api_path,artifact_id,output):
    scope=check();api=json.loads(api_path.read_bytes());run=api['run'];assert run['id']==RUN and run['head_sha']==SCI and run['status']=='completed'and run['conclusion']=='success'and run['event']=='push'and run['head_branch']=='codex/nomacro-energy51-original-b1-contract'
    jobs=api['jobs'];assert len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
    row=next(a for a in api['artifacts']if a['id']==artifact_id);assert not row['expired']and row['workflow_run']['id']==RUN and row['workflow_run']['head_sha']==SCI
    match=re.fullmatch(r'ENERGY51-(windows-latest|ubuntu-latest)-(O0|O2)',row['name']);assert match;platform,opt=match.groups();pin=PINS[platform]
    body=archive.read_bytes();assert len(body)==row['size_in_bytes']and 'sha256:'+H(body)==row['digest'];output.mkdir(exist_ok=False)
    with zipfile.ZipFile(io.BytesIO(body))as z:
        infos=z.infolist();assert len({i.filename for i in infos})==len(infos);inventory={}
        for info in infos:
            path=pathlib.PurePosixPath(info.filename);assert not path.is_absolute()and'..'not in path.parts and'\\'not in info.filename and':'not in info.filename
            if not info.is_dir():b=z.read(info.filename);inventory[info.filename]=dict(bytes=len(b),sha256=H(b))
        tree=ZipTree(z)
        load=lambda p:json.loads(z.read(p))
        top=load('RESULT.json');assert top['actual_source']==SCI and top['compiler_sha256']==pin and top['optimization']==opt and top['compile_link_executions']==13 and top['original_numerical_compiles']==top['original_periods_repeated']==top['excluded_pair_actual_selections']==0
        source=load('SOURCE.json');assert source['actual_source']==SCI and source['baseline']=='5476bb991ea392778a8204a0bfd1eeba378b5076'and not source['old_owner_HEAD_projected']
        snapshot=load('SOURCE_SNAPSHOT/MANIFEST.json');assert snapshot['actual_source']==SCI;omitted=[]
        for path,entry in snapshot['files'].items():
            canonical=git('cat-file','blob',SCI+':'+path);member='SOURCE_SNAPSHOT/'+path
            if member in inventory:b=z.read(member)
            else:
                # upload-artifact v4 excluded the hidden .github directory.
                # Recover only the exact workflow bytes bound by its original
                # producer hash, from the genuine SCI Git blob; never insert a
                # phantom HTTP ZIP member or rerun its scientific jobs.
                assert path=='.github/workflows/nomacro-energy51.yml'
                variants=[canonical,canonical.replace(b'\n',b'\r\n')];matches=[v for v in variants if H(v)==entry['sha256']and len(v)==entry['bytes']];assert len(matches)==1;b=matches[0]
                omitted.append(dict(path=path,original_actual_storage='SCI_GIT_WORKFLOW_BLOB_HTTP_MEMBER_OMITTED_BY_HIDDEN_PATH_DEFAULT',git_actor=SCI,bytes=len(b),sha256=H(b),original_HTTP_member_present=False))
            assert len(b)==entry['bytes']and H(b)==entry['sha256']and H(canonical)==entry['canonical_blob_sha256']and b.replace(b'\r\n',b'\n')==canonical
        selection=load('SOURCE_SNAPSHOT/tests/nomacro_energy51/SELECT_NATIVE51.json')
        for path,sha in selection['semantic_dependency_sha256'].items():assert H(git('cat-file','blob',SCI+':'+path))==sha
        for path in['src/process/mod_partial_phase_soil51.f90','app/soil_energy51/owner.f90','app/soil_energy51/codec.f90','app/soil_energy51/runtime.f90']:
            assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',SCI+':'+path)
        index=json.loads(git('cat-file','blob',DATA+':integration/nomacro-energy49/RETAINED/NATIVE_PRODUCTS_V1.json'));entry=next(v for v in index['product_views']if v['compiler_sha256']==pin and v['optimization']==opt);oldbody=git('cat-file','blob',DATA+':'+entry['path']);assert H(oldbody)==entry['sha256']
        with zipfile.ZipFile(io.BytesIO(oldbody))as old:
            assert old.testzip()is None;view=json.loads(old.read('PRODUCT_VIEW.json'));custody=load('retained/PRODUCT_CUSTODY.json');assert custody['original_view']==view and custody['index_entry']==entry and custody['actual_recovery_source']==SCI
            am=load('application-build/BUILD.json');original=am['original_BUILD'];assert original==json.loads(old.read('application/BUILD.json'))and am['actual_source']==SCI and am['compiler_sha256']==pin and am['optimization']==opt
            for folder in['physics/component','physics/owned','application-build']:
                bm=load(folder+'/BUILD.json');assert bm['actual_source']==SCI and bm['compiler_sha256']==pin and bm['optimization']==opt
                for name,sha in bm['objects'].items():assert H(z.read(folder+'/'+name))==sha
                for path,sha in bm['sources'].items():
                    canonical=git('cat-file','blob',SCI+':'+path);assert sha in[H(canonical),H(canonical.replace(b'\n',b'\r\n'))]
                for name,sha in bm['retained_interfaces'].items():
                    produced=bm.get('actual_produced_interfaces',{}).get(name)
                    assert H(z.read(folder+'/'+name))==(produced['sha256']if produced else sha)
                for name,v in bm.get('produced_interfaces',{}).items():assert H(z.read(folder+'/'+name))==v
                for name,v in bm.get('actual_produced_interfaces',{}).items():assert H(z.read(folder+'/'+name))==v['sha256']and v['actual_compilation_source']==SCI
                assert all(v['returncode']==0 for v in bm['invocations'])
            physics=load('physics/BUILD.json');assert physics['compiler_executions']==7 and am['compiler_executions']==6
            for name,record in physics['retained_products'].items():
                if 'original_application_member'in record:
                    oldname='application/'+record['original_application_member'];assert H(old.read(oldname))==record['sha256']==H(z.read('physics/shared/'+name))
                else:
                    original_name='words48.o'if name=='words48.o'else'observer43.o';oldname='support48/'+original_name;assert H(old.read(oldname))==record['sha256']==H(z.read('physics/shared/'+name))
                unit=record['unit'];assert git('cat-file','blob','HEAD:'+unit)==git('cat-file','blob',SCI+':'+unit)
            excluded={'runtime47.o','macropore.o','swap.o','swap_main.o','original_temperature47.o'}
            for name in set(original['objects'])-excluded:assert H(z.read('application-build/'+name))==view['files']['application/'+name]['sha256']==original['objects'][name]
            for name in['partial51.o','owner51.o','codec51.o','words48.o','observer.o']:assert z.read('application-build/'+name)==z.read('physics/owned/'+name)
            mapping={'mod_warm_bare_energy47':'mod_partial_drain_energy51','S5EW4701':'S5EW5101','ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1':'ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1'}
            for n in['seed','snow','route','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']:mapping[n+'47']=n+'51'
            reverse={v:k for k,v in mapping.items()}
            for oldname,c in am['prepared51']['caller_changes'].items():
                name=oldname.replace('original_temperature47','original_temperature51');actual=z.read('application-build/'+name);assert H(actual)==am['generated'][name]and actual==z.read('scenario/emitted/'+name);s=actual.decode()
                for a,b in reversed(c['anchored_edits']):assert s.count(b)==1;s=s.replace(b,a,1)
                inverse=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:reverse.get(m[0],m[0]),s).encode();assert inverse==old.read('application/'+oldname)and H(inverse)==c['original_sha256']
            inputs={n.removeprefix('scenario/case/'):v['sha256']for n,v in inventory.items()if n.startswith('scenario/case/')};assert inputs==am['input_inventory']==load('full/BINDING.json')['inputs']
            for name,sha in inputs.items():
                new=z.read('scenario/case/'+name);assert new==z.read('application-build/producer-case/'+name);before=old.read('application/producer-case/'+name)
                if name!='swap.swp':assert new==before
                else:
                    match=re.search(rb'(?m)^([ \t]*SNOWINCO[ \t]*=[ \t]*)[^!\r\n]+',before);expected=before[:match.start()]+match[1]+b'200.0 '+before[match.end():];assert new==expected
            for path,sha in am['runtime_sources'].items():
                canonical=git('cat-file','blob',SCI+':'+path);assert sha in[H(canonical),H(canonical.replace(b'\n',b'\r\n'))]
            exe='.exe'if platform=='windows-latest'else'';lib='.dll'if platform=='windows-latest'else'.so'
            assert H(z.read('application-build/energy51-donor'+exe))==am['donor_sha256']and H(z.read('application-build/day_kernel'+exe))==am['kernel_sha256']
            assert H(z.read('application-build/restart_publish'+lib))==am['restart_publisher']['library_sha256']
            owned_meta=load('physics/owned/BUILD.json');contract=z.read('SOURCE_SNAPSHOT/tests/nomacro_energy51/OWNED_STATE_PROSPECTIVE_V1.json');cb=load('owned/CONTEXT_BINDING.json');assert H(contract)==cb['contract_sha256']and cb['actual_executable_sha256']==owned_meta['executable_sha256']
            assert H(contract+bytes.fromhex(cb['actual_executable_sha256']))==cb['context_identity']
        # All original parent data are consumed through the read-only ZIP view.
        component=reference.read(tree/'component',output/'COMPONENT_INDEPENDENT.json');same_science(component,top['component'])
        owned=read_owned.read(tree/'owned',output/'OWNED_INDEPENDENT.json');same_science(owned,top['owner'])
        energy=read_application.read(tree/'application-build',tree/'full',tree/'cold',output/'FULL_INDEPENDENT.json');same_science(energy,top['actual_original_water_energy'])
        (output/'MEMBERS.json').write_bytes(ENC(inventory));(output/'OMITTED_HTTP_GIT_SOURCE.json').write_bytes(ENC(omitted))
    result=dict(status='ALL_ORIGINAL_HTTP_CRC_SOURCE_COMPILER_PRODUCTS_AND_FRESH_100_DIGIT_FULL_ENERGY_NATIVE_COLD_READ_PASS',artifact_id=artifact_id,artifact_name=row['name'],original_archive_bytes=len(body),original_archive_sha256=H(body),original_scientific_actor=SCI,original_run_id=RUN,actual_reader_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,all_members=len(inventory),all_original_members_crc_sha_read=True,accepted_original_compiler_products_data=DATA,all_original_source_snapshots_and_selected_dependencies_exact=True,all_90_original_application_objects_exact=True,all_new_objects_and_actual_interfaces_exact=True,all_original_caller_and_case_inverses_exact=True,producer_contract_identity_bound_to_actual_original_bytes=True,independent_arithmetic_equal_to_original_witness=True,independent_full_energy_summary={k:v for k,v in energy.items()if k not in['witness','phase_witness']},component_summary={k:v for k,v in component.items()if k not in['reports','phase_parents']},owned_summary={k:v for k,v in owned.items()if k!='reports'},downloaded_binaries_executed=False,bulk_extraction=False,compiler_executions=0,model_executions=0,old_original_periods_reexecuted=0,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    result['omitted_hidden_HTTP_workflow_recovered_only_from_actual_Git']=omitted
    (output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if k not in['independent_full_energy_summary','component_summary','owned_summary']});return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',type=pathlib.Path,required=True);p.add_argument('--api',type=pathlib.Path,required=True);p.add_argument('--artifact-id',type=int,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.archive,a.api,a.artifact_id,a.output)
