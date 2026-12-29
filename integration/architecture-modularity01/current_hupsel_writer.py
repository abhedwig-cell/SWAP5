"""Current Hupsel writer probe. Fresh matching own-build day 525. No historic verdict inherited."""
import argparse,hashlib,json,sys,subprocess,tarfile,struct,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for name in ['build','compiler','output']:p.add_argument('--'+name,required=True,type=Path)
a=p.parse_args()
sys.path.insert(0,str(Path.cwd()/'tests/dataqual15_hupsel'))
import production_diagnostic_native as d,film_rotation as rot
git=lambda *args:subprocess.check_output(['git',*args],text=True).strip()
b=a.build.resolve();out=a.output.resolve()
r=json.loads((b/'BUILD.json').read_bytes())
assert r['candidate']==git('rev-parse','HEAD') and not git('status','--porcelain')
assert r['build_mode']=='clean-source' and r['reuse_candidate'] is None
exe=b/'swap5_hupsel_germination'
manifest=json.loads((d.BASE/'PRESSURE_DIAGNOSTIC_INPUTS_20261104.json').read_bytes())
archive=d.BASE/'PRESSURE_DIAGNOSTIC_INPUTS_20261104.tar.xz'
assert d.sha(archive)==manifest['archive_sha256']
out.mkdir()
inputs=out/'inputs';inputs.mkdir()
with tarfile.open(archive)as t:
 assert sorted(t.getnames())==sorted(manifest['files_sha256'])
 t.extractall(inputs,filter='data')
for name,h in manifest['files_sha256'].items():assert d.sha(inputs/name)==h
probe=d.writer_build(b,out/'writer-build',a.compiler)
d.measure(exe,probe,inputs,out/'publication')
d.app_refusals(exe,out/'publication/continuous2',out/'app-refusals')
print('Day two exact, writer and application controls complete',flush=True)
case=rot.execute(exe,inputs,out/'fresh525',525)
ck=case/'checkpoint.bin';before=d.sha(ck)
assert struct.unpack_from('=d',ck.read_bytes(),8)[0]==525
print('Day 525',before,flush=True)
d.nested(b,case,ck,out/'nested')
assert d.sha(ck)==before
nested=json.loads((out/'nested/S5HR4_RESULT.json').read_bytes())
app=json.loads((out/'app-refusals/RESULT.json').read_bytes())
m=json.loads((out/'publication/RESULT.json').read_bytes())
assert len(app['events'])==11 and len(nested['events'])==37
assert sum(e['reached_post_read_boundary']for e in nested['events'])==1
assert all(e['status']=='PASS' for e in nested['events'])
assert not git('status','--porcelain')
report=dict(head=r['candidate'],tree=git('rev-parse','HEAD^{tree}'),compiler=r['compiler'],optimization=next(k for k in r['flags'] if k in ['-O0','-O2']),executable=d.sha(exe),archive=d.sha(archive),clean_source_count=len(r['source_sha256']),historical_input_count=len(r['original_input_sources_sha256']),cold_day525=before,strict_day2=m['checkpoint_sha256'],day2_restart=m['strict_restart_exact'],probe=m['probe_executable_sha256'],writer_refusals=m['finite_writer_refusals'],application=[e['case']for e in app['events']],day525=[{k:e[k] for k in ['case','status','returncode','reached_post_read_boundary','checkpoint_sha256']} for e in nested['events']],scientific_equivalence=False,prior_build_codec_qualification=False)
(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print('Fresh current owner controls complete')
