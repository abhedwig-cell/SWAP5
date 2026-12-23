"""Read exact retained65 and new66 accepted/refused states, no model replay."""
import argparse,hashlib,io,json,struct,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='1c22072a155c2392d136eabf1902944df46742ee'
ARCHIVE='integration/nomacro-science65/RAW/SCIENCE65_FIXED_HISTORY_LOCAL_V2.zip'
SHA='0a73b452b5ac18ebf5bdcf7d0d1b06edf69c73b14e44a051e64b1ea8ae0bdd8b'
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
def normalize(b,n):
 assert len(b)==8*(80+11*n)
 v=bytearray(b);v[:8]=bytes(8)
 child=224+16*n
 for offset in [32,child+24,child+256]:v[offset:offset+64]=bytes(64)
 return bytes(v)
def main(o0,o2,old66,out):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 raw=git('show',DATA+':'+ARCHIVE);assert H(raw)==SHA
 z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 def member(name):
  p=mf['files'][name];b=z.read(p['member']);assert H(b)==p['sha256'] and len(b)==p['bytes'];return b
 images={};comparisons=[]
 def compare(a,b,name,n):
  assert normalize(a,n)==normalize(b,n),name
  images[name]=[H(a),H(b)]
 valid=[f'step-{i}-{s}.bin' for i in range(1,7) for s in ['before','direct','retry','committed','after-stale','water-refused','heat-refused']]+['final.bin','checkpoint.bin']
 for opt,folder in [('O0',o0),('O2',o2)]:
  for mode in ['hot','cold']:
   names=valid if mode=='hot' else [n for n in valid if n.startswith(('step-4-','step-5-','step-6-','final.'))]
   for name in names:
    old='science65-joint-history-v2-'+opt+'-v1/compiled/'+('cold/' if mode=='cold' else '')+name
    b=member(old);a=(folder/'N2'/mode/name).read_bytes();compare(a,b,'retained65/'+opt+'/'+mode+'/'+name,2)
  comparisons.append(dict(scope='Current N2 vs retained qualified65',optimization=opt,normalization='Only parent version magic and the three64-byte context identities; no physical/state/history/clock normalization'))
 for n in [2,4,34]:
  aroot=(o0 if n in [2,4] else o0.parent.parent/'science66-generic-warm-joint-O0-v6/compiled')/('N'+str(n))
  broot=o2/('N'+str(n))
  for p in aroot.rglob('*.bin'):
   b=(broot/p.relative_to(aroot)).read_bytes();a=p.read_bytes();assert a==b,('O0/O2 native mismatch',n,p)
   images['current-O0-O2/N'+str(n)+'/'+p.relative_to(aroot).as_posix()]=[H(a),H(b)]
 for n in [2,4]:
  aroot=o0/('N'+str(n));broot=old66/('N'+str(n))
  for p in aroot.rglob('*.bin'):
   name=p.relative_to(aroot).as_posix()
   if name.split('/')[-1].startswith('native-refusal-'):continue
   compare(p.read_bytes(),(broot/name).read_bytes(),'old66/N'+str(n)+'/'+name,n)
 result=dict(actual_reader=actual,retained_data=DATA,retained_archive=ARCHIVE,retained_sha256=SHA,comparisons=comparisons,
   old_default_N2_retained65_exact_after_only_magic_and_context_ids=True,old_default_N2_N4_prior66_exact_after_only_context_ids=True,
   new_N2_N4_N34_O0_O2_native_bytes_exact=True,all_frame_pairs=images,model_executions=0,compiler_executions=0,
   whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 assert actual==git('rev-parse','HEAD').decode().strip()
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='all_frame_pairs'}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--o0',type=Path,required=True);p.add_argument('--o2',type=Path,required=True);p.add_argument('--old66',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.o0,a.o2,a.old66,a.output)
