"""Bounded real public default-path preservation after the explicit material seam."""
import argparse,hashlib,importlib.util,io,json,os,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--label',default='public001');p.add_argument('--reuse-record',type=Path);a=p.parse_args();work=a.root.resolve();ev=work/'macro-general07-evidence';build=work/('macro-general07-'+a.opt);out=ev/(a.label+'-'+a.opt);out.mkdir()
prior=json.loads((ev/('material001-'+a.opt)/'RESULT.json').read_text());assert prior['complete']
reuse=dict(compiler_sha256=prior['compiler_sha256'],optimization=prior['optimization'],flags=prior['flags'],compile=prior['objects'],source_head=prior['source_commit'],role='Verified object/module reuse translation; not a new producer or execution')
if a.reuse_record:
 reuse=json.loads(a.reuse_record.read_text());reuse['role']='Explicit verified successful partial object reuse; original failed build is retained, no old execution rebound'
(out/'REUSE.json').write_text(json.dumps(reuse,indent=2)+'\n')
r=dict(scope='Fresh existing public default route only, original Andelst startup/cold; not full-period replay or general input admission',optimization=a.opt,source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),commands=[],complete=False)
def persist():(out/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
def run(label,args):
 argv=[sys.executable,'-B',*map(str,args)];q=subprocess.run(argv,cwd=ROOT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','GIT_NO_LAZY_FETCH':'1'},capture_output=True);(out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr);r['commands'].append(dict(argv=argv,returncode=q.returncode));persist();assert q.returncode==0,(label,q.stderr.decode(errors='replace')[-2500:])
launcher=ROOT/'tools/solute/run_water.py';bundle=build/a.label
run('build',[launcher,'--macro-v5-water','--build-only','--input',ROOT/'reference/swap-4.3.1/projects/3.macroporeflow','--output',bundle,'--kernel-opt',a.opt,'--reuse-record',out/'REUSE.json'])
run('startup',[launcher,'--macro-v5-water','--build-bundle',bundle,'--output',out/'hot','--days','3','--checkpoint-at','2'])
run('cold',[launcher,'--macro-v5-water','--build-bundle',bundle,'--output',out/'cold','--days','3','--restart',out/'hot/accepted-day-2.zip'])
assert(out/'hot/day-0003/native.bin').read_bytes()==(out/'cold/day-0003/native.bin').read_bytes()
assert(out/'hot/daily.csv').read_bytes()==(out/'cold/daily.csv').read_bytes()
spec=importlib.util.spec_from_file_location('raw',ROOT/'tests/macro_release06/data.py');raw=importlib.util.module_from_spec(spec);spec.loader.exec_module(raw);e=raw.Evidence();observed=[]
if os.name=='nt':
 old=lambda name:e.read('evidence/'+a.opt+'-initial006/'+name)
else:
 http=zipfile.ZipFile(io.BytesIO(e.read('evidence/ubuntu481-'+a.opt+'/artifact.zip')))
 old=lambda name:http.read('macro-release06-evidence/public-run/'+name)
for day in(1,2,3):
 name=f'day-{day:04d}/native.bin';body=(out/'hot'/name).read_bytes();assert body==old(name);observed.append(dict(day=day,sha256=H(body)))
assert(out/'hot/daily.csv').read_bytes().splitlines()==old('daily.csv').splitlines()[:4]
for label in('hot','cold'):
 result=json.loads((out/label/'RESULT.json').read_text());assert result['accepted_day']==3 and all(c['returncode']==0 and not c['censored']and c['seconds']<=20 and c['limit_seconds']==20 for c in result['day_routes'])
r.update(complete=True,original_first_three_native_and_history_exact=True,own_cold_native_and_complete_history_exact=True,native_days=observed,original_data=raw.DATA,public_general_mapping_qualified=False);persist();print(json.dumps(r))
