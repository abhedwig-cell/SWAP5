"""Recover exact coherent compiler products; never rerun an old model period."""
import argparse,hashlib,importlib.util,io,json,pathlib,shutil,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
H=lambda b:hashlib.sha256(b).hexdigest()
LOCAL='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
LOCAL_SCI='8f0b7064f9246fb131e9e1deab92b120eb88175c'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def recover(output,opt):
    assert not git('status','--porcelain=v1','--untracked-files=all')
    compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
    if pin==LOCAL:
        spec=importlib.util.spec_from_file_location('e28_existing_provider',ROOT/'tests/nomacro_energy16/build.py')
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        z,manifest,prefix,parent,provenance=m.provider_archive(opt,False)
        parent_prefix='local/'+opt+'/process/parent/'
        original_compiled_source=LOCAL_SCI
    else:
        from tests.nomacro_energy26.retained import native
        z,provenance=native(opt,pin);prefix='native/provider/';parent_prefix='native/parent/'
        parent=json.loads(z.read(parent_prefix+'BUILD.json'))
        manifest={n:dict(bytes=z.getinfo(n).file_size,sha256=H(z.read(n))) for n in z.namelist() if not n.endswith('/')}
        original_compiled_source=provenance['original_compiled_source']
    assert parent['identity']['compiler_sha256']==pin
    assert parent['identity']['kernel_flags'][0]==parent['identity']['donor_flags'][0]=='-'+opt
    for path,sha in parent['identity']['kernel_sources']:
        body=(ROOT/path).read_bytes();old=git('cat-file','blob',original_compiled_source+':'+path)
        assert sha in (H(old),H(old.replace(b'\n',b'\r\n')))
        assert body.replace(b'\r\n',b'\n')==old
    # Actual old kernel/adapter/host inputs are retained as old inputs. A new
    # runtime case association is separate; never replace the old BUILD fields.
    live_source_checks={}
    for key,path in [('driver','app/hybrid_water/main.f90'),('adapter','app/hybrid_water/donor_adapter.f90'),('host','app/hybrid_water/daily_host.py')]:
        old=git('cat-file','blob',original_compiled_source+':'+path)
        assert parent['identity'][key] in (H(old),H(old.replace(b'\n',b'\r\n')))
        live=(ROOT/path).read_bytes();assert live.replace(b'\r\n',b'\n')==old
        live_source_checks[path]=dict(actual_original_pin=parent['identity'][key],current_bytes_sha256=H(live),complete_normalized_source_literal=True)
    output.mkdir(exist_ok=False);files={}
    for name in z.namelist():
        if name.endswith('/'):continue
        if name.startswith(prefix):relative='provider/'+name.removeprefix(prefix)
        elif name.startswith(parent_prefix):relative='parent/'+name.removeprefix(parent_prefix)
        else:continue
        p=pathlib.PurePosixPath(relative);assert not p.is_absolute() and '..' not in p.parts
        assert z.getinfo(name).external_attr>>16&0o170000!=0o120000
        b=z.read(name);assert len(b)==manifest[name]['bytes'] and H(b)==manifest[name]['sha256']
        target=output/pathlib.Path(relative);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
        if sys.platform!='win32' and target.name in ('day_kernel','day_donor'):target.chmod(target.stat().st_mode|0o111)
        files[relative]=dict(bytes=len(b),sha256=H(b),original_member=name)
    prepared=json.loads((output/'provider/PREPARED.json').read_bytes())
    assert prepared['toolchain']['gfortran']['sha256']==pin and prepared['original_model_executions']==0
    for name,expected in [('snow.f90','02f36d30448b94dfdf386bc43424f1fe0feff9eafd24a768a8c702843a0bf9b2'),
                          ('temperature.f90','92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338')]:
        assert H((output/'provider/build/swap-selected'/name).read_bytes())==expected
    for name,p in files.items():assert H((output/name).read_bytes())==p['sha256']
    result=dict(status='EXACT_SAME_COMPILER_PROVIDER_AND_GENERIC_FILE_KERNEL_RECOVERED_NO_EXECUTIONS',
        actual_recovery_method_source=git('rev-parse','HEAD').decode().strip(),original_compiled_source=original_compiled_source,
        compiler_sha256=pin,optimization=opt,provenance=provenance,original_parent_BUILD=parent,
        original_provider_PREPARED=prepared,live_original_kernel_dependency_files=len(parent['identity']['kernel_sources']),
        live_source_reconciliation=live_source_checks,files=files,compiler_executions=0,model_executions=0,
        old_model_periods_repeated=0,new_application_qualified=False,whole_SWAP_energy_qualified=False,
        historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    (output/'REUSED.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('files','original_parent_BUILD','original_provider_PREPARED')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True)
    a=p.parse_args();recover(a.output.resolve(),a.opt)
