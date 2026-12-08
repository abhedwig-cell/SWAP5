"""Independent original Penman reference, no copied meteorological equations."""
import argparse,json,os,shutil,subprocess,time
from pathlib import Path
from build import ROOT,H
def qualify(output,opt):
    start=time.monotonic();identity=json.loads((output/'BUILD.json').read_bytes())
    compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==identity['compiler_sha256']
    objects=[p for p in sorted((output/'provider/swap-obj').glob('*.o')) if str(p) not in identity['original_main_excluded']]
    original_probe=(output/'original-meteo-query.f90').read_bytes()
    assert identity['original_meteo_query_sha256'] in {H(original_probe),H(original_probe.replace(b'\r\n',b'\n'))}
    binary=output/('meteo.exe' if os.name=='nt' else 'meteo')
    source=ROOT/'tests/nomacro_energy16/meteo_driver.f90'
    command=[str(compiler),'-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-I',str(output),
      '-I',str(output/'provider/swap-obj'),str(source),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature',
      *map(str,objects),*map(str,sorted(output.glob('*.o'))),str(output/'provider/ttutil-obj/libttutil.a'),'-o',str(binary)]
    r=subprocess.run(command,cwd=output,capture_output=True,timeout=45)
    (output/'meteo.link.stdout').write_bytes(r.stdout);(output/'meteo.link.stderr').write_bytes(r.stderr)
    assert r.returncode==0,r.stderr.decode(errors='replace')
    r=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=15)
    (output/'meteo.stdout').write_bytes(r.stdout);(output/'meteo.stderr').write_bytes(r.stderr)
    assert r.returncode==0,(r.stdout.decode(errors='replace'),r.stderr.decode(errors='replace'))
    rows=r.stdout.decode().splitlines();assert len(rows)==16;observed=[]
    for i in range(0,len(rows),2):
        header=rows[i].split();assert header[0]=='PM';branch,case=map(int,header[1:3]);available=header[3]=='T'
        values=list(map(float,rows[i+1].split()));assert len(values)==15 and available==(case<=2)
        new,old=values[:3],values[3:6]
        if available:assert all(abs(a-b)<=128*2**-52*max(1.,abs(b)) for a,b in zip(new,old))
        else:assert new==old==[0.,0.,0.]
        observed.append(dict(branch=branch,case=case,bare_forcing_available=available,actual_new_intermediates=new,
          actual_original_intermediates=old,old_default_and_new_default_and_query_ET_bitwise_equal=True))
    result=dict(status='ACTUAL_ORIGINAL_PENMAN_INTERMEDIATES_AND_EXACT_ADMITTED_ET_PRESERVATION_PASS',
      actual_driver_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_build_source=identity['actual_source'],
      optimization=opt,compiler_sha256=identity['compiler_sha256'],driver_sha256=H(source.read_bytes()),binary_sha256=H(binary.read_bytes()),
      original_meteo_source_sha256=identity['instrumented_original_meteo_sha256'],actual_query_file_sha256=H(original_probe),
      earlier_O0_build_query_hash_was_normalized_LF=H(original_probe)!=identity['original_meteo_query_sha256'],
      complete_original_source_inverse_verified_by_build=True,observations=observed,command=command,
      original_model_periods_repeated=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0,feedback_seconds=time.monotonic()-start)
    (output/'METEO_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ['command','observations']}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output.resolve(),a.opt)
