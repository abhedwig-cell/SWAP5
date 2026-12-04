"""Original reference task1 IO exporter. Stops before any dynamic model call."""
import argparse,hashlib,importlib.util,json,shutil,struct,zipfile,sys,re
from pathlib import Path
from run import FC,command,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--reference',type=Path,required=True);p.add_argument('--authority',type=Path,required=True);p.add_argument('--selector',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);p.add_argument('--reuse-preparation',type=Path);a=p.parse_args()
    root=a.reference.resolve();build=a.build_dir.resolve();out=a.result_dir.resolve();build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    meta=json.loads(a.authority.read_text());identity=meta['identity'];assert sha(FC)==identity['compiler_sha256']
    archive=root/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP';assert sha(archive)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    sys.path.insert(0,str(a.selector.resolve().parent));spec=importlib.util.spec_from_file_location('selector',a.selector);selector=importlib.util.module_from_spec(spec);spec.loader.exec_module(selector)
    selected=root/'build/swap-selected';objects=root/'build/swap-obj';tt=root/'build/ttutil-obj';assert sha(tt/'libttutil.a')==identity['ttutil_library']
    for name,digest in identity['donor_modules'].items():assert sha(objects/name)==digest,name
    case=root/'distribution/SWAP_4.3.1/cases/3.macroporeflow'
    for name,digest in meta['inputs'].items():assert sha(case/name)==digest,name
    result=dict(scope='Original source-backed task1 initialization oracle; not an evolved model, second production runtime or FMR accepted state.',original_source_archive_sha256=sha(archive),authority_sha256=sha(a.authority),selector_sha256=sha(a.selector),compiler_sha256=sha(FC),source_proof={},objects=[],compile=[],model_periods_launched=0,dynamic_steps_launched=0,complete=False)
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for path in selected.iterdir():
            if path.is_file() and path.suffix.lower()=='.f90':
                original=z.read('SWAP/'+path.name).decode('cp1252');expected=selector.select_dec_branches(original).encode('cp1252');assert path.read_bytes()==expected,path.name;result['source_proof'][path.name]=sha(path)
    # The donor authority already pins57 untouched original objects. Five
    # generated-owner differences are freshly compiled from verified original
    # bodies; the original main is replaced only by the IO/stop main below.
    cache=json.loads(a.reuse_preparation.read_text()) if a.reuse_preparation else {};old_objects={Path(x['path']).name:x for x in cache.get('objects',[])}
    replace={'headcalc.o','macropore.o','swap.o','swapoutput.o','swap_csv_output.o'};linked=[]
    flags=[*identity['donor_flags'],'-I'+str(objects),'-I'+str(tt),'-J'+str(build)]
    for path in sorted(objects.glob('*.o')):
        if path.name=='swap_main.o':continue
        if path.name in replace:
            src=selected/(path.stem+'.f90');target=build/path.name;previous=old_objects.get(path.name)
            if previous and previous.get('fresh_original_source')==str(src) and previous['source_sha256']==sha(src) and sha(previous['path'])==previous['sha256']:
                assert cache['compiler_sha256']==sha(FC) and cache['authority_sha256']==sha(a.authority)
                for module in Path(previous['path']).parent.glob('*.mod'):assert sha(module)==identity['donor_modules'][module.name]
                linked.append(Path(previous['path']));result['objects'].append(dict(previous,reused_preparation_sha256=sha(a.reuse_preparation)));continue
            c=command([FC,*flags,'-c',src,'-o',target],build);result['compile'].append(c);persist();assert c['returncode']==0,c
            for module in build.glob('*.mod'):assert sha(module)==identity['donor_modules'][module.name]
            linked.append(target);result['objects'].append(dict(path=str(target),sha256=sha(target),fresh_original_source=str(src),source_sha256=sha(src)))
        else:
            assert sha(path)==identity['donor_objects'][path.name],path.name;linked.append(path);result['objects'].append(dict(path=str(path),sha256=sha(path),accepted_unchanged=True))
    source=(selected/'swap_main.f90').read_text(encoding='cp1252')
    imports="""use,intrinsic::iso_fortran_env,only:int64
use MOD_grid,only:numnod,numlay,z,dz,disnod,layer
use MOD_arrays,only:mcof
use MOD_MvG,only:cofgen
use MOD_macropore
use Variables,only:h,theta,gwl,pond,t1900,dt,dtmin,maxit,maxbacktr,CritDevBalCp,CritDevBalTot, &
  critdevh2cp,critdevh1cp,critdevponddt
"""
    source=source.replace('implicit none',imports+'implicit none',1)
    fields=[('header','i8',[13],'[int(numnod,int64),int(NumDm,int64),int(numlay,int64),int(mcof,int64),int(IcTopMp,int64),int(swsep,int64),int(swabs,int64),int(swmbf,int64),int(SwDrRap,int64),int(NumLevRapDra,int64),int(maxit,int64),int(maxbacktr,int64),1_int64]'),('layer','i8',['n'],'int(layer(1:numnod),int64)'),('potential_bottom','i8',['nd'],'int(ICpBtDmPot(1:NumDm),int64)'),('actual_bottom','i8',['nd'],'int(ICpBtDm(1:NumDm),int64)'),('shrink_kind','i8',['nl'],'int(SwSoilShr(1:numlay),int64)'),('shrink_input','i8',['nl'],'int(SwShrInp(1:numlay),int64)'),('sorption_kind','i8',['nl'],'int(SwSorp(1:numlay),int64)'),('scalars','f8',[20],'[t1900,gwl,pond,dt,dtmin,CritDevBalCp,CritDevBalTot,critdevh2cp,critdevh1cp,critdevponddt,FrReduQ,ShapeFacMp,CritUndSatVol,ArMpSs,KsMpSs,KDCrRlRef(1),RapDraResRef(1),RapDraReaExp,ZDraBas,Z_St]')]
    for name,expr in [('z','z(1:numnod)'),('dz','dz(1:numnod)'),('distance','disnod(1:numnod+1)'),('heads','h(1:numnod)'),('theta','theta(1:numnod)'),('matrix_area','FrArMtrx(1:numnod)'),('static_volume','VlMpStCp(1:numnod)'),('diameter','DiPoCp(1:numnod)'),('wall_correction','AwlCorFac(1:numnod)'),('dynamic_volume','VlMpDyCp(1:numnod)'),('subsidence','SubsidCp(1:numnod)')]:fields.append((name,'f8',['n+1'] if name=='distance' else ['n'],expr))
    fields.append(('coefficients','f8',['mcof','n'],'cofgen(1:mcof,1:numnod)'))
    for name,expr in [('fraction','PpDmCp'),('cdarcy','CDarcy'),('volume','VlMpDmCp'),('water','WaUnMpDmCp'),('sorptivity','SorpDmCp'),('theta_reference','ThtSrpRefDmCp'),('absorption_time','TimAbsCumDmCp')]:fields.append((name,'f8',['nd','n'],expr+'(1:NumDm,1:numnod)'))
    for name,expr in [('sorption_max','SorpMax'),('sorption_alpha','SorpAlfa'),('sorption_parallel','SorpFacParl'),('theta_crack','ThetCrMp'),('geometry_factor','GeomFac'),('shrink_a','ShrParA'),('shrink_b','ShrParB'),('shrink_c','ShrParC'),('shrink_d','ShrParD'),('shrink_e','ShrParE')]:fields.append((name,'f8',['nl'],expr+'(1:numlay)'))
    routine="""
subroutine dump_initialization()
  integer::u
  open(newunit=u,file='initial-context.bin',access='stream',form='unformatted',status='new',action='write')
"""+'\n'.join('  write(u)'+expr for name,kind,shape,expr in fields)+"""
  close(u)
  write(*,*)'ORIGINAL_TASK1_ONLY_NO_DYNAMIC_STEP ',t1900,numnod,NumDm
end subroutine
"""
    marker='!  Dynamic call to swap';assert source.count(marker)==1;source=source.replace(marker,"   call dump_initialization()\n   stop 0\n\n"+marker,1)
    m=re.search(r'(?mi)^[ \t]*contains[ \t]*$',source);assert m;source=source[:m.end()]+'\n'+routine+source[m.end():]
    src=build/'swap_main.f90';src.write_text(source,encoding='cp1252');obj=build/'initial_main.o';c=command([FC,*flags,'-c',src,'-o',obj],build);result['compile'].append(c);persist();assert c['returncode']==0,c
    exe=build/'initialize.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*linked,obj,tt/'libttutil.a','-o',exe]));c=command([FC,'@'+str(rsp)],build);result['link']=c;persist();assert c['returncode']==0,c
    run=build/'case';shutil.copytree(case,run);c=command([exe,'./swap.swp'],run);result['initialization_only']=c;persist();assert c['returncode']==0 and 'ORIGINAL_TASK1_ONLY_NO_DYNAMIC_STEP' in c['stdout'],c
    assert sha(run/'swap.swp')==meta['inputs']['swap.swp']
    payload=run/'initial-context.bin';header=struct.unpack('<13q',payload.read_bytes()[:104]);n,nd,nl,mcof=header[:4];dims={'n':n,'nd':nd,'nl':nl,'mcof':mcof,'n+1':n+1};offset=0;schema=[]
    for name,kind,shape,expr in fields:
        sizes=[dims.get(x,x) for x in shape];count=1
        for x in sizes:count*=x
        schema.append(dict(name=name,type=kind,shape=sizes,offset=offset,bytes=8*count));offset+=8*count
    assert offset==payload.stat().st_size
    target=out/'initial-context.bin';shutil.copyfile(payload,target);result.update(complete=True,header=list(header),schema=schema,payload_sha256=sha(target),executable_sha256=sha(exe),source_sha256=sha(src),original_initialization_clock=struct.unpack('<d',payload.read_bytes()[schema[7]['offset']:schema[7]['offset']+8])[0]);persist();print(json.dumps(dict(header=header,bytes=offset,sha256=sha(target))),flush=True)
if __name__=='__main__':main()
