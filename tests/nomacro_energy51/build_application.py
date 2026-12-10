"""Fresh E51 runtime/callers; original numerical bodies and current owner reused."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy51.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def build(previous,owned,provider,prepared,output,reuse_callers=None):
    scope=check();old=json.loads((previous/'BUILD.json').read_bytes());om=json.loads((owned/'BUILD.json').read_bytes());prep=json.loads((prepared/'PREPARED51.json').read_bytes())
    compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes())
    assert old['compiler_sha256']==om['compiler_sha256']==pin and old['optimization']==om['optimization']=='O0'
    assert H((provider/'PREPARED.json').read_bytes())==old['generation_provider_prepared_sha256']
    runtime_sources={};newline_only={}
    for path,sha in old['runtime_sources'].items():
        b=git('cat-file','blob',old['actual_source']+':'+path);assert sha in[H(b),H(b.replace(b'\n',b'\r\n'))];current=(ROOT/path).read_bytes();assert N(current)==b;runtime_sources[path]=H(current)
        if H(current)!=sha:newline_only[path]=dict(original_sha256=sha,current_sha256=H(current),canonical_blob_sha256=H(b),normalized_body_literal=True)
    assert dict(inputs.inventory(prepared/'case'))==prep['input_inventory'];output.mkdir(exist_ok=False)
    mods={};objects={};reused={}
    for p in previous.glob('*.mod'):
        b=p.read_bytes();original_pin=old['actual_produced_interfaces'].get(p.name,{}).get('sha256',old['retained_interfaces'].get(p.name));assert H(b)==original_pin,('Original interface changed',p.name)
        (output/p.name).write_bytes(b);mods[p.name]=H(b)
    wanted={'mod_partial_phase_soil51.mod','mod_partial_phase51_owner.mod','mod_partial_phase51_codec.mod','mod_owner_words48.mod'}
    for name in wanted:
        p=owned/name;b=p.read_bytes();sha=om['produced_interfaces'].get(name,om['retained_interfaces'].get(name));assert H(b)==sha
        if (output/name).exists():assert (output/name).read_bytes()==b
        (output/name).write_bytes(b);mods[name]=H(b)
    excluded={'runtime50v2.o','macropore.o','swap.o','swap_main.o','original_temperature50v2.o','owner50v2.o','codec50v2.o','persistent50.o','phase_codec50.o'}
    assert excluded<=set(old['objects'])and len(old['objects'])==101
    for name,sha in old['objects'].items():
        b=(previous/name).read_bytes();assert H(b)==sha
        if name in excluded:continue
        target=output/name;target.write_bytes(b);objects[name]=target;reused[name]=dict(sha256=sha,actual_retained_container_source=old['actual_source'],original_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_product_record=old['reused_objects'].get(name))
    for name,path in [('partial51.o','src/process/mod_partial_phase_soil51.f90'),('owner51.o','app/soil_energy51/owner.f90'),('codec51.o','app/soil_energy51/codec.f90')]:
        b=(owned/name).read_bytes();assert H(b)==om['objects'][name]and git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',om['actual_source']+':'+path)
        target=output/name;target.write_bytes(b);objects[name]=target;reused[name]=dict(sha256=H(b),unit=path,actual_retained_container_source=om['actual_source'],original_BUILD_sha256=H((owned/'BUILD.json').read_bytes()))
    for name,sha in prep['generated'].items():
        b=(prepared/'emitted'/name).read_bytes();assert H(b)==sha;(output/name).write_bytes(b)
    shutil.copytree(prepared/'case',output/'producer-case')
    sources=['app/soil_energy51/'+n for n in ['runtime.f90','owner.f90','codec.f90']]+['src/process/mod_partial_phase_soil51.f90']+['tests/nomacro_energy51/'+n for n in ['build_application.py','prepare_application.py','ORIGINAL_WATER_PROSPECTIVE_V1.json','ORIGINAL_WATER_REFUSAL_AMENDMENT_V2.json','OWNED_STATE_PROSPECTIVE_V1.json','RUNTIME_DERIVATION_V1.json']]
    flags=['-O0','-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];donor=old['actual_donor_flags']
    meta=dict(status='BEFORE_E51_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],compiler_sha256=pin,optimization='O0',retained_water_optimization=old['optimization'],retained_numeric_optimization=old.get('retained_numeric_optimization'),sources={p:H((ROOT/p).read_bytes())for p in sources},input_inventory=prep['input_inventory'],prepared51=prep,generated={n:H((output/n).read_bytes())for n in prep['generated']},retained_interfaces=dict(mods),reused_objects=reused,original_BUILD=old,original_owned_BUILD=om,restart_publisher=old['restart_publisher'],runtime_sources=runtime_sources,original_runtime_newline_only_variants=newline_only,generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),generation_provider_path=str(provider.resolve()),new_owner_flags=flags,actual_donor_flags=donor,old_numerical_bodies_recompiled=False,original_B1_body_recompiled=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+chr(10));calls=[];produced={}
    def invoke(argv,label):
        before={p.name:H(p.read_bytes())for p in output.glob('*.mod')};q=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')})
        (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
        changed={p.name:H(p.read_bytes())for p in output.glob('*.mod')if before.get(p.name)!=H(p.read_bytes())}
        for name,sha in changed.items():produced[name]=dict(sha256=sha,actual_compilation_source=scope['actual_source'],unit=label,previous_actual_interface_sha256=before.get(name));meta['retained_interfaces'].pop(name,None)
        calls.append(dict(argv=list(map(str,argv)),returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr),actual_produced_or_changed_interfaces=changed));meta.update(status='E51_APPLICATION_BUILD_PROGRESS'if q.returncode==0 else'E51_APPLICATION_BUILD_REFUSAL_UNQUALIFIED',actual_produced_interfaces=produced,invocations=calls,compiler_executions=len(calls));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
    inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
    target=output/'runtime51.o';invoke([compiler,*flags,*inc,'-c',ROOT/'app/soil_energy51/runtime.f90','-o',target],'runtime51');objects[target.name]=target
    caller_meta=None
    if reuse_callers:
        caller_meta=json.loads((reuse_callers/'BUILD.json').read_bytes())
        assert caller_meta['compiler_sha256']==pin and caller_meta['actual_donor_flags']==donor and caller_meta['generated']==prep['generated']
        for p in reuse_callers.glob('*.mod'):
            expected=caller_meta['actual_produced_interfaces'].get(p.name,{}).get('sha256',caller_meta['retained_interfaces'].get(p.name));assert H(p.read_bytes())==expected
            old_product=caller_meta['actual_produced_interfaces'].get(p.name)
            if old_product and old_product['unit']in['macropore','swap','swap_main','original_temperature51']:
                (output/p.name).write_bytes(p.read_bytes());mods[p.name]=H(p.read_bytes());meta['retained_interfaces'][p.name]=H(p.read_bytes())
            elif (output/p.name).exists():assert (output/p.name).read_bytes()==p.read_bytes(),('Changed caller dependency interface',p.name)
    for name in ['macropore.f90','swap.f90','swap_main.f90','original_temperature51.f90']:
        target=output/(pathlib.Path(name).stem+'.o')
        if caller_meta:
            assert (output/name).read_bytes()==(reuse_callers/name).read_bytes();b=(reuse_callers/target.name).read_bytes();assert H(b)==caller_meta['objects'][target.name];target.write_bytes(b)
            reused[target.name]=dict(sha256=H(b),actual_retained_container_source=caller_meta['actual_source'],original_BUILD_sha256=H((reuse_callers/'BUILD.json').read_bytes()),generated_source=name,generated_source_sha256=H((output/name).read_bytes()),unchanged_actual_flags_and_dependency_interfaces=True)
        else:invoke([compiler,*donor,*inc,'-c',output/name,'-o',target],target.stem)
        objects[target.name]=target
    exe=host.executable(output,'energy51-donor');invoke([compiler,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects.values(),provider/'build/ttutil-obj/libttutil.a'],'link')
    kernel=host.executable(previous,'day_kernel');shutil.copyfile(kernel,output/kernel.name)
    if sys.platform!='win32':(output/kernel.name).chmod((output/kernel.name).stat().st_mode|0o111)
    publisher=previous/('restart_publish.dll'if sys.platform=='win32'else'restart_publish.so');shutil.copyfile(publisher,output/publisher.name);assert H(kernel.read_bytes())==old['kernel_sha256']
    assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];assert len(objects)==100 and len(calls)==(2 if caller_meta else 6)
    meta.update(status='E51_ORIGINAL_WATER_LINKED_NOT_MODEL_QUALIFIED',objects={name:H(p.read_bytes())for name,p in objects.items()},donor_sha256=H(exe.read_bytes()),kernel_sha256=H(kernel.read_bytes()));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));print(meta['status']);return meta
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ['previous','owned','provider','prepared','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
    p.add_argument('--reuse-callers',type=pathlib.Path);a=p.parse_args();build(a.previous,a.owned,a.provider,a.prepared,a.output,a.reuse_callers)
