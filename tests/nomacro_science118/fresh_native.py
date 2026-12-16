"""Read exact original native118 HTTP artifacts and recompute actual state/heat."""
import argparse,io,json,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import same
from tests.nomacro_science118.inspect import read_profile

def inspect(read,head,host):
    q=json.loads(read('NATIVE118.json'));assert q['actual_source']==head and q['host']==host
    assert q['status']=='NATIVE118_CURRENT_HOST_O0_O2_PRIVATE_STATE_ATOMIC_REFUSAL_EXACT_COLD_AND_SENSIBLE_ENERGY_PASS'
    assert q['actual_new_state_unit_compiles']==q['actual_neutral_caller_unit_compiles']==q['actual_links']==2 and q['actual_physical_caller_processes']==42
    assert q['original_physics_compiles']==q['original_model_periods_reexecuted']==q['excluded_pair_actual_selections']==0
    assert not q['application_native_publication_qualified'] and not q['whole_SWAP_energy_qualified'] and q['original_pre_fix_source_preserved_unqualified']
    prepared=q['reused_input_binding'];assert prepared['actual_source']==head and prepared['host']==host and len(prepared['materialized'])==8
    archives={};zips={};inputs={}
    for key,row in prepared['materialized'].items():
        pin=row['pin'];token=(pin['data'],pin.get('path',pin.get('manifest_path')))
        if token not in archives:archives[token]=Archive(pin)
        zkey=token+(row['archive_logical'],)
        if zkey not in zips:
            b=archives[token].read(row['archive_logical']);assert H(b)==row['original_HTTP_sha256']
            zips[zkey]=zipfile.ZipFile(io.BytesIO(b));assert zips[zkey].testzip() is None
        b=zips[zkey].read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256'];inputs[key]=b
        source='src/process/'+('mod_finite_canopy_tissue117.f90' if 'finite_canopy' in key else 'mod_dry_canopy_energy19.f90')
        assert git('cat-file','blob',row['actual_source']+':'+source)==git('cat-file','blob','HEAD:'+source)
        opt,name=key.split('/')
        if 'finite_canopy' in name:
            raw='work/science117-local-finite-tissue-raw-v1'
            original=json.loads(zips[zkey].read(raw+'/EXECUTION_'+opt+'117.json'))
            relax=json.loads(zips[zkey].read(raw+'/RELAXATION_EXECUTION_'+opt+'117.json'))
            assert original['actual_source']==row['actual_source'] and original['compiler']['sha256']==prepared['compiler']['sha256']
            assert same(row['generation_event'],original['events'][0]) and same(row['generation_event'],relax['actual_component_generation_event'])
            expected=[sha for path,sha in relax['prelink_reused_object_module_sha256'].items() if path.replace('\\','/').endswith('/science117-finite-tissue-'+opt+'-v1/'+name)]
            assert expected==[H(b)]
        else:
            meta=json.loads(zips[zkey].read(opt+'/build/selected/BUILD.json'))
            assert meta['compiler_sha256']==prepared['compiler']['sha256'] and meta['reused_objects_and_modules'][name]==H(b)
    def product(path):
        normalized=path.replace('\\','/');marker='/science118-state-';assert marker in normalized
        return 'work/science118-state-'+normalized.split(marker,1)[1]
    def input_body(path):
        normalized=path.replace('\\','/');marker='/science118-retained-tissue117-inputs-v1/'
        return inputs[normalized.split(marker,1)[1]] if marker in normalized else read(product(path))
    raw='work/science118-local-private-state-fixed-raw-v1';observed=json.loads(read(raw+'/INDEPENDENT118.json'));profiles={};bound=0
    for opt in ['O0','O2']:
        execution=json.loads(read(raw+'/EXECUTION_'+opt+'118.json'))
        assert execution['actual_source']==head and execution['opt']==opt and same(execution['retained_input_binding'],prepared)
        assert same(execution['compiler'],prepared['compiler']) and execution['status']=='ACTUAL_NEW_STATE118_PRIVATE_TRIAL_COMMIT_COLD_AND_CORRUPTION_CALLERS_RETURNED'
        assert len(execution['events'])==23 and all(e['returncode']==0 and e['pid']>0 for e in execution['events'])
        assert execution['actual_physical_caller_processes']==21 and execution['actual_directed_cold_inputs']==18 and execution['original_physics_compiles']==0
        flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic']
        assert execution['events'][0]['argv'][1:1+len(flags)]==execution['events'][1]['argv'][1:1+len(flags)]==flags
        assert '-c' in execution['events'][0]['argv'] and '-c' not in execution['events'][1]['argv']
        assert H(read(product(execution['events'][2]['argv'][0])))==execution['actual_executable_sha256']
        for path,sha in {**execution['unchanged_inputs_sha256'],**execution['events'][1]['actual_link_input_sha256']}.items():assert H(input_body(path))==sha;bound+=1
        for path,sha in execution['source_sha256'].items():
            b=git('cat-file','blob',head+':'+path);lf=b.replace(b'\r\n',b'\n');assert sha in [H(b),H(lf),H(lf.replace(b'\n',b'\r\n'))] and b==git('cat-file','blob','HEAD:'+path)
        fixture=git('cat-file','blob',head+':tests/nomacro_science118/STATE_FIXTURE.json').replace(b'\r\n',b'\n');assert H(fixture)==execution['fixture_sha256']
        fresh=read_profile(read,raw+'/'+opt);assert same(fresh,observed['profiles'][opt]) and same(fresh,q['contexts']['profiles'][opt]);profiles[opt]=fresh
        assert H(read(raw+'/'+opt+'/warm/STATE_ACCEPTED.bin'))==execution['actual_warm_checkpoint_sha256']
        assert len(execution['cold_fixtures'])==18
        for row in execution['cold_fixtures']:
            b=read(raw+'/'+opt+'/'+row['name']+'/INPUT.bin');assert len(b)==row['bytes'] and H(b)==row['sha256']
            assert row['expected_restore_status']==fresh['directed_cold_inputs'][row['name']]['status'] and row['origin_sha256']==execution['actual_warm_checkpoint_sha256']
    counts={k:sum(p[k] for p in profiles.values()) for k in ['positive_trials','refused_trials','accepted_commits','refused_commits','directed_cold_refusals','directed_cold_accepted','thermal_prefixes']}
    assert all(q[k]==v for k,v in counts.items())
    return dict(status='INDEPENDENT_ORIGINAL_NATIVE118_EXACT_INPUTS_STATE_ATOMIC_REFUSAL_COLD_INTEGRITY_AND_SENSIBLE_ENERGY_PASS',
                actual_native_source=head,host=host,profiles=profiles,**counts,actual_reused_files_bound=len(inputs),actual_link_and_input_bindings=bound,
                compiler_executions=0,model_executions=0,application_native_publication_qualified=False,whole_SWAP_energy_qualified=False)

def run(http,output):
    assert not git('status','--porcelain') and not output.exists()
    custody=json.loads((http/'ORIGINAL_HTTP_CUSTODY118.json').read_bytes());assert custody['actual_conclusion']=='success'
    q=dict(status='BEFORE_INDEPENDENT_ORIGINAL_NATIVE118_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_custody=custody,hosts={})
    for row in custody['original_HTTPs']:
        b=(http/(str(row['artifact'])+'.zip')).read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256']
        z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
        index=json.loads((http/(str(row['artifact'])+'-MEMBERS.json')).read_bytes());assert set(index)=={n for n in z.namelist() if not n.endswith('/')}
        for n,r in index.items():body=z.read(n);assert len(body)==r['bytes'] and H(body)==r['sha256']
        host='Windows' if 'windows' in row['name'] else 'Ubuntu';assert host not in q['hosts']
        q['hosts'][host]=inspect(z.read,custody['actual_source'],host);print('Read original native118 '+host,flush=True)
    assert set(q['hosts'])=={'Windows','Ubuntu'}
    totals={k:sum(p[k] for p in q['hosts'].values()) for k in ['positive_trials','refused_trials','accepted_commits','refused_commits','directed_cold_refusals','directed_cold_accepted','thermal_prefixes']}
    q.update(status='INDEPENDENT_ORIGINAL_NATIVE118_FOUR_PROFILES_PRIVATE_STATE_EXACT_COLD_AND_SENSIBLE_ENERGY_PASS',**totals,
             model_executions=0,compiler_executions=0,application_native_publication_qualified=False,whole_SWAP_energy_qualified=False)
    output.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n');print(q['status']);return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.http_directory,a.output)
