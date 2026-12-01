"""Build/read exact original TTUTIL double words, independent of Python float."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()


def build(reference,build_root,output,optimization):
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    build_root.mkdir();output.mkdir()
    source=R/'tests/nomacro_drainage/aquifer_exchange29_input_reference.f90'
    library=reference/'build/ttutil-obj/libttutil.a'
    compiler=shutil.which('gfortran');assert compiler and library.is_file()
    executable=build_root/('original_aquifer_reader.exe' if __import__('os').name=='nt' else 'original_aquifer_reader')
    flags=['-'+optimization,'-ffree-line-length-none','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-ffp-contract=off']
    command=[compiler,*flags,str(source),str(library),'-o',str(executable)]
    q=dict(status='RUNNING_ORIGINAL_TTUTIL_AQUIFER_READER_BUILD',actual_source=head,actual_driver_raw_sha256=SHA(source.read_bytes()),compiler_sha256=SHA(Path(compiler).read_bytes()),actual_original_ttutil_library_sha256=SHA(library.read_bytes()),optimization=optimization,command=command,model_days=0)
    child=subprocess.run(command,cwd=build_root,capture_output=True,timeout=60)
    for suffix,raw in [('stdout',child.stdout),('stderr',child.stderr)]:(output/('compile.'+suffix)).write_bytes(raw)
    q['returncode']=child.returncode
    if child.returncode==0:q.update(status='ACTUAL_ORIGINAL_TTUTIL_AQUIFER_INPUT_READER_BUILT_ZERO_MODEL_DAYS',executable=str(executable),executable_sha256=SHA(executable.read_bytes()))
    (output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');child.check_returncode();return q


def read(input_file,oracle,out):
    q=json.loads((oracle/'RESULT.json').read_bytes());executable=Path(q['executable'])
    assert q['status']=='ACTUAL_ORIGINAL_TTUTIL_AQUIFER_INPUT_READER_BUILT_ZERO_MODEL_DAYS'
    assert SHA(executable.read_bytes())==q['executable_sha256']
    driver_path='tests/nomacro_drainage/aquifer_exchange29_input_reference.f90'
    original_git=subprocess.check_output(['git','show',q['actual_source']+':'+driver_path],cwd=R)
    compiled=[raw for raw in {original_git,original_git.replace(b'\n',b'\r\n')} if SHA(raw)==q['actual_driver_raw_sha256']]
    assert len(compiled)==1,'Original compiled driver raw identity not retained'
    current=Path(__file__).with_name('aquifer_exchange29_input_reference.f90').read_bytes()
    assert current.replace(b'\r\n',b'\n')==compiled[0].replace(b'\r\n',b'\n'),'Changed original input-reader driver body'
    out.mkdir();actual=out/'actual_input.swp';actual.write_bytes(input_file.read_bytes());target=out/'original-input-bits.bin'
    child=subprocess.run([str(executable),str(actual.resolve()),str(target.resolve())],cwd=out,capture_output=True,timeout=20)
    for suffix,raw in [('stdout',child.stdout),('stderr',child.stderr)]:(out/('reader.'+suffix)).write_bytes(raw)
    child.check_returncode();assert not child.stderr and b'ACTUAL_ORIGINAL_AQUIFER_INPUT_REFERENCE' in child.stdout
    raw=target.read_bytes();assert len(raw)==40
    (out/'RESULT.json').write_text(json.dumps(dict(actual_original_oracle=q,input_sha256=SHA(actual.read_bytes()),bits_sha256=SHA(raw),bit_comparison_tolerance=0),indent=2),encoding='utf8')
    return raw


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ['reference-work','build-root','output']:p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
    print(build(a.reference_work,a.build_root,a.output,a.optimization)['status'])
