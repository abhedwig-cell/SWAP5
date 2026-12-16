"""One corrected query; original compiled callers/negative roles stay genuine."""
import argparse,hashlib,importlib.util,io,json,re,shutil,subprocess,sys,time,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy22.render_interception import correct,source as production_source
spec=importlib.util.spec_from_file_location('energy22_partition_dependencies',Path(__file__).with_name('partition.py'));prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
H=lambda b:hashlib.sha256(b).hexdigest();ORIGINAL_DATA='43048b4af78cc7972be1d42c50ad9bc1678ecdfe'

def rows(body):
    result=[]
    for line in body.decode().splitlines():
        q=line.split();assert q[0]=='PARTITION22' and len(q)==17
        result.append((tuple(map(int,q[1:4])),list(map(float,q[4:])),line))
    return result

def observe(original,fixed,expected,old_defects):
    old=rows(original);new=rows(fixed);assert len(old)==len(new)==expected;reports=[];unchanged=0;defects=0
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float;eps=ex(2**-52)
        for (key,before,old_line),(key2,after,new_line) in zip(old,new):
            assert key==key2
            for i in set(range(13))-{7,8}:assert before[i]==after[i],(key,i)
            small,dt,I,rain,irrig,gross,intercept,net_rain,net_irrig,wet,transp,peva,empreva=after
            assert I==intercept and 0<=I<=gross+irrig and 0<=net_rain<=gross and 0<=net_irrig<=irrig and peva==empreva==0
            incoming=ex((gross+irrig)*dt);soil=ex((net_rain+net_irrig)*dt);loss=ex(intercept*dt);residual=incoming-soil-loss
            limit=min(D('1e-10'),128*eps*(incoming+soil+loss));assert abs(residual)<=limit,(key,str(residual),str(limit))
            old_soil=ex((before[7]+before[8])*before[1]);old_loss=ex(before[6]*before[1]);old_residual=ex((before[5]+before[4])*before[1])-old_soil-old_loss
            old_limit=min(D('1e-10'),128*eps*(incoming+old_soil+old_loss));was_closed=abs(old_residual)<=old_limit
            if was_closed:assert old_line==new_line;unchanged+=1
            else:assert old_line!=new_line;defects+=1
            reports.append(dict(case=key,original_water_residual_cm=str(old_residual),corrected_water_residual_cm=str(residual),fixed_gate_cm=str(limit),original_closed=was_closed,unchanged_original_closed_output=old_line==new_line))
    assert defects==old_defects and unchanged==expected-old_defects
    return reports

def run(output,opt,provided):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'))
    original,provenance=prior.provider(output,compiler,provided)
    raw=subprocess.check_output(['git','cat-file','blob',ORIGINAL_DATA+':integration/nomacro-energy22/RAW/ENERGY22_ORIGINAL_PARTITION_V1.zip'],cwd=ROOT);assert H(raw)=='a3d7b289af0f4a13f7f2d4ff24f65733654b10869da0acfb92a0e57166e08588'
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;prefix='local/'+opt+'/'
    old_report=json.loads(z.read(prefix+'RESULT.json'));assert old_report['compiler_sha256']==H(compiler.read_bytes()) and old_report['optimization']==opt
    old_query=z.read(prefix+'original_meteo_query.f90');assert H(old_query)==old_report['original_query_inverse']['query_sha256']
    query,inverse=correct(old_query.decode());(output/'corrected_meteo_query.f90').write_bytes(query.encode())
    production,production_inverse=production_source();(output/'corrected_production_meteo.f90').write_bytes(production)
    assert inverse['changes']==production_inverse['changes']
    for name in ('partition_driver.o','original_meteo_query.o','mod_energy22_original_meteo.mod'):(output/name).write_bytes(z.read(prefix+name))
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    def command(cmd,label):
        commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr)
        return q.stdout
    includes=['-I',str(output),'-I',str(original/'swap-obj'),'-I',str(original/'ttutil-obj'),'-J',str(output)]
    command([str(compiler),*flags,*includes,'-c',str(output/'corrected_meteo_query.f90')],'compile-corrected-query')
    command([str(compiler),'-O0',*flags[1:],*includes,'-c',str(ROOT/'tests/nomacro_energy22/tiny_partition_driver.f90')],'compile-neutral-tiny-caller')
    objects=sorted((original/'swap-obj').glob('*.o'));symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,objects)]).decode();mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1;objects=[p for p in objects if str(p) not in mains]
    def linked(name,caller,query):
        binary=output/(name+'.exe');command([str(compiler),*flags,*map(str,objects),str(query),str(caller),str(original/'ttutil-obj/libttutil.a'),'-o',str(binary)],'link-'+name)
        return command([str(binary)],'run-'+name)
    fixed=linked('corrected-old-caller',output/'partition_driver.o',output/'corrected_meteo_query.o')
    observations=observe(z.read(prefix+'run.stdout'),fixed,42,12)
    tiny_original=linked('original-new-tiny-caller',output/'tiny_partition_driver.o',output/'original_meteo_query.o')
    tiny_fixed=linked('corrected-same-tiny-caller',output/'tiny_partition_driver.o',output/'corrected_meteo_query.o')
    tiny=observe(tiny_original,tiny_fixed,18,8)
    result=dict(status='CONTROLLED_INSTANTANEOUS_INTERCEPTION_TWO_GUARD_CORRECTION_ALL_60_WATER_PARTITIONS_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,compiler_sha256=H(compiler.read_bytes()),original_negative_data=ORIGINAL_DATA,original_negative_sha256=H(raw),original_reference_42_cases_reexecuted=False,old_caller_object_sha256=H((output/'partition_driver.o').read_bytes()),new_tiny_caller_object_sha256=H((output/'tiny_partition_driver.o').read_bytes()),one_actual_tiny_caller_object_linked_to_original_and_corrected=True,original_query_object_recompiled=False,corrected_numeric_query_units_compiled=1,new_neutral_driver_units_compiled=1,old_original_caller_units_recompiled=0,original_legacy_production_units_recompiled=0,old_closed_control_outputs_unchanged=40,original_unclosed_control_findings_preserved=20,corrected_controls=60,observations=observations,tiny_gross_observations=tiny,source_inverse=inverse,production_source_inverse=production_inverse,original_provider=provenance,original_project_periods_executed=0,whole_energy22_qualified=False,whole_Gash_or_Braden_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('observations','tiny_gross_observations','source_inverse','production_source_inverse','original_provider')}));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-build',type=Path,required=True);a=p.parse_args();run(a.output.resolve(),a.opt,a.provider_build)
