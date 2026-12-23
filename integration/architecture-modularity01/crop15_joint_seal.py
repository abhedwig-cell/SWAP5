"""Seal an explicit successful common compiler prefix after a terminal failure.

No compilation, linking, model execution or recovery retry is performed.
Only the old caller's own completed common objects may become dependencies.
"""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SOURCE='src/adapter/mod_crop_soil_n_joint_restart_file.f90'
def main():
 p=argparse.ArgumentParser();p.add_argument('--prefix',type=Path,required=True)
 p.add_argument('--cache-build',type=Path,required=True);a=p.parse_args()
 a.prefix=a.prefix.resolve();common=a.prefix/'common'
 events=json.loads((a.prefix/'EVENTS.json').read_text());assert events[-1]['returncode']!=0
 assert not any(e['physical_native']for e in events),'model prefix reuse is forbidden'
 prepared=json.loads((a.prefix/'prepared/CROP15_JOINT_PREPARED.json').read_text());head=prepared['source_head']
 cache=json.loads((a.cache_build/'BUILD.json').read_text());entries={x['source']:x for x in cache['compile']}
 expected=[f for f in cache['flags']if not f.startswith(('-I','-J'))]+['-I'+str(common),'-J'+str(common)]
 compiled={}
 for event in events:
  if Path(event['cwd'])!=common:continue
  assert event['returncode']==0 and not event['timed_out']
  argv=event['command'];assert argv[1:1+len(expected)]==expected
  assert argv[-4]=='-c'and argv[-2]=='-o'
  source=Path(argv[-3]);obj=Path(argv[-1]);assert obj.parent==common and obj.is_file()
  compiled[source.resolve()]=dict(source_sha256=H(source),object=str(obj),object_sha256=H(obj),command=argv)
 ordered=subprocess.check_output([sys.executable,'-B',R/'tests/support/augment_bartholomeus_backend_sources.py','--all','tests/fsi/fsi04_real_headcalc_stubs.f90',SOURCE],cwd=R,text=True).splitlines()
 records=[]
 def record(key,source):
  retained_info={}
  if source.is_relative_to(R):
   retained=subprocess.check_output(['git','show',head+':'+source.relative_to(R).as_posix()],cwd=R)
   # Git stores LF while this Windows checkout uses CRLF. Bind both exact
   # hashes and permit only this declared line-ending transformation.
   assert retained.replace(b'\r\n',b'\n')==source.read_bytes().replace(b'\r\n',b'\n'),('source drift since original compiler prefix',key)
   retained_info=dict(retained_blob_sha256=hashlib.sha256(retained).hexdigest(),checkout_recipe='Git LF content; checkout CRLF permitted, no other transformation')
  if source.resolve()in compiled:row=compiled[source.resolve()]
  else:
   old=entries[key];assert old['source_sha256']==H(source)
   assert old['command']['argv'][1:1+len(cache['flags'])]==cache['flags']
   assert H(Path(old['object']))==old['object_sha256']
   row=dict(source_sha256=H(source),object=old['object'],object_sha256=old['object_sha256'])
  records.append(dict(key=key,source=str(source),**row,**retained_info))
 for relative in ordered[:-1]:
  source=a.prefix/'prepared/fixture/grid_stubs.f90'if relative=='tests/fsi/fsi04_real_headcalc_stubs.f90'else R/relative
  record(relative,source)
 for source in [R/'src/legacy/b1_10_port/headcalc.f90']+[a.prefix/'prepared/fixture'/(n+'_oracle.f90')for n in ('astro','daily_meteo','crop_germination','initial_owner','task2','preparation','sowing','oxygen','co2')]:record('external/'+source.name,source)
 result=dict(source_head=head,optimization=cache['optimization'],compiler_sha256=cache['compiler_sha256'],flags=[f for f in cache['flags']if not f.startswith(('-I','-J'))],providers=records,module_images={str(p):H(p)for p in common.glob('*.mod')},failed_events_sha256=H(a.prefix/'EVENTS.json'),failed_event=events[-1],prepared_sha256=H(a.prefix/'prepared/CROP15_JOINT_PREPARED.json'),cache_manifest_sha256=H(a.cache_build/'BUILD.json'),scope='Successful common compiler prefix only; zero inherited native execution; immutable explicit dependency')
 target=a.prefix/'COMMON_PREFIX_SEAL.json';assert not target.exists();target.write_text(json.dumps(result,indent=2)+'\n')
 print('CROP15_JOINT_COMMON_COMPILER_PREFIX_SEALED',cache['optimization'],len(records))
if __name__=='__main__':main()
