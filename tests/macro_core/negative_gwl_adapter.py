"""One module negative control: original absence sentinel was full saturation."""
import argparse,json,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha
def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
    b=a.build_dir.resolve();out=a.result_dir.resolve();b.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    cache=json.loads(a.cache.read_text());assert cache['complete'] and cache['compiler_sha256']==sha(FC)
    label='src/runtime/mod_macropore_standard_rate_adapter.f90';reference='e3f1254673e0c7d114ce6461910ffb4b54f43815'
    source=b/Path(label).name;source.write_bytes(subprocess.check_output(['git','show',reference+':'+label],cwd=ROOT))
    flags=[x for x in cache['flags'] if not x.startswith('-J')]+['-J'+str(b)]
    obj=b/'reference.o';c=command([FC,*flags,'-c',source,'-o',obj],b);assert c['returncode']==0,c
    old_module=b/'mod_macropore_standard_rate_adapter.mod';includes=[Path(x[2:]) for x in flags if x.startswith('-I')]
    current=next(x/'mod_macropore_standard_rate_adapter.mod' for x in includes if (x/'mod_macropore_standard_rate_adapter.mod').exists())
    assert sha(old_module)==sha(current),'Exact public module required for one-object module control'
    objects=[]
    for row in cache['objects']:
        assert sha(row['object'])==row['object_sha256']
        objects.append(obj if row['source']==label else Path(row['object']))
    exe=b/'reference.exe';rsp=b/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*objects,'-o',exe]))
    link=command([FC,'@'+str(rsp)],b);assert link['returncode']==0,link
    run=command([exe,'matrix-gwl-absent'],out)
    assert run['returncode']!=0 and 'CALCGWL absence cannot mean full saturation' in run['stdout']+run['stderr'],run
    result=dict(scope='Module-only old-adapter negative, no dynamic soil solve',reference_commit=reference,reference_source=label,
      reference_source_sha256=sha(source),compiler_sha256=sha(FC),cache_sha256=sha(a.cache),compile=c,link=link,run=run,
      public_module_bytes_exact=True,expected_refusal=True,complete=True,scientific_route_pass=False)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('OLD_ADAPTER_ABSENCE_DEFECT_CONFIRMED',run['seconds'])
if __name__=='__main__':main()
