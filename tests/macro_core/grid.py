"""Matching legacy grid binding and dependency/module-byte verified rebuild."""
import argparse,importlib.util,json,re,shutil
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--cells',type=int,choices=[4,8],required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
    build=a.build_dir.resolve();out=a.result_dir.resolve()
    for x in (build,out):assert x!=ROOT and ROOT not in x.parents
    build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    prior=json.loads(a.cache.read_text());assert prior['complete'];assert prior['compiler_sha256']==sha(FC);assert '-'+a.opt in prior['flags']
    original_includes=[Path(x[2:]) for x in prior['flags'] if x.startswith('-I')];flags=[f for f in prior['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(build),*['-I'+str(x) for x in original_includes],'-J'+str(build)]
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py');dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep);dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    changed=set();result=dict(optimization=a.opt,cells=a.cells,cache_sha256=sha(a.cache),compiler_sha256=sha(FC),objects=[],runs={},complete=False)
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    for i,old in enumerate(prior['objects']):
        label=old['source'].replace('tests/macro_complete01/','tests/macro_core/');source=ROOT/label;body=source.read_text();assert sha(old['object'])==old['object_sha256']
        if label.endswith('science03_fmr_material_stubs.f90'):
            h=2/a.cells
            real=lambda x:repr(float(x))+'d0'
            body=body.replace('integer, parameter :: numnod = 2',f'integer, parameter :: numnod = {a.cells}')
            body=body.replace('integer, parameter :: macp = 4',f'integer, parameter :: macp = {max(4,a.cells)}')
            body=re.sub(r'(real\(8\), parameter :: z\(numnod\) = )[^\n]+',lambda m:m[1]+'['+','.join(real(-(j+.5)*h) for j in range(a.cells))+']',body)
            body=re.sub(r'(real\(8\), parameter :: dz\(numnod\) = )[^\n]+',lambda m:m[1]+'['+','.join([real(h)]*a.cells)+']',body)
            body=re.sub(r'(real\(8\), parameter :: disnod\(numnod\+1\) = )[^\n]+',lambda m:m[1]+'['+','.join([real(.5*h)]+[real(h)]*a.cells)+']',body)
            source=build/Path(label).name;source.write_text(body)
        modules=[x.lower() for x in dep.MODULE_RE.findall(body)];imports={x.lower() for x in dep.USE_RE.findall(body)}
        if sha(source)!=old['source_sha256'] or imports&changed:
            snapshot=build/Path(label).name
            if source!=snapshot:snapshot.write_bytes(source.read_bytes())
            obj=build/(str(i).zfill(3)+'-'+source.stem+'.o');timeout=60 if 'serialized_reference_backend' in label else 20
            c=command([FC,*flags,'-c',snapshot,'-o',obj],build,timeout);row=dict(source=label,source_sha256=sha(snapshot),compiled_snapshot=str(snapshot),compile=c,recompiled=True);result['objects'].append(row);persist();assert c['returncode']==0,c
            row.update(object=str(obj),object_sha256=sha(obj),modules={})
            for name in modules:
                before=next(x/(name+'.mod') for x in original_includes if (x/(name+'.mod')).exists());after=build/(name+'.mod');row['modules'][name]=dict(before=sha(before),after=sha(after),exact=sha(before)==sha(after))
                if sha(before)!=sha(after):changed.add(name)
        else:
            result['objects'].append(dict(old,recompiled=False))
    exe=build/'grid.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[x['object'] for x in result['objects']],'-o',exe]))
    c=command([FC,'@'+str(rsp)],build);result['link']=c;persist();assert c['returncode']==0,c
    native=out/'final.bin';c=command([exe,'refine',4,a.cells,native],out);result['runs']['grid']=c;persist();print(a.opt,a.cells,c['returncode'],sum(x['recompiled'] for x in result['objects']),len(changed),flush=True);assert c['returncode']==0,c
    result.update(complete=True,executable=str(exe),executable_sha256=sha(exe),native_sha256=sha(native),recompiled_count=sum(x['recompiled'] for x in result['objects']),changed_public_modules=sorted(changed));persist();(build/'build.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
