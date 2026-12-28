"""Reproduce the two guarded refusals against an existing Andelst O2 water build."""
from pathlib import Path
import sys, subprocess, json, tarfile, tempfile, hashlib
sys.path.insert(0,'app/hybrid_water')
from macro_project import verify_bundle, read_native
def require(test, label):
    if not test:
        raise ValueError(label)
def digest(b):
    return hashlib.sha256(b).hexdigest()
here=Path(__file__).resolve().parent
result=json.loads((here/'MOD34_RESULT.json').read_bytes())
path=here/'MOD34_NATIVE.tar.xz'
require(digest(path.read_bytes())==result['archive_sha256'],'archive digest')
archive=tarfile.open(path)
manifest=json.load(archive.extractfile('manifest.json'))
def member(name):
    value=archive.extractfile(name).read()
    require(digest(value)==manifest[name],name)
    return value
bundle=Path(sys.argv[1]).resolve()
meta,base=verify_bundle(bundle)
native=bundle/'input/native-input'
mat=(native/'material.bin').read_bytes()
require(digest(mat)==result['material_sha256'],'Andelst material')
build=bundle/'native-build'
with tempfile.TemporaryDirectory() as tmp:
    wd=Path(tmp)
    driver=wd/'driver.f90'
    driver.write_bytes(member('solvercarriedO2/driver.f90'))
    rsp=(build/'link.rsp').read_text()
    require(rsp.count(str(build/'290-project_window.o'))==1 and rsp.count(str(base))==1,'project link')
    (wd/'link.rsp').write_text(rsp.replace(str(build/'290-project_window.o'),str(driver)).replace(str(base),str(wd/'window')).replace('-J'+str(build),'-J'+str(wd)))
    subprocess.run(['gfortran','@link.rsp'],cwd=wd,check=True)
    for mode in ('registered','carried'):
        prefix='solver'+mode+'O2/'
        seed=wd/(mode+'.seed')
        seed.write_bytes(member(prefix+'301.bin-initial.bin'))
        require(read_native(seed.read_bytes(),mat)['clock']==300,'origin')
        end=wd/(mode+'.bin')
        run=subprocess.run([str(wd/'window'),str(native),str(seed),str(end),str(meta['project']['material_id']),'301'],cwd=wd,capture_output=True,timeout=20)
        require(run.returncode==1 and not end.exists(),'unexpected endpoint')
        require(run.stdout==member(prefix+'301.log'),'interval history')
        require(Path(str(end)+'-initial.bin').read_bytes()==seed.read_bytes(),'initial import')
        last=Path(str(end)+'-retained.bin').read_bytes()
        require(last==member(prefix+'301.bin-retained.bin'),'retained state')
        expected,=json.loads(member(prefix+'results.json'))
        for i,h in enumerate(expected['checks'],1):
            require(digest(Path(str(end)+'.pre'+str(i)).read_bytes())==digest(Path(str(end)+'.post'+str(i)).read_bytes())==h,'rollback')
        print(mode,'expected refusal reproduced',len(expected['checks']),'checked rollbacks',read_native(last,mat)['clock'])
