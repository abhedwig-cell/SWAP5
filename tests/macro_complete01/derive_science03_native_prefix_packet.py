"""Fresh native prefix inside the selected complete potential's one ledger.

This composes actual native prefix preparation with the existing independent
high-precision potential/current-window driver. It does not claim that the
potential/current-window driver or the full model is already native.
"""
import json,sys,hashlib
from pathlib import Path
import mpmath as mp
import derive_science03_potential_reference as driver
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
RAW=PREVIOUS.parent/'native-prefix-packet'

def run(opt='O0',cap=20000):
    RAW.mkdir(exist_ok=True);raw=RAW/opt;raw.mkdir(exist_ok=True);cap=int(cap)
    snapshot=raw/('source-'+sha(__file__)+'.py');snapshot.write_bytes(Path(__file__).read_bytes())
    build_path=PREVIOUS.parent/'reversal-prefix-native'/f'{opt}-result.json';build=json.loads(build_path.read_text())
    for field in ('input','executable'):assert sha(build[field])==build[field+'_sha256']
    def prefix(s,input_bytes):
        assert hashlib.sha256(input_bytes).hexdigest()==build['input_sha256']
        i=1
        while (raw/f'native-{opt}-{i:03d}').exists():i+=1
        dest=raw/f'native-{opt}-{i:03d}';dest.mkdir()
        trial=command([build['executable'],build['input'],build['negative'],'direct',str(cap-s.o.work)],dest)
        assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (dest/'own-component.bin').read_bytes()==input_bytes
        t=[line.split() for line in trial['stdout'].splitlines() if line.startswith('PREFIX_NATIVE ')];assert len(t)==1;t=t[0]
        status,paid,panels=map(int,t[1:4]);query,value,error=map(quad,t[4:7])
        record=dict(trial=trial,native_build_record=str(build_path),native_build_sha256=sha(build_path),native_build=build,
            input_sha256=build['input_sha256'],status=status,work=paid,query=str(query),value=str(value),allowance=str(error),panels=panels,
            source=str(snapshot),source_sha256=sha(__file__),original_words_unchanged=True,reference_published=False)
        (dest/'result.json').write_text(json.dumps(record,indent=2)+'\n')
        for _ in range(paid):s.o.pay()
        if status!=1:raise driver.Unsupported('native prefix refusal')
        assert query==3 and panels==4 and error<mp.mpf('2e-15')
        return dict(status='FRESH_NATIVE_PREFIX_PASS',query='3',value=str(value),allowance=str(error),work=paid,
            native=True,input_sha256=build['input_sha256'],record=str(dest/'result.json'),record_sha256=sha(dest/'result.json'))
    driver.RAW=raw;driver.evaluate_prefix_reversal=prefix
    driver.run(cap)
if __name__=='__main__':run(*sys.argv[1:])
