"""Original pond radiation plus exact admitted default/E16 query preservation."""
import argparse,hashlib,io,json,os,re,shutil,subprocess,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='4881f3a5eb56626963c5e108d02fd968b4c7e4df';H=lambda b:hashlib.sha256(b).hexdigest()
MODULES=['mod_pmdirect_swetr0_process','mod_reference_et_demand_process']
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def inverse(body,kind):
    stem='pmdirect' if kind==0 else 'traditional';core='evaluate_pmdirect_swetr0_daily_core' if kind==0 else 'evaluate_traditional_pm_daily_core'
    entry='evaluate_'+stem+'_unvegetated_surface17_daily'
    text=body.decode().replace('\r\n','\n');text=text.replace('  public :: '+entry+'\n','',1)
    pat=r'  pure subroutine '+entry+r'\(.*?  end subroutine '+entry+r'\n\n';text,count=re.subn(pat,'',text,flags=re.S);assert count==1
    anchor='bare_surface_available, pond_surface_energy)';assert text.count(anchor)==1;text=text.replace(anchor,'bare_surface_available)',1)
    for line in ['    real(real64), intent(out), optional :: pond_surface_energy(3)\n','    if(present(pond_surface_energy)) pond_surface_energy=0.0_real64\n','        if(present(pond_surface_energy)) pond_surface_energy=[(rnp-rnl)*1.0e6_real64,rho*cp*1000.0_real64/ras,tav]\n']:
        assert text.count(line)==1;text=text.replace(line,'',1)
    return text.encode()

def harness():
    s=(ROOT/'tests/nomacro_energy16/meteo_driver.f90').read_text(encoding='utf8')
    s=s.replace('old_direct=>evaluate_pmdirect_swetr0_daily','old_direct=>evaluate_pmdirect_swetr0_daily,old_direct_query=>evaluate_pmdirect_bare_surface16_daily')
    s=s.replace('old_traditional=>evaluate_traditional_pm_daily','old_traditional=>evaluate_traditional_pm_daily,old_traditional_query=>evaluate_traditional_bare_surface16_daily')
    s=s.replace('original_surface_probe,','original_surface_probe,original_pond_probe,',1)
    s=s.replace('real(real64)::energy(3),expected(3),values(9)','real(real64)::energy(3),expected(3),pond_energy(3),pond_expected(3),old_energy(3),values(9)')
    s=s.replace('logical::available','logical::available,old_available')
    traditional='''    call old_traditional_query(oldw,oldp,oldresult,olddiag,old_energy,old_available)
    if(any(transfer(energy,[0_int64],3)/=transfer(old_energy,[0_int64],3)).or.(available.neqv.old_available))error stop 'traditional E16 forcing changed'
    call evaluate_traditional_unvegetated_surface17_daily(w,p,result,diag,energy,pond_energy,available)
'''
    direct='''    call old_direct_query(owd,osd,ocd,ord,odd,old_energy,old_available)
    if(any(transfer(energy,[0_int64],3)/=transfer(old_energy,[0_int64],3)).or.(available.neqv.old_available))error stop 'direct E16 forcing changed'
    call evaluate_pmdirect_unvegetated_surface17_daily(wd,sd,cd,rd,dd,energy,pond_energy,available)
'''
    s=s.replace('    if(any(transfer(result,',traditional+'    if(any(transfer(result,',1)
    s=s.replace('    if(any(transfer(rd,',direct+'    if(any(transfer(rd,',1)
    s=s.replace('   expected=0','   expected=0;pond_expected=0',1)
    s=s.replace('    expected=original_surface_probe','    expected=original_surface_probe;pond_expected=original_pond_probe')
    anchor="    if(any(abs(energy-expected)>128d0*epsilon(1d0)*max(1d0,abs(expected))))error stop 'actual original Penman intermediates differ'"
    assert s.count(anchor)==1;s=s.replace(anchor,anchor+"\n    if(any(abs(pond_energy-pond_expected)>128d0*epsilon(1d0)*max(1d0,abs(pond_expected))))error stop 'original pond energy differs'\n    if(any(transfer(energy,[0_int64],3)/=transfer(old_energy,[0_int64],3)))error stop 'new query changed bare forcing'")
    s=s.replace('if(available.or.any(energy/=0d0))','if(available.or.any(energy/=0d0).or.any(pond_energy/=0d0))')
    s=s.replace(')energy,expected,values',')energy,expected,pond_energy,pond_expected,values')
    return s

def run(output,provider_build,opt):
    output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'));metadata=json.loads((provider_build/'BUILD.json').read_bytes())
    assert H(compiler.read_bytes())==metadata['compiler_sha256'] and metadata['optimization']==opt
    if metadata.get('schema')=='SWAP5_ENERGY17_DERIVED_PROVIDER_DESCRIPTOR_V1':
        import importlib.util
        spec=importlib.util.spec_from_file_location('energy17_frozen_provider_check',ROOT/'tests/nomacro_energy16/build.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
        z,manifest,prefix,parent,provenance=p.provider_archive(opt,metadata['original_archive_provenance']['original_HTTP'] is not None)
        assert metadata['original_archive_provenance']==provenance and metadata['compiler_sha256']==parent['identity']['compiler_sha256']
        for name,pin in metadata['recovered_provider'].items():assert manifest[prefix+'build/'+name]['sha256']==pin
    else:
        frozen=git('cat-file','blob','3855c56fd53bc804511a314b3e849be69b36f145:integration/nomacro-energy16/RAW/ENERGY16_RAW_V1.zip')
        assert H(frozen)=='414f71979cf316ffe84e4ba027a935f20210204239ac15fde6b76b9c1f31f63b'
        with zipfile.ZipFile(io.BytesIO(frozen)) as z:assert z.read('local/'+opt+'/qtop-v2/BUILD.json')==(provider_build/'BUILD.json').read_bytes()
    for name,pin in metadata['recovered_provider'].items():assert H((provider_build/'provider'/name).read_bytes())==pin
    paths=[];inverses={}
    for kind,name in enumerate(MODULES):
        path=ROOT/'src/process'/(name+'.f90');old=git('cat-file','blob',BASE+':src/process/'+name+'.f90')
        assert inverse(path.read_bytes(),kind)==old.replace(b'\r\n',b'\n')
        inv=dict(current_sha256=H(path.read_bytes()),parent_sha256=H(old),complete_inverse=True);inverses[name]=inv
        renamed=old.replace(('module '+name).encode(),('module parent_'+name).encode())
        assert renamed.replace(('module parent_'+name).encode(),('module '+name).encode())==old
        p=output/('parent_'+name+'.f90');p.write_bytes(renamed);paths.extend([path,p])
    archive=(ROOT/'reference/swap-4.3.1/source-archives/SWAP.ZIP').read_bytes();assert H(archive)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    original=zipfile.ZipFile(io.BytesIO(archive)).read('SWAP/MOD_meteo.f90');text=original.decode().replace('\r\n','\n');source=text
    text=text.replace('module MOD_meteo','module mod_energy16_original_meteo_query')
    decl='real(8),public,save :: original_surface_probe(3)=0d0,original_pond_probe(3)=0d0\n';text=text.replace('implicit none\n','implicit none\n'+decl,1)
    anchor='      ras = raero(chsoil, ud, zact, zh)\n';assert text.count(anchor)==1
    capture='      original_surface_probe=[(rns-rnl)*1d6,rho*cp*1000d0/ras,tav]\n      original_pond_probe=[(rnp-rnl)*1d6,rho*cp*1000d0/ras,tav]\n';text=text.replace(anchor,anchor+capture,1)
    assert text.replace('module mod_energy16_original_meteo_query','module MOD_meteo').replace(decl,'',1).replace(capture,'',1)==source
    p=output/'original-meteo-query.f90';p.write_text(text,encoding='utf8');paths.append(p)
    p=output/'meteo-driver.f90';p.write_text(harness(),encoding='utf8');paths.append(p)
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    for p in paths:
        cmd=[str(compiler),*flags,'-I',str(output),'-I',str(provider_build/'provider/swap-obj'),'-I',str(provider_build/'provider/ttutil-obj'),'-J',str(output),'-c',str(p)];commands.append(cmd)
        q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/(p.stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,q.stderr
    excluded={Path(p).name for p in metadata['original_main_excluded']};objects=[p for p in sorted((provider_build/'provider/swap-obj').glob('*.o')) if p.name not in excluded]
    binary=output/('meteo.exe' if os.name=='nt' else 'meteo');cmd=[str(compiler),*flags,*map(str,objects),*map(str,sorted(output.glob('*.o'))),str(provider_build/'provider/ttutil-obj/libttutil.a'),'-o',str(binary)];commands.append(cmd)
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=20);(output/'run.stdout').write_bytes(q.stdout);(output/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,(q.stdout,q.stderr)
    rows=q.stdout.decode().splitlines();assert len(rows)==16;reports=[]
    for i in range(0,len(rows),2):
        head=rows[i].split();v=list(map(float,rows[i+1].split()));assert head[0]=='PM' and len(v)==21
        available=head[3]=='T';assert available==(int(head[2])<=2)
        if available:
            assert all(abs(a-b)<=128*2**-52*max(1.,abs(b)) for a,b in zip(v[6:9],v[9:12]))
            assert v[6]>v[0],(v[6],v[0])
        else:assert all(x==0 for x in v[:12])
        reports.append(dict(branch=int(head[1]),case=int(head[2]),available=available,bare=v[:3],original_bare=v[3:6],pond=v[6:9],original_pond=v[9:12],default_ET_and_E16_query_bit_exact=True))
    result=dict(status='ACTUAL_ORIGINAL_POND_PENMAN_AND_EXACT_ADMITTED_DEFAULT_E16_QUERY_PASS',actual_source=git('rev-parse','HEAD').decode().strip(),optimization=opt,compiler_sha256=H(compiler.read_bytes()),commands=commands,source_inverses=inverses,recovered_frozen_provider_identity_verified=True,original_probe_sha256=H(original),original_probe_inverse=True,binary_sha256=H(binary.read_bytes()),original_model_periods_repeated=0,production_units_compiled=2,test_only_original_reference_units=1,exact_parent_units=2,observations=reports,wall_seconds=time.monotonic()-start,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('commands','observations','source_inverses')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--provider-build',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.provider_build.resolve(),a.opt)
