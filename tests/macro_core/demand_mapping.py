"""Original first ET/canopy/Boesten forcing mapping; no hydraulic period."""
import argparse,json,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
    p=argparse.ArgumentParser()
    for key in ('original-case','oracle','build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args()
    build=a.build_dir.resolve();out=a.result_dir.resolve()
    for x in (build,out):assert x!=ROOT and ROOT not in x.parents
    build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    authority=json.loads(a.oracle.read_text());assert authority['complete']
    base=a.oracle.parent
    inputs=[base/'demand-context.bin',base/'first-request.bin',base/'surface-result.bin',a.original_case/'andelst_rain.998',a.original_case/'andelst_rain.999',a.original_case/'andelst_meteo.998']
    assert sha(inputs[0])==authority['demand_context']['sha256'] and sha(inputs[1])==authority['payload_sha256'] and sha(inputs[2])==authority['surface_result']['sha256']
    sources=['src/adapter/mod_swap_daily_weather_file_adapter.f90','src/adapter/mod_swap_detailed_rain_file_adapter.f90','src/process/mod_reference_et_demand_process.f90','src/process/mod_rutter_interception_process.f90','src/process/mod_restricted_surface_evaporation.f90','tests/macro_core/demand_mapping_case.f90']
    flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-I'+str(build),'-J'+str(build)]
    if a.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=dict(scope='Original first prepared atmospheric/canopy/Boesten request mapping only; no FMR/Richards period or integral qualification',optimization=a.opt,compiler_sha256=sha(FC),oracle_receipt_sha256=sha(a.oracle),inputs={str(x):sha(x) for x in inputs},compile=[],runs={},complete=False)
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    objects=[]
    for i,source in enumerate(sources):
        snapshot=build/Path(source).name;snapshot.write_bytes((ROOT/source).read_bytes());obj=build/(str(i)+'.o')
        c=command([FC,*flags,'-c',snapshot,'-o',obj],build,20);result['compile'].append(dict(source=source,source_sha256=sha(snapshot),snapshot=str(snapshot),command=c));persist();assert c['returncode']==0,c;objects.append(obj)
    exe=build/'demand.exe';c=command([FC,*flags,*objects,'-o',exe],build,20);result['link']=c;persist();assert c['returncode']==0,c
    for mode in ('source','file'):
        c=command([exe,mode,*inputs,out/(mode+'.bin')],out,20);result['runs'][mode]=c;persist();assert c['returncode']==0,c
    assert (out/'file.bin.source').read_bytes()==inputs[-1].read_bytes()
    lf=out/'weather-lf.998';lf.write_bytes(inputs[-1].read_bytes().replace(b'\r\n',b'\n'))
    lf_inputs=[*inputs[:-1],lf]
    c=command([exe,'file',*lf_inputs,out/'file-lf.bin'],out,20);result['runs']['file-lf']=c;persist();assert c['returncode']==0,c
    assert (out/'file-lf.bin.source').read_bytes()==lf.read_bytes()
    assert (out/'file-lf.bin').read_bytes()==(out/'file.bin').read_bytes()
    # Unchanged LF behavior through the actual original canonical reader.
    reference_source=build/'reference-source';reference_source.mkdir()
    old=reference_source/'mod_swap_daily_weather_file_adapter.f90';old.write_bytes(subprocess.check_output(['git','show','33000391f7a654756ba63d07b06fd9730536bb08:src/adapter/mod_swap_daily_weather_file_adapter.f90'],cwd=ROOT))
    oldobj=build/'original_weather.o';public_module=sha(build/'mod_swap_daily_weather_file_adapter.mod')
    c=command([FC,*flags,'-c',old,'-o',oldobj],build,20);result['reference_compile']=dict(source_sha256=sha(old),snapshot=str(old),command=c);persist();assert c['returncode']==0,c
    assert sha(build/'mod_swap_daily_weather_file_adapter.mod')==public_module
    ref=build/'reference-demand.exe';c=command([FC,*flags,oldobj,*objects[1:],'-o',ref],build,20);result['reference_link']=c;persist();assert c['returncode']==0,c
    c=command([ref,'file',*lf_inputs,out/'reference-lf.bin'],out,20);result['runs']['reference-lf']=c;persist();assert c['returncode']==0,c
    assert (out/'reference-lf.bin').read_bytes()==(out/'file.bin').read_bytes()
    c=command([ref,'file',*inputs,out/'reference-crlf-must-not-exist.bin'],out,20);result['runs']['reference-crlf-negative']=c;persist();assert c['returncode']!=0 and 'actual original daily weather file' in c['stdout']
    assert not (out/'reference-crlf-must-not-exist.bin').exists()
    result.update(complete=True,executable_sha256=sha(exe),files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')},maximum_native_seconds=max(c['seconds'] for c in result['runs'].values()));persist()
    print(a.opt,'ORIGINAL_DEMAND_MAPPING_PASS',result['maximum_native_seconds'],flush=True)
if __name__=='__main__':main()
