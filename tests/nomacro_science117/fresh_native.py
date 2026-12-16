"""Independent original-HTTP bytes and exact native execution/energy reader."""
import argparse,io,json,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,blobs
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath,same
from tests.nomacro_science117.inspect import read_profile
from tests.nomacro_science117.relaxation import read as read_relaxation
R=Path(__file__).resolve().parents[2]

def inspect(read,head,host):
    q=json.loads(read('NATIVE117.json'))
    assert q['actual_source']==head and q['host']==host
    assert q['status']=='NATIVE117_CURRENT_HOST_O0_O2_FINITE_TISSUE_STOCK_MATERIAL_PORTS_OWNERSHIP_AND_TRANSIENT_ENERGY_PASS'
    assert q['actual_new_component_compiles']==2 and q['actual_neutral_caller_compiles']==4
    assert q['actual_links']==q['actual_physical_caller_processes']==4
    assert q['original_physics_compiles']==q['original_model_periods_reexecuted']==q['excluded_pair_actual_selections']==0
    assert not q['application_native_publication_qualified'] and not q['whole_crop_or_frost_or_historical_equivalence_qualified']
    pin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['native112_'+host.lower()]
    prepared=q['reused_input_binding'];assert same(prepared['retained'],pin) and prepared['actual_source']==head and prepared['host']==host
    oldbody=Archive(pin).read('original-http/'+str(pin['original_artifact_id'])+'.zip')
    assert H(oldbody)==pin['original_HTTP_sha256'];old=zipfile.ZipFile(io.BytesIO(oldbody));assert old.testzip() is None
    for key,row in prepared['materialized'].items():
        b=old.read(row['original_HTTP_member']);assert len(b)==row['bytes'] and H(b)==row['sha256'] and same(row['retained'],pin)
        opt,name=key.split('/');assert row['original_HTTP_member']==opt+'/build/selected/'+name
        meta=json.loads(old.read(opt+'/build/selected/BUILD.json'))
        assert meta['compiler_sha256']==prepared['compiler']['sha256'] and meta['reused_objects_and_modules'][name]==H(b)
        source='src/process/mod_dry_canopy_energy19.f90'
        assert git('cat-file','blob',meta['actual_source']+':'+source)==git('cat-file','blob',head+':'+source)
    assert len(prepared['materialized'])==4
    raw='work/science117-local-finite-tissue-raw-v1';directory=LogicalPath(read,raw)
    observed_main=json.loads(read(raw+'/INDEPENDENT117_CURRENT.json'))
    observed_relax=json.loads(read(raw+'/INDEPENDENT_RELAXATION117.json'))
    fixture=H(git('cat-file','blob',head+':tests/nomacro_science117/PHYSICAL_FIXTURE.json').replace(b'\r\n',b'\n'))
    relaxation_fixture=H(git('cat-file','blob',head+':tests/nomacro_science117/RELAXATION_FIXTURE.json').replace(b'\r\n',b'\n'))
    contexts={};bound=0
    def artifact_path(path):
        normalized=path.replace('\\','/')
        for marker in ['science117-finite-tissue-','science117-relaxation-']:
            if '/'+marker in normalized:return 'work/'+marker+normalized.split('/'+marker,1)[1]
        raise AssertionError('Unknown generated product path')
    def input_bytes(path):
        normalized=path.replace('\\','/');marker='/science117-retained-canopy-types-v1/'
        if marker in normalized:
            key=normalized.split(marker,1)[1];r=prepared['materialized'][key]
            return old.read(r['original_HTTP_member'])
        return read(artifact_path(path))
    for opt in ['O0','O2']:
        main=json.loads(read(raw+'/EXECUTION_'+opt+'117.json'))
        relax=json.loads(read(raw+'/RELAXATION_EXECUTION_'+opt+'117.json'))
        assert main['actual_source']==relax['actual_source']==relax['actual_component_producer']==head
        assert main['opt']==relax['opt']==opt and main['fixture_sha256']==fixture and relax['fixture_sha256']==relaxation_fixture
        assert same(main['retained_input_binding'],prepared) and same(main['compiler'],prepared['compiler']) and same(relax['compiler'],main['compiler'])
        assert main['status']=='ACTUAL_NEW_FINITE_TISSUE117_COMPONENT_AND_AFFECTED_PHYSICAL_CALLER_RETURNED'
        assert relax['status']=='ACTUAL_REUSED117_COMPONENT_THERMAL_RELAXATION_CALLER_RETURNED'
        assert main['new_units_compiled']==2 and main['legacy_or_unchanged_physics_units_compiled']==0
        assert relax['neutral_units_compiled']==1 and not relax['physical_component_recompiled'] and not relax['legacy_physics_recompiled']
        for eventset in [main['events'],relax['events']]:
            assert len(eventset)==3 and all(e['returncode']==0 and e['pid']>0 for e in eventset)
            assert '-c' in eventset[0]['argv'] and '-c' not in eventset[1]['argv'] and len(eventset[2]['argv'])==1
        flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic']
        assert main['events'][0]['argv'][1:1+len(flags)]==relax['events'][0]['argv'][1:1+len(flags)]==flags
        assert same(main['events'][0],relax['actual_component_generation_event'])
        assert main['actual_executable_sha256']==relax['actual_component_original_trial_executable_sha256']==H(read(artifact_path(main['events'][2]['argv'][0])))
        assert relax['actual_executable_sha256']==H(read(artifact_path(relax['events'][2]['argv'][0])))
        for path,sha in main['unchanged_inputs_sha256'].items():assert H(input_bytes(path))==sha;bound+=1
        for rows in [relax['prelink_reused_object_module_sha256'],relax['events'][1]['actual_link_input_sha256']]:
            for path,sha in rows.items():assert H(input_bytes(path))==sha;bound+=1
        for path,sha in main['source_sha256'].items():
            b=git('cat-file','blob',head+':'+path);lf=b.replace(b'\r\n',b'\n');assert sha in [H(b),H(lf),H(lf.replace(b'\n',b'\r\n'))]
            assert git('cat-file','blob','HEAD:'+path)==b
        b=git('cat-file','blob',head+':tests/nomacro_science117/relaxation.f90');lf=b.replace(b'\r\n',b'\n')
        assert relax['source_sha256'] in [H(b),H(lf),H(lf.replace(b'\n',b'\r\n'))]
        mainbook=read_profile(directory,opt,fixture);relaxbook=read_relaxation(directory,opt)
        assert same(mainbook,observed_main['profiles'][opt]) and same(relaxbook,observed_relax['profiles'][opt])
        assert same(mainbook,q['contexts']['main']['profiles'][opt]) and same(relaxbook,q['contexts']['relaxation']['profiles'][opt])
        contexts[opt]=dict(main=mainbook,relaxation=relaxbook)
    accepted=sum(x['main']['positive_scenarios'] for x in contexts.values())
    refused=sum(x['main']['refused_scenarios'] for x in contexts.values())
    prefixes=sum(x['main']['thermal_prefixes']+x['relaxation']['thermal_prefixes'] for x in contexts.values())
    assert q['positive_scenarios']==accepted==20 and q['refused_scenarios']==refused==52 and q['total_thermal_prefixes']==prefixes==256
    return dict(status='INDEPENDENT_ORIGINAL_NATIVE117_OBJECTS_OWNERSHIP_MATERIAL_STOCK_PORTS_FIRST_LAW_AND_RELAXATION_PASS',
                actual_native_source=head,host=host,contexts=contexts,actual_reused_files_bound=4,actual_link_and_input_bindings=bound,
                positive_scenarios=accepted,refused_scenarios=refused,thermal_prefixes=prefixes,
                compiler_executions=0,model_executions=0,application_native_publication_qualified=False,
                whole_crop_or_frost_or_historical_equivalence_qualified=False)

def run(http,output):
    assert not git('status','--porcelain') and not output.exists()
    custody=json.loads((http/'ORIGINAL_HTTP_CUSTODY117.json').read_bytes());assert custody['actual_conclusion']=='success'
    q=dict(status='BEFORE_INDEPENDENT_ORIGINAL_NATIVE117_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_custody=custody,hosts={})
    for row in custody['original_HTTPs']:
        body=(http/(str(row['artifact'])+'.zip')).read_bytes();assert len(body)==row['bytes'] and H(body)==row['sha256']
        z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
        index=json.loads((http/(str(row['artifact'])+'-MEMBERS.json')).read_bytes())
        assert set(index)=={n for n in z.namelist() if not n.endswith('/')}
        for n,r in index.items():b=z.read(n);assert len(b)==r['bytes'] and H(b)==r['sha256']
        host='Windows' if 'windows' in row['name'] else 'Ubuntu';assert host not in q['hosts']
        q['hosts'][host]=inspect(z.read,custody['actual_source'],host);print('Read original native117 '+host,flush=True)
    assert set(q['hosts'])=={'Windows','Ubuntu'}
    q.update(status='INDEPENDENT_ORIGINAL_NATIVE117_FOUR_PROFILES_FINITE_TISSUE_ENERGY_AND_REFINEMENT_PASS',
             actual_positive_scenarios=sum(x['positive_scenarios'] for x in q['hosts'].values()),
             actual_refused_scenarios=sum(x['refused_scenarios'] for x in q['hosts'].values()),
             actual_thermal_prefixes=sum(x['thermal_prefixes'] for x in q['hosts'].values()),
             model_executions=0,compiler_executions=0,application_native_publication_qualified=False,
             whole_crop_or_frost_or_historical_equivalence_qualified=False)
    output.write_text(json.dumps(q,indent=2)+'\n');print(q['status']);return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.http_directory,a.output)
