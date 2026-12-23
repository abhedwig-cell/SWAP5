"""Read exact retained69 zero-port frames and current O0/O2; no model replay."""
import argparse,hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];DATA='40d19efc9ede0d23108e6c7fe70444c57f059b77';ARCHIVE='integration/nomacro-science69/RAW/SCIENCE69_LOCAL_LOWER_BOUNDARY_ENERGY_V1.zip';SHA='24acaac1c2fb35b3b2994929edd7dd4c0f685b87619ee721652b82cb75e55aab';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def normalize(raw,n):
    assert len(raw)==8*(80+11*n);value=bytearray(raw);child=224+16*n
    for offset in [32,child+24,child+256]:value[offset:offset+64]=bytes(64)
    return bytes(value)
def main(o0,o2,output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');raw=git('show',DATA+':'+ARCHIVE);assert H(raw)==SHA;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));retained={};current={};models=[]
    for opt,folder in [('O0',o0),('O2',o2)]:
        build=json.loads((folder/'zero/BUILD.json').read_bytes());models.append(build['canonical_compiled_model_source_sha256']);prefix='science69-lower-boundary-'+opt+'-v1/compiled/zero/'
        for name,row in mf['files'].items():
            if not name.startswith(prefix) or not name.endswith('.bin'):continue
            rel=name[len(prefix):];parts=Path(rel).parts
            if parts[0] not in ['N1','N2']:continue
            n=int(parts[0][1:]);old=z.read(row['member']);assert len(old)==row['bytes'] and H(old)==row['sha256'];new=(folder/'zero'/rel).read_bytes();assert normalize(old,n)==normalize(new,n),rel
            retained[opt+'/'+rel]=dict(retained_sha256=H(old),current_sha256=H(new))
    assert models[0]==models[1] and len(retained)==448,len(retained)
    for profile in ['zero','cycle']:
        for n in [1,2]:
            root=o0/profile/('N'+str(n))
            for path in root.rglob('*.bin'):
                raw=path.read_bytes();assert raw==(o2/profile/('N'+str(n))/path.relative_to(root)).read_bytes(),(profile,n,path)
                current[profile+'/N'+str(n)+'/'+path.relative_to(root).as_posix()]=H(raw)
    assert len(current)==556,len(current)
    assert actual==git('rev-parse','HEAD').decode().strip();result=dict(status='ZERO_PORT_RETAINED69_AND_FULL_CURRENT_OPTIMIZATION_PRESERVATION_PASS',actual_reader=actual,retained_data=DATA,retained_archive=ARCHIVE,retained_sha256=SHA,retained_zero_frame_pairs=retained,normalization='Only the three exact64-byte context identities; no physical/magic/version/history normalization',O0_O2_full_native_frame_pairs=current,current_model_sources_exact_between_optimizations=True,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['retained_zero_frame_pairs','O0_O2_full_native_frame_pairs']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--o0',type=Path,required=True);p.add_argument('--o2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.o0,a.o2,a.output)
