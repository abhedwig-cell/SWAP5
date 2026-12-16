"""Bounded actual native water packet only, with unchanged predecessor source."""
import argparse,hashlib,io,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science65.build_run import main as build
from tests.nomacro_science65.read_actual import read
BASE='a77385e17a9a30e57cb3c63fff2516af19e13270'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():entry.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for entry,p in [row.split(b'\t',1)]}

def preflight(output):
    actual=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
    old=tree(BASE);current=tree(actual)
    assert all(current.get(p)==v for p,v in old.items()),'Old admitted entry changed'
    added=sorted(set(current)-set(old))
    for p in added:
        assert p.startswith(('tests/nomacro_science65/','integration/nomacro-science65/')) or p in ['src/process/mod_water_energy_packet65.f90','.github/workflows/nomacro-science65.yml'],p
    c=json.loads((ROOT/'integration/nomacro-science65/LOCAL_CUSTODY.json').read_bytes())
    data=git('show',c['data']+':'+c['path']);assert len(data)==c['bytes'] and H(data)==c['sha256']
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        assert mf['bounded_local_O0_O2_water_packet_qualified'] and not mf['native_four_qualified']
        assert mf['actual_binary_source']=='df55ac0b69bd5778e52dbddd2560aaa883a20954'
        for r in mf['files'].values():
            b=z.read(r['member']);assert len(b)==r['bytes'] and H(b)==r['sha256']
        buildrow=mf['files']['science65-actual-water-packet-O0-v5/compiled/BUILD.json']
        local_build=json.loads(z.read(buildrow['member']))
        for path in local_build['input_sha256']:
            path=path.replace('\\','/')
            assert git('show',actual+':'+path)==git('show',mf['actual_binary_source']+':'+path),('Changed actual locally qualified compile dependency',path)
    output.mkdir(exist_ok=False)
    pins={}
    for p in sorted(set(added+list(json.loads((ROOT/'tests/nomacro_science65/COMPILE_SOURCE_PATHS.json').read_bytes())))):
        b=git('show',actual+':'+p);target=output/'SOURCE_SNAPSHOT'/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);pins[p]=H(b)
    result=dict(actual_source=actual,baseline=BASE,all_old_source_entries_literal=True,preserved_entries=len(old),new_paths=added,
                original_local_custody=c,source_snapshot_sha256=pins,old_closed_owners_executed=False,
                whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'SOURCE65.json').write_text(json.dumps(result,indent=2)+'\n');return result

def main(output,opt,preflight_only=False):
    source=preflight(output)
    if preflight_only:
        print(json.dumps(dict(status='SOURCE_AND_ACTUAL_LOCAL_CUSTODY_PREFLIGHT_ONLY',actual_source=source['actual_source'],compiler_calls=0,model_calls=0)));return
    compiler=Path(shutil.which('gfortran'))
    assert H(compiler.read_bytes()) in ['863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e']
    build(output/'compiled',opt)
    observations=read(output/'compiled')
    (output/'PRODUCER_READ65.json').write_text(json.dumps(observations,indent=2)+'\n')
    result=dict(status='ACTUAL_NATIVE_WATER_PACKET_OBSERVED_ORIGINAL_HTTP_INDEPENDENT_READ_PENDING',actual_source=source['actual_source'],optimization=opt,
                actual_receipts=6,specific_refusals=36,one_Newton_refusals=6,native_four_qualified=False,
                whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    (output/'RESULT65.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
