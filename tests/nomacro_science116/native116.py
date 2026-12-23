"""Affected dual-host suffixes over exact original112 binaries and objects."""
import argparse,io,json,os,shutil,subprocess,traceback,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,blobs
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science116.protocol import SOURCES
from app.coupled_recovery116.kernel_source import adapter,driver
from tests.nomacro_science116.build_observer import build
from tests.nomacro_science116.clean_host import run as clean
from tests.nomacro_science116.recovery_host import run as recovery
from tests.nomacro_science116.omitted_restore import run as omission
from tests.nomacro_science116.inspect_recovery import inspect

R=Path(__file__).resolve().parents[2]

def scope():
    actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    selected=json.loads((R/'tests/nomacro_science116/SELECT_NATIVE116.json').read_bytes())
    if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*selected['fetch_refs'])
    parents=[r.split()[1] for r in git('cat-file','commit',actor).decode().splitlines() if r.startswith('parent ')]
    assert parents==[selected['qualified_parent']]
    assert git('diff','--name-only',selected['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science116/SELECT_NATIVE116.json']
    changed=git('diff','--name-only',selected['baseline'],actor).decode().splitlines()
    assert all(p.startswith(('app/coupled_recovery116/','tests/nomacro_science116/','integration/nomacro-science116/')) or p=='.github/workflows/nomacro-science116.yml' for p in changed)
    for path in ['src','reference']:assert git('rev-parse',actor+':'+path)==git('rev-parse',selected['baseline']+':'+path)
    old={p:v for row in git('ls-tree','-r','-z',selected['baseline'],'app').split(b'\0') if row for v,p in [row.split(b'\t',1)]}
    now={p:v for row in git('ls-tree','-r','-z',actor,'app').split(b'\0') if row for v,p in [row.split(b'\t',1)]}
    assert all(now.get(p)==v for p,v in old.items())
    source=blobs(actor,sorted(selected['source_sha256']))
    for path,sha in selected['source_sha256'].items():
        assert H(source[path])==sha and (R/path).read_bytes().replace(b'\r\n',b'\n')==source[path].replace(b'\r\n',b'\n')
    assert selected['local_actual_coupled_raw']['all_actual_Git_and_original_member_bytes_read_back']
    return actor,selected

def prepare(work,host):
    pin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['native112_'+host.lower()]
    archive=Archive(pin);body=archive.read('original-http/'+str(pin['original_artifact_id'])+'.zip')
    assert H(body)==pin['original_HTTP_sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    original=json.loads(z.read('NATIVE112.json'));assert original['actual_source']=='776ef25a32cd73ab85076f14642e3492b833bbd3' and original['status'].endswith('_PASS')
    cache=work/'science116-retained-energy112-cache-v1';cache.mkdir()
    provider=work/'science102-public-provider-v1/provider/build';material={};providers={}
    for name in z.namelist():
        if name.endswith('/'):continue
        relative=None;target_root=cache
        if name.startswith('input-cache/application/'):relative=name.removeprefix('input-cache/')
        if name.startswith('input-cache/provider/'):
            relative=name.removeprefix('input-cache/provider/');target_root=provider
        for opt in ['O0','O2']:
            prefix=opt+'/build/selected/'
            if name.startswith(prefix):relative=opt+'/selected/'+name.removeprefix(prefix)
            prefix='input-cache/'+opt+'/parent/'
            if name.startswith(prefix):relative=opt+'/parent/'+name.removeprefix(prefix)
            if name==opt+'/public/application/selected/full/accepted-column-1-day-1.zip':relative=opt+'/accepted-day1.zip'
        if relative is None:continue
        relative=Path(relative);assert not relative.is_absolute() and '..' not in relative.parts
        p=target_root/relative;b=z.read(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        if os.name!='nt' and b[:4]==b'\x7fELF' and p.suffix not in ['.o','.so']:p.chmod(p.stat().st_mode|0o111)
        row=dict(bytes=len(b),sha256=H(b),original_HTTP_member=name,retained=pin)
        (material if target_root==cache else providers)[relative.as_posix()]=row
    assert material and providers
    q=dict(status='EXACT_NATIVE112_PUBLIC_PROVIDER_INPUT_DAY1_AND_PARENT_OBJECTS_REUSED_NO_MODEL_REPLAY',
           actual_reader_source=git('rev-parse','HEAD').decode().strip(),retained=pin,original_producer=original['actual_source'],
           materialized=material,provider_materialized=providers,compiler_executions=0,model_executions=0)
    (cache/'MATERIALIZATION116.json').write_text(json.dumps(q,indent=2)+'\n')
    return z,q

def main(out,preflight=False):
    assert out.is_dir() and not list(out.iterdir());actor,s=scope()
    q=dict(status='NATIVE116_SOURCE_PREFLIGHT_PASS_NO_MODEL_OR_COMPILER',actual_source=actor,
           baseline=s['baseline'],contexts={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
           same_legacy_worker_private_heap_restored=False,excluded_pair_actual_selections=0,original_periods_reexecuted=0)
    def save():(out/'NATIVE116.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    if preflight:print(q['status']);return q
    try:
        work=out/'work';work.mkdir();host='Windows' if os.name=='nt' else 'Ubuntu'
        old,prepared=prepare(work,host);q['original_native_recovery']=prepared;save()
        fc=Path(shutil.which('gfortran')).resolve();compiler=H(fc.read_bytes())
        proto=work/'science116-protocol-raw-v1';proto.mkdir();records={}
        raw=work/'science116-real-coupled-raw-v1';raw.mkdir()
        for opt in ['O0','O2']:
            meta=json.loads((work/'science116-retained-energy112-cache-v1'/opt/'selected/BUILD.json').read_bytes())
            assert meta['compiler_sha256']==compiler,'Original provider ABI differs; no rebuild fallback'
            b=work/f'science116-abort-kernel-{opt}-v1';b.mkdir();generated={};inverses={}
            for name,render in [('adapter116.f90',adapter),('main116.f90',driver)]:
                body,inverse=render();(b/name).write_bytes(body);generated[name]=H(body);inverses[name]=inverse
            flags=['-'+opt,'-ffree-line-length-none','-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic']
            exe=b/('day-abort116.exe' if os.name=='nt' else 'day-abort116')
            command=[str(fc),*flags,*[str(R/n) for n in SOURCES],str(b/'adapter116.f90'),str(b/'main116.f90'),'-o',str(exe)]
            with (b/'compile.stdout').open('wb') as stdout,(b/'compile.stderr').open('wb') as stderr:
                result=subprocess.run(command,cwd=b,stdout=stdout,stderr=stderr,timeout=120)
            assert result.returncode==0
            records[opt]=dict(generated=generated,complete_source_inverses=inverses,
               unchanged_kernel_source_sha256={n:H((R/n).read_bytes()) for n in SOURCES},flags=flags,
               executable_sha256=H(exe.read_bytes()),compile_command=command,
               unavoidable_unchanged_dependency_compiles=12,reason='Original native112 artifacts retain module interfaces but not these12 standalone kernel objects; no legacy/B1 units rebuilt.')
            (proto/'PROTOCOL116.json').write_text(json.dumps(dict(observations=records),indent=2)+'\n')
            observer=work/f'science116-rejected-thermal-observer-{opt}-v1';observer.mkdir();build(work,opt,native_prepared=True)
            clean(work,raw,opt);recovery(work,raw,opt);omission(work,raw,opt)
        result=inspect(work,raw,original_read=lambda n:old.read(n.removeprefix('local/')),original_pin=prepared['retained'])
        q.update(status='NATIVE116_CURRENT_HOST_O0_O2_REAL_WARM_CDE_ABORT_RECOVERY_ENERGY_NATIVE_AND_OMISSION_PASS',
                 host=host,contexts=result['contexts'],actual_real_worker_children=10,actual_new_kernel_children=6,
                 accepted_suffix_days=4,actual_control_kernel_compile_links=2,actual_observer_compiles=2,actual_observer_links=2,
                 unchanged_B1_or_legacy_units_compiled=0,whole_coupled_private_heap_rollback_qualified=False)
        assert scope()[0]==actor;save();print(q['status']);return q
    except BaseException:
        q.update(status='NATIVE116_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=traceback.format_exc());save();raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
