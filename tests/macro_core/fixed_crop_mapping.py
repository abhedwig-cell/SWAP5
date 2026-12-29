"""Original fixed-crop parameter/one-day proposal comparison; zero soil steps."""
import argparse,importlib.util,json,re,struct,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha
from crop_mapping import prepare_original_fixed_crop
def main():
    p=argparse.ArgumentParser();p.add_argument('--opt',choices=['O0','O2'],required=True)
    for key in ('initial','oracle','original-case','build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();build=a.build_dir.resolve();out=a.result_dir.resolve()
    for x in (build,out):assert x!=ROOT and ROOT not in x.parents
    build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    initial=json.loads(a.initial.read_text());oracle=json.loads(a.oracle.read_text());assert initial['complete'] and oracle['complete']
    assert oracle['payload_sha256']=='d0913cba01e0ff08406fe1b9632ad7c740b2e857b73cfa69b6588ce2663e82d7'
    packet=out/'fixed-crop-context.bin';fixture=prepare_original_fixed_crop(a.original_case,packet)
    grid=out/'grid.bin';body=(a.initial.parent/'initial-context.bin').read_bytes();assert sha(a.initial.parent/'initial-context.bin')==initial['payload_sha256']
    fields={x['name']:x for x in initial['schema']}
    grid.write_bytes(struct.pack('<q',112)+b''.join(body[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']] for k in ('z','dz')))
    proposal=a.oracle.parent/'fixed-crop-proposal.bin';assert sha(proposal)==oracle['fixed_crop_proposal']['sha256']
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py');dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    probe='tests/macro_core/fixed_crop_mapping_case.f90';ordered,_=dep.strict_closure(ROOT,[probe],[probe,'tests/macro_core/original_fixed_crop_forcing.f90'])
    flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-I'+str(build),'-J'+str(build)]
    if a.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=dict(scope='Original fixed crop initial forcing and one original component day proposal; no soil Newton or accepted model day',
      optimization=a.opt,compiler_sha256=sha(FC),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
      oracle_sha256=sha(a.oracle),fixture=fixture,compile=[],runs={},complete=False)
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    objects=[]
    for i,source in enumerate(ordered):
        snapshot=build/source.name;snapshot.write_bytes(source.read_bytes());obj=build/(str(i)+'.o')
        c=command([FC,*flags,'-c',snapshot,'-o',obj],build,20)
        result['compile'].append(dict(source=source.relative_to(ROOT).as_posix(),snapshot=str(snapshot),source_sha256=sha(snapshot),command=c));persist();assert c['returncode']==0,c;objects.append(obj)
    exe=build/'fixed.exe';c=command([FC,*flags,*objects,'-o',exe],build,20);result['link']=c;persist();assert c['returncode']==0,c
    for mode in ('initial','day','calendar'):
        c=command([exe,mode,packet,grid,a.oracle.parent/'root-context.bin',a.oracle.parent/'demand-context.bin',proposal,out/(mode+'.bin'),a.original_case/'andelst_meteo'],out,20)
        result['runs'][mode]=c;persist();assert c['returncode']==0,c
    result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')},
      maximum_native_seconds=max(c['seconds'] for c in result['runs'].values()));persist();print(a.opt,'ORIGINAL_FIXED_CROP_MAPPING_PASS',flush=True)
if __name__=='__main__':main()
