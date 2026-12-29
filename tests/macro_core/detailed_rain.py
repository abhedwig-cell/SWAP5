"""Selected input-only oracle comparison. No hydraulic model is executed."""
import argparse,json,struct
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
    packet=a.oracle.parent/'rain-context.bin';assert sha(packet)==authority['rain_context']['sha256']
    first=a.original_case/'andelst_rain.998';second=a.original_case/'andelst_rain.999'
    sources=['src/adapter/mod_swap_daily_weather_file_adapter.f90','src/adapter/mod_swap_detailed_rain_file_adapter.f90','tests/macro_core/detailed_rain_case.f90']
    flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-I'+str(build),'-J'+str(build)]
    if a.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=dict(scope='Bounded original SWRAIN3 input-only comparison; no model period',optimization=a.opt,compiler_sha256=sha(FC),oracle_receipt_sha256=sha(a.oracle),original_packet_sha256=sha(packet),inputs={str(x):sha(x) for x in (first,second)},compile=[],runs={},complete=False)
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    objects=[]
    for i,source in enumerate(sources):
        snapshot=build/Path(source).name;snapshot.write_bytes((ROOT/source).read_bytes());obj=build/(str(i)+'.o')
        c=command([FC,*flags,'-c',snapshot,'-o',obj],build,20)
        result['compile'].append(dict(source=source,source_sha256=sha(snapshot),snapshot=str(snapshot),command=c));persist();assert c['returncode']==0,c;objects.append(obj)
    exe=build/'rain.exe';c=command([FC,*flags,*objects,'-o',exe],build,20);result['link']=c;persist();assert c['returncode']==0,c
    result.update(executable_sha256=sha(exe),build_complete=True);persist()
    def run(label,*args):
        c=command([exe,*args],out,20);result['runs'][label]=c;persist();assert c['returncode']==0,c
    mapped=out/'prepared-rain.bin';run('original','original',first,second,packet,mapped)
    assert mapped.read_bytes()==packet.read_bytes()
    assert (out/'prepared-rain.bin.source1').read_bytes()==first.read_bytes()
    assert (out/'prepared-rain.bin.source2').read_bytes()==second.read_bytes()
    run('reversed','reversed',first,second,packet,out/'must-not-exist.bin')
    valid=out/'valid.rain';valid.write_text("Station Day Month Year Time Amount\n\n'X' 1 1 1998 0 0\n'X' 1 1 1998 .5 1\n\n'X' 2 1 1998 0 0\n")
    bad={
      'duplicate':"'X' 1 1 1998 .5 1\n'X' 1 1 1998 .5 1\n",
      'unordered':"'X' 2 1 1998 .5 1\n'X' 1 1 1998 .5 1\n",
      'negative':"'X' 1 1 1998 .5 -1\n",
      'invalid-date':"'X' 30 2 1998 .5 1\n",
      'extra-field':"'X' 1 1 1998 .5 1 99\n",
      'missing-field':"'X' 1 1 1998 .5\n",
      'nan':"'X' 1 1 1998 .5 NaN\n",
      'excess-exponent':"'X' 1 1 1998 .5 1e9999\n",
      'truncated-word':"'X' 1 1 1998 .5 "+('0'*129)+'garbage\n',
      'quoted-real':"'X' 1 1 1998 .5 '1.0'\n",
      'station-change':"'X' 1 1 1998 .5 1\n'Y' 2 1 1998 .5 1\n",
      'beyond-closure':"'X' 10 1 1998 .5 1\n",
      'empty':'',
      'oversized':'*'+('a'*1048576),
    }
    for label,body in bad.items():
        path=out/(label+'.rain');path.write_text(body);run(label,'invalid',path)
    run('replacement','replace',valid,out/'negative.rain')
    path=out/'first-after.rain';path.write_text("'X' 1 1 1998 .5E0 1D0\n")
    run('first-after','first-after',path)
    path=out/'interior-start.rain';path.write_text("'X' 31 12 1997 .5 0\n'X' 1 1 1998 0 1\n'X' 1 1 1998 .5 2\n")
    run('interior-start','interior-start',path)
    run('missing-file','invalid',out/'missing.rain')
    assert not (out/'must-not-exist.bin').exists()
    result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.iterdir() if x.is_file() and x.name!='result.json'},maximum_native_seconds=max(c['seconds'] for c in result['runs'].values()));persist()
    print(a.opt,'DETAILED_RAIN_INPUT_PASS',len(result['runs']),result['maximum_native_seconds'],flush=True)
if __name__=='__main__':main()
