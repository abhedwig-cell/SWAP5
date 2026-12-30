"""Frozen Git source, native preimage/default/memo word comparison only."""
import argparse,hashlib,json,os,re,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
os.environ['PYTHONDONTWRITEBYTECODE']='1'
SOURCES=['src/process/mod_root_micro_matric_flux_table.f90',
         'src/process/mod_root_micro_de_willigen_process.f90',
         'tests/b2-native/micro_lookup_memo_driver.f90']


def run(out,opt,source_ref,preimage_ref):
    frozen=out/'frozen';frozen.mkdir(exist_ok=False)
    hashes={};files=[]
    for path in SOURCES:
        raw=subprocess.check_output(['git','show',source_ref+':'+path],cwd=ROOT)
        target=frozen/Path(path).name;target.write_bytes(raw);files.append(target)
        hashes[path]=hashlib.sha256(raw).hexdigest()
    old=subprocess.check_output(['git','show',preimage_ref+':'+SOURCES[1]],cwd=ROOT)
    old_module=frozen/'preimage_micro.f90';old_module.write_bytes(old)
    driver=files[2].read_text()
    # Remove ONLY memo controls/counters; input cases, physical native call and
    # physical-word printing remain the identical frozen driver, no copied law.
    golden=driver.replace(' type(micro_lookup_diagnostics_t)::refstats,cachestats\n','')
    golden=golden.replace(',lookup_diagnostics=refstats','')
    for marker in ('MEMO_TOTAL','MEMO_CONTROL'):
        golden,count=re.subn(r'  ?! '+marker+r'_BEGIN\n.*?  ?! '+marker+r'_END\n','',golden,flags=re.S)
        assert count==1,marker
    golden_driver=frozen/'preimage_driver.f90';golden_driver.write_text(golden)
    records={}
    for label,selected in [('preimage',[files[0],old_module,golden_driver]),('candidate',files)]:
        directory=out/label;directory.mkdir();exe=directory/'micro_lookup.exe'
        command=['gfortran','-'+opt,'-ffree-line-length-none','-ffp-contract=off',
                 '-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(p) for p in selected],'-o',str(exe)]
        start=time.perf_counter();build=subprocess.run(command,cwd=directory,capture_output=True,text=True)
        (directory/'compile.stdout').write_text(build.stdout);(directory/'compile.stderr').write_text(build.stderr)
        assert build.returncode==0,build.stderr
        execution=subprocess.run([str(exe)],cwd=directory,capture_output=True,text=True)
        (directory/'stdout.txt').write_text(execution.stdout);(directory/'stderr.txt').write_text(execution.stderr)
        assert execution.returncode==0,(label,execution.stdout,execution.stderr)
        records[label]={'command':command,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),
                        'compile_and_test_wall_s':time.perf_counter()-start,'stdout':execution.stdout}
    words=lambda s:[line for line in s.splitlines() if line.startswith('CASE ')]
    assert words(records['preimage']['stdout'])==words(records['candidate']['stdout'])
    counts=[line for line in records['candidate']['stdout'].splitlines() if line.startswith('COUNTS ')]
    result={'status':'NATIVE_MICRO_LOOKUP_MEMO_WORD_PARITY_PASS','opt':opt,'source_ref':source_ref,
            'preimage_ref':preimage_ref,'source_sha256':hashes,
            'preimage_micro_sha256':hashlib.sha256(old).hexdigest(),'builds':records,
            'physical_case_words':words(records['candidate']['stdout']),'lookup_counts':counts,
            'default_preimage_words_exact':True,'same_exe_reference_memo_words_exact':True,
            'fresh_certificate_counts_exact':True,'scope':'Controlled native component cases only; no application speed/qualification claim'}
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('builds','source_sha256','physical_case_words')},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path)
    p.add_argument('--opt',choices=['O0','O2'],required=True)
    p.add_argument('--source-ref',required=True);p.add_argument('--preimage-ref',required=True)
    a=p.parse_args();run(a.out.resolve(),a.opt,a.source_ref,a.preimage_ref)
