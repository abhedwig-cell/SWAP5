"""Three preselected real-kernel temporal routes; matching grid bindings use grid.py."""
import argparse,importlib.util,json,math,struct
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
    build=a.build_dir.resolve();out=a.result_dir.resolve()
    for x in (build,out):assert x!=ROOT and ROOT not in x.parents
    build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    prior=json.loads(a.cache.read_text());assert prior['complete'];assert prior['compiler_sha256']==sha(FC)
    inferred_flags='flags' not in prior
    if inferred_flags:
        actual=prior['objects'][0]['compile']['argv'];prior['flags']=actual[1:actual.index('-c')]
    assert '-'+a.opt in prior['flags']
    result=dict(optimization=a.opt,cache_sha256=sha(a.cache),objects=[],runs={},complete=False)
    if inferred_flags:result['cache_flags_authority']='Existing objects[0].compile.argv; raw input receipt unchanged'
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    for x in prior['objects'][:-1]:
        label=x['source'].replace('tests/macro_complete01/','tests/macro_core/');assert sha(ROOT/label)==x['source_sha256'],label;assert sha(x['object'])==x['object_sha256'];result['objects'].append(x)
    label='tests/macro_core/priority04_core_case.f90';flags=[f for f in prior['flags'] if not f.startswith('-J')]+['-J'+str(build)]
    obj=build/'probe.o';c=command([FC,*flags,'-c',ROOT/label,'-o',obj],build);result['compile']=c;persist();assert c['returncode']==0,c
    row=dict(source=label,source_sha256=sha(ROOT/label),object=str(obj),object_sha256=sha(obj),compile=c);result['objects'].append(row)
    exe=build/'core.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[x['object'] for x in result['objects']],'-o',exe]))
    c=command([FC,'@'+str(rsp)],build);result['link']=c;persist();assert c['returncode']==0,c
    result.update(executable=str(exe),executable_sha256=sha(exe),compiler_sha256=sha(FC),flags=flags,complete=True,source_head=__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip());(build/'build.json').write_text(json.dumps(result,indent=2)+'\n');result.update(complete=False,build_complete=True)
    for nsteps,ncells in [(1,2),(2,2),(4,2)]:
        key=f'{nsteps}steps-{ncells}cells';native=out/(key+'.bin');c=command([exe,'refine',nsteps,ncells,native],out);result['runs'][key]=dict(run=c);persist();print(a.opt,key,c['returncode'],flush=True)
        assert c['returncode']==0,c
        words=struct.unpack('<'+'q'*((native.stat().st_size-4)//8),native.read_bytes()[:-4]);n=words[13];start=26+2*n;nd=words[start+2];assert n==ncells and nd==1
        def reals(segment):return [struct.unpack('<d',struct.pack('<q',x))[0] for x in segment]
        theta=reals(words[26+n:26+2*n]);stock=reals(words[start+7+nd+4*nd*n:start+7+nd+5*nd*n])
        result['runs'][key].update(native_sha256=sha(native),matrix_inventory=.75*(2/n)*sum(theta),macro_stock=sum(stock),heads=reals(words[26:26+n]));persist()
    result['adjacent_differences']={}
    for family,keys in [('time',['1steps-2cells','2steps-2cells','4steps-2cells'])]:
        metrics={}
        for field in ('matrix_inventory','macro_stock'):
            vals=[result['runs'][k][field] for k in keys];diff=[abs(vals[i+1]-vals[i]) for i in range(2)];metrics[field]=dict(values=vals,differences=diff,decreases=diff[1]<diff[0],observed_order=math.log2(diff[0]/diff[1]) if min(diff)>0 else None)
        result['adjacent_differences'][family]=metrics
    result['complete']=True;result['selected_refinement_decreases']=all(x['decreases'] for family in result['adjacent_differences'].values() for x in family.values());result['maximum_route_seconds']=max(x['run']['seconds'] for x in result['runs'].values());result['full_macro_goal_achieved']=False;persist();print(json.dumps(result['adjacent_differences']),flush=True)
if __name__=='__main__':main()
