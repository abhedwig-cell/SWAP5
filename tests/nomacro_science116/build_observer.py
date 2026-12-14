"""Rejected-only root-owner fault; one bridge compile, literal retained link."""
import argparse,json,os,subprocess,shutil
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science112.custody import Archive
from app.soil_energy24.render_original import transform

R=Path(__file__).resolve().parents[2]

def build(work,opt,*,native_prepared=False):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    cache=work/'science116-retained-energy112-cache-v1';selected=cache/opt/'selected'
    out=work/f'science116-rejected-thermal-observer-{opt}-v1'
    assert out.is_dir() and {p.name for p in out.iterdir()}<={'energy26_temperature.f90'}
    meta=json.loads((selected/'BUILD.json').read_bytes())
    material=json.loads((cache/'MATERIALIZATION116.json').read_bytes())
    for n,r in material['materialized'].items():assert H((cache/n).read_bytes())==r['sha256']
    pin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['local112']
    archive=None if native_prepared else Archive(pin);parent=cache/opt/'parent';parent.mkdir(exist_ok=True)
    recovered={}
    prefix='input-cache/'+opt+'/parent/'
    if native_prepared:
        for n,r in material['materialized'].items():
            if n.startswith(opt+'/parent/'):recovered[n[len(opt+'/parent/'):]]=r
        pin=material['retained']
    for logical in ([] if native_prepared else archive.manifest['files']):
        if logical.startswith(prefix):
            name=logical[len(prefix):];target=parent/name
            body=archive.read(logical);target.parent.mkdir(parents=True,exist_ok=True)
            if target.exists():assert target.read_bytes()==body
            else:target.write_bytes(body)
            recovered[name]=dict(logical=logical,sha256=H(body),bytes=len(body))
    assert recovered
    original=(selected/'energy26_temperature.f90').read_bytes()
    old=' integer(c_int)::status\n call energy24_try_temperature(task,status)'
    new=""" integer(c_int)::status
 real(c_double)::saved_root116
 integer::observer_unit116
 saved_root116=qrosum
 if(task==2)then
  if(qrosum==0d0)error stop 'Observer116 requires an actual nonzero root owner'
  qrosum=qrosum*2d0
 endif
 call energy24_try_temperature(task,status)
 if(task==2)then
  open(newunit=observer_unit116,file='REJECTED_ROOT_OBSERVER116.txt',status='new')
  write(observer_unit116,*)task,status,saved_root116,qrosum
  close(observer_unit116)
  qrosum=saved_root116
 endif"""
    source,inverse=transform(original,[
      (" use iso_c_binding,only:c_int\n use mod_energy24_original_temperature,only:energy24_try_temperature,E14_OK\n implicit none\n integer(c_int),intent(in)::task", " use iso_c_binding,only:c_int,c_double\n use MOD_re_global,only:qrosum\n use mod_energy24_original_temperature,only:energy24_try_temperature,E14_OK\n implicit none\n integer(c_int),intent(in)::task",1),
      (old,new,1)],'Rejected-only original113 root scalar ownership fault in actual coupled worker; all original thermal/B1 statements literal')
    if (out/'energy26_temperature.f90').exists():assert (out/'energy26_temperature.f90').read_bytes()==source
    else:(out/'energy26_temperature.f90').write_bytes(source)
    provider=work/'science102-public-provider-v1/provider/build'
    identity=meta['parent_BUILD']['identity'];dependencies={}
    def mapped(value):
        p=Path(value)
        if p.parent.name=='selected':return selected/p.name
        if p.parent.name=='parent':return parent/p.name
        if p.parent.name in ('swap-obj','ttutil-obj'):return provider/p.parent.name/p.name
        return p
    link=list(meta['commands'][-1]);assert '-o' in link and '-c' not in link
    for i,value in enumerate(link):
        if value.endswith(('.o','.a')):
            p=mapped(value);body=p.read_bytes();sha=H(body)
            if p.parent==selected:expected=material['materialized'][p.relative_to(cache).as_posix()]['sha256']
            elif p.parent==parent:expected=recovered[p.name]['sha256']
            elif p.suffix=='.a':expected=identity['ttutil_library']
            elif p.name=='MOD_cropdevelopment.o':expected=meta['original_crop_object_sha256']
            else:expected={n.lower():s for n,s in identity['donor_objects'].items()}[p.name.lower()]
            assert sha==expected,(p,sha,expected)
            dependencies[str(p)]=sha
            link[i]=str(out/'energy26_temperature.o') if p.name=='energy26_temperature.o' else str(p)
    link[link.index('-o')+1]=str(out/'rejected-thermal-observer116.exe')
    compile=next(list(c) for c in meta['commands'] if '-c' in c and any(x.endswith('energy26_temperature.f90') for x in c))
    for i,value in enumerate(compile):
        p=Path(value)
        if value.endswith('energy26_temperature.f90'):compile[i]=str(out/'energy26_temperature.f90')
        elif p.name=='selected':compile[i]=str(out if compile[i-1]=='-J' else selected)
        elif p.name=='parent':compile[i]=str(parent)
        elif p.name in ('swap-obj','ttutil-obj'):compile[i]=str(provider/p.name)
    compiler=Path(shutil.which('gfortran')).resolve() if native_prepared else Path(compile[0])
    compile[0]=link[0]=str(compiler);assert H(compiler.read_bytes())==meta['compiler_sha256']
    q=dict(status='BEFORE_REJECTED_ONLY_OBSERVER_BUILD',actual_source=actor,opt=opt,retained=pin,
           original_bridge_sha256=H(original),complete_inverse=inverse,dependencies=dependencies,
           recovered_parent=recovered,commands=[compile,link],compiler_sha256=H(compiler.read_bytes()),
           numerical_units_compiled=0,legacy_units_compiled=0,model_executions=0,rejected_trial_only=True)
    def save():(out/'OBSERVER_BUILD116.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    for n,command in enumerate([compile,link]):
        with (out/f'command{n}.stdout').open('wb') as stdout,(out/f'command{n}.stderr').open('wb') as stderr:
            result=subprocess.run(command,cwd=out,stdout=stdout,stderr=stderr)
        q['last_returncode']=result.returncode;save();assert result.returncode==0
    q.update(status='REJECTED_ONLY_OBSERVER_BRIDGE_COMPILE_AND_LITERAL_LINK_PASS',
             executable_sha256=H((out/'rejected-thermal-observer116.exe').read_bytes()),actual_compiles=1,actual_links=1)
    save();print(json.dumps(dict(status=q['status'],opt=opt,actual_compiles=1,actual_links=1,model_executions=0)))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.work,a.opt)
