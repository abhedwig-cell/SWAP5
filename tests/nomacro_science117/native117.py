"""Only new finite-tissue callers over four exact original native19 members."""
import argparse,io,json,os,shutil,traceback,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,blobs,RetainedArchive
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science117.run import run as physical
from tests.nomacro_science117.inspect import inspect as read_physical
from tests.nomacro_science117.relaxation import run as relaxation,inspect as read_relaxation
R=Path(__file__).resolve().parents[2]

def scope():
    actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    s=json.loads((R/'tests/nomacro_science117/SELECT_NATIVE117.json').read_bytes())
    if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
    raw=git('cat-file','commit',actor).decode();assert [r.split()[1] for r in raw.splitlines() if r.startswith('parent ')]==[s['qualified_parent']]
    assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science117/SELECT_NATIVE117.json']
    changed=git('diff','--name-only',s['baseline'],actor).decode().splitlines()
    assert all(p.startswith(('tests/nomacro_science117/','integration/nomacro-science117/')) or p in ['src/process/mod_finite_canopy_tissue117.f90','.github/workflows/nomacro-science117.yml'] for p in changed)
    def tree(ref):return {p:v for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
    old,now=tree(s['baseline']),tree(actor);assert all(now.get(p)==v for p,v in old.items())
    for path,b in blobs(actor,sorted(s['source_sha256'])).items():
        assert H(b)==s['source_sha256'][path] and (R/path).read_bytes().replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n')
    a=RetainedArchive(s['local117']);assert a.manifest['actual_independent_main']['accepted_scenarios']==20
    assert a.manifest['actual_independent_main']['refused_scenarios']==52 and a.manifest['actual_independent_relaxation']['thermal_prefixes']==224
    return actor,s

def prepare_native(cache):
    host='Windows' if os.name=='nt' else 'Ubuntu'
    pin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['native112_'+host.lower()]
    a=Archive(pin);b=a.read('original-http/'+str(pin['original_artifact_id'])+'.zip');assert H(b)==pin['original_HTTP_sha256']
    z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
    fc=Path(shutil.which('gfortran')).resolve();compiler=H(fc.read_bytes());rows={}
    for opt in ['O0','O2']:
        prefix=opt+'/build/selected/';meta=json.loads(z.read(prefix+'BUILD.json'))
        assert meta['compiler_sha256']==compiler and meta['optimization']==opt,'No ABI-rebuild fallback selected'
        source='src/process/mod_dry_canopy_energy19.f90'
        assert git('cat-file','blob',meta['actual_source']+':'+source)==git('cat-file','blob','HEAD:'+source)
        for name in ['mod_dry_canopy_energy19.mod','mod_dry_canopy_energy19.o']:
            logical=prefix+name;body=z.read(logical);assert H(body)==meta['reused_objects_and_modules'][name]
            p=cache/opt/name;p.parent.mkdir(exist_ok=True);p.write_bytes(body)
            rows[opt+'/'+name]=dict(bytes=len(body),sha256=H(body),original_HTTP_member=logical,retained=pin,actual_original_component_source=meta['actual_source'])
    q=dict(status='EXACT_NATIVE_ACCEPTED19_TYPES_AND_OBJECT_RECOVERED_WITH_CURRENT_COMPILER_NO_MODEL_OR_COMPILE',
      actual_source=git('rev-parse','HEAD').decode().strip(),host=host,retained=pin,compiler=dict(path=str(fc),sha256=compiler),
      materialized=rows,original_physics_sources_changed=False,original_physics_compiles=0,model_executions=0)
    (cache/'PREPARED117.json').write_text(json.dumps(q,indent=2)+'\n');return q

def main(out,preflight=False):
    assert out.is_dir() and not list(out.iterdir());actor,s=scope()
    q=dict(status='NATIVE117_SOURCE_PREFLIGHT_PASS_NO_MODEL_OR_COMPILER',actual_source=actor,baseline=s['baseline'],
      local117=s['local117'],contexts={},whole_crop_or_frost_or_historical_equivalence_qualified=False,
      original_model_periods_reexecuted=0,application_native_publication_qualified=False,excluded_pair_actual_selections=0)
    def save():(out/'NATIVE117.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    if preflight:print(q['status']);return q
    try:
        work=out/'work';work.mkdir();cache=work/'science117-retained-canopy-types-v1';cache.mkdir()
        q['reused_input_binding']=prepare_native(cache);save()
        raw=work/'science117-local-finite-tissue-raw-v1';raw.mkdir()
        for opt in ['O0','O2']:
            (work/f'science117-finite-tissue-{opt}-v1').mkdir();(work/f'science117-relaxation-{opt}-v1').mkdir()
            physical(work,raw,opt);relaxation(work,raw,opt)
        a=read_physical(work,raw,raw/'INDEPENDENT117_CURRENT.json');b=read_relaxation(raw,raw/'INDEPENDENT_RELAXATION117.json')
        q.update(status='NATIVE117_CURRENT_HOST_O0_O2_FINITE_TISSUE_STOCK_MATERIAL_PORTS_OWNERSHIP_AND_TRANSIENT_ENERGY_PASS',
          host=q['reused_input_binding']['host'],contexts=dict(main=a,relaxation=b),
          positive_scenarios=a['accepted_scenarios'],refused_scenarios=a['refused_scenarios'],
          total_thermal_prefixes=a['thermal_prefixes']+b['thermal_prefixes'],actual_new_component_compiles=2,
          actual_neutral_caller_compiles=4,actual_links=4,actual_physical_caller_processes=4,original_physics_compiles=0)
        assert scope()[0]==actor;save();print(q['status']);return q
    except BaseException:
        q.update(status='NATIVE117_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=traceback.format_exc());save();raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
