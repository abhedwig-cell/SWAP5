"""Observe real original interception routing at its small threshold, no periods."""
import argparse,hashlib,importlib.util,io,json,re,shutil,subprocess,time,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';H=lambda b:hashlib.sha256(b).hexdigest()

def query_source():
    b=subprocess.check_output(['git','cat-file','blob',BASE+':reference/swap-4.3.1/source-archives/SWAP.ZIP'],cwd=ROOT)
    assert H(b)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    original=zipfile.ZipFile(io.BytesIO(b)).read('SWAP/MOD_meteo.f90')
    source=original.decode().replace('\r\n','\n');text=source
    old='module MOD_meteo';new='module mod_energy22_original_meteo';count=text.count(old);assert count in (1,2)
    text=text.replace(old,new)
    anchor='public :: arad, atmn, atmx, ahum, awin, aetr, arai, ext_meteo, sw_meteo\n'
    extra='public :: ProcessMeteoDT, eintc\n';assert text.count(anchor)==1;text=text.replace(anchor,anchor+extra,1)
    assert text.replace(extra,'',1).replace(new,old)==source
    return text.encode(),dict(original_archive_sha256=H(b),original_member='SWAP/MOD_meteo.f90',original_sha256=H(original),original_normalized_sha256=H(source.encode()),query_sha256=H(text.encode()),changes=[dict(old=old,new=new,count=count),dict(old=anchor,new=anchor+extra,count=1)],complete_inverse=True,all_original_numerical_statements_literal=True,role='Test-only original namespace and public visibility; actual timestep routing and original reduceva, no formula replacement')

def provider(output,compiler,provided=None):
    if provided and (provided.resolve().parent/'PREPARED.json').is_file():
        supplied=provided.resolve();prepared=json.loads((supplied.parent/'PREPARED.json').read_bytes())
        assert prepared['toolchain']['gfortran']['sha256']==H(compiler.read_bytes())
        pins={}
        for folder in ('swap-obj','ttutil-obj'):
            for p in (supplied/folder).iterdir():
                if p.suffix.lower() not in ('.o','.mod','.a'):continue
                relative=p.relative_to(supplied).as_posix();assert H(p.read_bytes())==prepared['provider_files']['build/'+relative];pins[relative]=H(p.read_bytes())
        return supplied,dict(role='Exact current coherent original provider, no new legacy compilation by this probe',prepared_sha256=H((supplied.parent/'PREPARED.json').read_bytes()),compiler_sha256=H(compiler.read_bytes()),members=pins)
    spec=importlib.util.spec_from_file_location('energy22_old_original_provider',ROOT/'tests/nomacro_energy16/build.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    z,manifest,prefix,parent,provenance=old.provider_archive('O2',False)
    assert H(compiler.read_bytes())==parent['identity']['compiler_sha256'],'Use exact compatible original .mod/.o bytes or a freshly prepared coherent provider'
    prefix+='build/';pins={};destination=provided.resolve() if provided else output/'provider'
    if not provided:destination.mkdir()
    for name in z.namelist():
        if name.startswith(prefix) and name.endswith(('.o','.mod','.a')):
            b=z.read(name);assert H(b)==manifest[name]['sha256'];relative=name.removeprefix(prefix);p=destination/relative
            if provided:assert p.read_bytes()==b
            else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
            pins[relative]=H(b)
    return destination,dict(role='Recovered original O2 provider bytes, not a projected BUILD/qualification',original_provenance=provenance,original_flags=parent['identity']['donor_flags'],compiler_sha256=H(compiler.read_bytes()),members=pins,original_model_periods_repeated=0,original_legacy_compiler_executions=0)

def observe(body):
    rows=[];seen=set();defects=0
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float;eps=ex(2**-52)
        for line in body.decode().splitlines():
            fields=line.split();assert fields[0]=='PARTITION22' and len(fields)==17
            inter,mode,k=map(int,fields[1:4]);v=list(map(float,fields[4:]));small,dt,upstream,rain,irrig,gross,intercept,net_rain,net_irrig,wet,transp,peva,empreva=v
            assert inter in (1,2) and mode in (0,1,2) and 1<=k<=7 and (inter,mode,k) not in seen;seen.add((inter,mode,k))
            assert small==1e-6 and dt==.01 and rain==gross==.01 and intercept==upstream and peva==empreva==0
            assert irrig==(0. if mode==0 else .005) and 0<=intercept<=gross and net_rain>=0 and net_irrig>=0
            incoming=ex((gross+irrig)*dt);soil=ex((net_rain+net_irrig)*dt);outgoing=ex(intercept*dt)
            residual=incoming-soil-outgoing;limit=min(D('1e-10'),128*eps*(incoming+soil+outgoing))
            expected_defect=0<intercept<small;assert (abs(residual)>limit)==expected_defect
            if expected_defect:assert net_rain==gross and net_irrig==irrig and residual==-outgoing
            defects+=expected_defect
            rows.append(dict(interception_law=inter,irrigation_mode=mode,case=k,original_input_values=v,original_rate_threshold_cm_day=small,original_returned_flux_partition_closed=not expected_defect,independent_volume_residual_cm=str(residual),fixed_volume_gate_cm=str(limit),ignored_interception_volume_cm=str(outgoing if expected_defect else D(0)),latent_energy_scale_J_cm2=str(D(2501)*outgoing),latent_scale_is_not_an_actual_full_energy_residual=True))
    assert len(rows)==len(seen)==42 and defects==12
    return rows

def run(output,opt,provided=None):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();changed=subprocess.check_output(['git','diff','--name-only',BASE,source],cwd=ROOT).decode().splitlines()
    assert changed and all(p.startswith(('tests/nomacro_energy22/','integration/nomacro-energy22/')) for p in changed)
    output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'));original,provenance=provider(output,compiler,provided)
    query,inverse=query_source();(output/'original_meteo_query.f90').write_bytes(query);(output/'SOURCE_INVERSE.json').write_text(json.dumps(inverse,indent=2)+'\n',encoding='utf8')
    objects=sorted((original/'swap-obj').glob('*.o'));symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,objects)]).decode()
    mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1;objects=[p for p in objects if str(p) not in mains]
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    for path in (output/'original_meteo_query.f90',ROOT/'tests/nomacro_energy22/partition_driver.f90'):
        cmd=[str(compiler),*flags,'-I',str(output),'-I',str(original/'swap-obj'),'-I',str(original/'ttutil-obj'),'-J',str(output),'-c',str(path)];commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(path.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(path,q.stderr)
    binary=output/'partition.exe';cmd=[str(compiler),*flags,*map(str,objects),str(output/'original_meteo_query.o'),str(output/'partition_driver.o'),str(original/'ttutil-obj/libttutil.a'),'-o',str(binary)];commands.append(cmd)
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf8');q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=15);(output/'run.stdout').write_bytes(q.stdout);(output/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,(q.stdout,q.stderr)
    observations=observe(q.stdout);result=dict(status='ACTUAL_ORIGINAL_INTERCEPTION_SMALL_FLOOR_WATER_PARTITION_DEFECT_REPRODUCED',actual_source=source,optimization=opt,compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],original_provider=provenance,original_query_inverse=inverse,observations=observations,original_controls=42,original_unclosed_partition_controls=12,original_closed_partition_controls=30,test_only_original_numeric_query_units_compiled=1,test_driver_units_compiled=1,production_legacy_units_recompiled=0,original_model_periods_executed=0,upstream_interception_is_explicit_manufactured_input=True,whole_Gash_or_Braden_application_qualified=False,whole_energy22_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,binary_sha256=H(binary.read_bytes()),wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('observations','original_provider','original_query_inverse')}));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-build',type=Path);a=p.parse_args();run(a.output.resolve(),a.opt,a.provider_build)
