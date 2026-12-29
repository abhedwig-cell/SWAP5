"""Current native118 state/cold proof over exact original117/19 products."""
import argparse,io,json,os,re,shutil,traceback,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,blobs,RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science118.run import run as physical
from tests.nomacro_science118.inspect import inspect as independent
R=Path(__file__).resolve().parents[2]

def scope():
    actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    s=json.loads((R/'tests/nomacro_science118/SELECT_NATIVE118.json').read_bytes())
    if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
    parents=[r.split()[1] for r in git('cat-file','commit',actor).decode().splitlines() if r.startswith('parent ')]
    assert parents==[s['qualified_parent']]
    assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science118/SELECT_NATIVE118.json']
    changed=git('diff','--name-only',s['baseline'],actor).decode().splitlines()
    assert all(p.startswith(('tests/nomacro_science118/','integration/nomacro-science118/')) or p in ['src/process/mod_finite_tissue_state118.f90','.github/workflows/nomacro-science118.yml'] for p in changed)
    def tree(ref):return {p:v for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
    old,now=tree(s['baseline']),tree(actor);assert all(now.get(p)==v for p,v in old.items())
    for path,b in blobs(actor,sorted(s['source_sha256'])).items():assert H(b)==s['source_sha256'][path] and (R/path).read_bytes().replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n')
    a=RetainedArchive(s['local118']);q=a.manifest['actual_independent_read']
    assert q['positive_trials']==30 and q['refused_trials']==22 and q['accepted_commits']==28 and q['refused_commits']==14 and q['thermal_prefixes']==16
    original=RetainedArchive(a.manifest['original_pre_fix_custody']);assert not original.manifest['new118_state_qualified'] and not original.manifest['canonical_admitted']
    return actor,s

def prepare_native(cache):
    host='Windows' if os.name=='nt' else 'Ubuntu'
    pin=json.loads(git('show','60fdc070bc6d5b2c6f1060fbaeeb3ede765539b3:integration/nomacro-science117/CURRENT_CUSTODY_V1.json'))['native117']
    a=RetainedArchive(pin);custody=a.manifest['independent_native_read']['original_custody']
    picked=[r for r in custody['original_HTTPs'] if ('windows' in r['name'])==(host=='Windows')];assert len(picked)==1
    row=picked[0];logical='original-http/'+str(row['artifact'])+'.zip';body=a.read(logical);assert H(body)==row['sha256']
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    prior=json.loads(z.read('NATIVE117.json'));assert prior['host']==host and prior['actual_source']==custody['actual_source']
    old_prepared=prior['reused_input_binding'];oldpin=old_prepared['retained'];oldbody=Archive(oldpin).read('original-http/'+str(oldpin['original_artifact_id'])+'.zip')
    assert H(oldbody)==oldpin['original_HTTP_sha256'];oldzip=zipfile.ZipFile(io.BytesIO(oldbody));assert oldzip.testzip() is None
    fc=Path(shutil.which('gfortran')).resolve();compiler=H(fc.read_bytes());assert compiler==old_prepared['compiler']['sha256']
    material={};seen=set()
    def source_equal(ref,path):
        assert re.fullmatch('[0-9a-f]{40}',ref)
        if os.environ.get('GITHUB_ACTIONS')=='true' and ref not in seen:git('fetch','--no-tags','--filter=blob:none','origin',ref);seen.add(ref)
        assert git('cat-file','blob',ref+':'+path)==git('cat-file','blob','HEAD:'+path)
    for opt in ['O0','O2']:
        (cache/opt).mkdir();base='work/science118-local-private-state-fixed-raw-v1'
        oldraw='work/science117-local-finite-tissue-raw-v1'
        main=json.loads(z.read(oldraw+'/EXECUTION_'+opt+'117.json'));refine=json.loads(z.read(oldraw+'/RELAXATION_EXECUTION_'+opt+'117.json'))
        assert main['actual_source']==prior['actual_source'] and main['compiler']['sha256']==compiler and main['opt']==opt
        assert main['events'][0]==refine['actual_component_generation_event']
        source_equal(main['actual_source'],'src/process/mod_finite_canopy_tissue117.f90')
        for name in ['mod_finite_canopy_tissue117.o','mod_finite_canopy_tissue117.mod']:
            member='work/science117-finite-tissue-'+opt+'-v1/'+name;b=z.read(member)
            expected=[sha for path,sha in refine['prelink_reused_object_module_sha256'].items() if path.replace('\\','/').endswith('/science117-finite-tissue-'+opt+'-v1/'+name)]
            assert expected==[H(b)]
            (cache/opt/name).write_bytes(b);material[opt+'/'+name]=dict(pin=pin,archive_logical=logical,original_HTTP_sha256=row['sha256'],member=member,bytes=len(b),sha256=H(b),actual_source=main['actual_source'],generation_event=main['events'][0],hash_measurement_role=refine['object_hash_measurement_role'])
        meta=json.loads(oldzip.read(opt+'/build/selected/BUILD.json'));assert meta['compiler_sha256']==compiler
        source_equal(meta['actual_source'],'src/process/mod_dry_canopy_energy19.f90')
        for name in ['mod_dry_canopy_energy19.o','mod_dry_canopy_energy19.mod']:
            key=opt+'/'+name;original=old_prepared['materialized'][key];member=original['original_HTTP_member'];b=oldzip.read(member)
            assert H(b)==original['sha256']==meta['reused_objects_and_modules'][name]
            (cache/key).write_bytes(b);material[key]=dict(pin=oldpin,archive_logical='original-http/'+str(oldpin['original_artifact_id'])+'.zip',original_HTTP_sha256=oldpin['original_HTTP_sha256'],member=member,bytes=len(b),sha256=H(b),actual_source=meta['actual_source'])
    q=dict(status='EXACT_ORIGINAL_NATIVE117_AND19_STATE_INPUTS_WITH_MATCHED_COMPILER_RECOVERED_NO_MODEL_OR_COMPILE',host=host,
           actual_source=git('rev-parse','HEAD').decode().strip(),compiler=dict(path=str(fc),sha256=compiler),materialized=material,original_physics_compiles=0,model_executions=0)
    (cache/'PREPARED118.json').write_text(json.dumps(q,indent=2)+'\n');return q

def main(out,preflight=False):
    assert out.is_dir() and not list(out.iterdir());actor,s=scope()
    q=dict(status='NATIVE118_SOURCE_PREFLIGHT_PASS_NO_MODEL_OR_COMPILER',actual_source=actor,baseline=s['baseline'],local118=s['local118'],
           original_pre_fix_source_preserved_unqualified=True,application_native_publication_qualified=False,whole_SWAP_energy_qualified=False,
           original_model_periods_reexecuted=0,original_physics_compiles=0,excluded_pair_actual_selections=0)
    def save():(out/'NATIVE118.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    if preflight:print(q['status']);return q
    try:
        work=out/'work';work.mkdir();cache=work/'science118-retained-tissue117-inputs-v1';cache.mkdir()
        q['reused_input_binding']=prepare_native(cache);save()
        raw=work/'science118-local-private-state-fixed-raw-v1';raw.mkdir()
        for opt in ['O0','O2']:
            (work/f'science118-state-{opt}-v1').mkdir();physical(work,raw,opt)
        result=independent(work,raw,raw/'INDEPENDENT118.json')
        q.update(status='NATIVE118_CURRENT_HOST_O0_O2_PRIVATE_STATE_ATOMIC_REFUSAL_EXACT_COLD_AND_SENSIBLE_ENERGY_PASS',host=q['reused_input_binding']['host'],contexts=result,
                 actual_new_state_unit_compiles=2,actual_neutral_caller_unit_compiles=2,actual_links=2,actual_physical_caller_processes=42,
                 positive_trials=result['positive_trials'],refused_trials=result['refused_trials'],accepted_commits=result['accepted_commits'],refused_commits=result['refused_commits'],
                 directed_cold_refusals=result['directed_cold_refusals'],directed_cold_accepted=result['directed_cold_accepted'],thermal_prefixes=result['thermal_prefixes'])
        assert scope()[0]==actor;save();print(q['status']);return q
    except BaseException:
        q.update(status='NATIVE118_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=traceback.format_exc());save();raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
