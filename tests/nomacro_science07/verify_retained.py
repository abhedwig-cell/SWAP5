"""Independently read real Git capsule bytes and original optimization baselines."""
from pathlib import Path
import argparse,hashlib,io,json,re,subprocess,zipfile
from local_read import richards,control
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='fffd066361d6cd2621e82354d119f16c286803f3';P='integration/nomacro-science07/'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def native(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:return {n:z.read(n) for n in ['result.end','macro.bin']}
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();raw=git('cat-file','blob',DATA+':'+P+'SCIENCE07_ORIGINAL_LOCAL_RESIDUAL_ENERGY_AND_INTERNAL_REFUSAL_RAW_V1.zip');assert H(raw)=='0bc7e5819bdbdc1cba68cd11abecc2b85ac9f9c4c30e084ee35a53849aba460d'
 results=[]
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None;m=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(m['files'])|{'MANIFEST.json'}
  for name,pin in m['files'].items():
   body=z.read(name);assert len(body)==pin['bytes'] and H(body)==pin['sha256']
  for opt,attempt in [('O0','v4'),('O2','v2')]:
   custody=json.loads(z.read(opt+'/RETAINED_MEMBERS.json'));old=git('cat-file','blob',custody['archive_ref']);assert H(old)==custody['archive_sha256']
   prefix='actual-roles/release06-clean-matrix-Windows-O0-v1/proof/hupsel' if opt=='O0' else 'actual-generic'
   with zipfile.ZipFile(io.BytesIO(old)) as original:
    original_head=(prefix+'-build/headcalc.f90' if opt=='O0' else prefix+'-build/bundle/headcalc.f90')
    old_head=original.read(original_head).decode('cp1252').replace('\r\n','\n')
    observed=z.read(opt+'/observed-'+opt+'-'+attempt+'/headcalc.f90').decode('cp1252').replace('\r\n','\n')
    assert re.sub(r'! SCIENCE07 OBSERVER BEGIN\n.*?! SCIENCE07 OBSERVER END\n','',observed,flags=re.S)==old_head
    oldrows=[json.loads(line) for line in original.read(prefix+'-full/daily.jsonl').splitlines()][:2]
    current=[json.loads(line) for line in z.read(opt+'/'+opt+'-control-'+attempt+'/daily.jsonl').splitlines()]
    physical=lambda rows:[{k:v for k,v in row.items() if k not in ('column','revision')} for row in rows]
    assert physical(oldrows)==physical(current)
    assert native(original.read(prefix+'-prefix/accepted-column-1-day-2.zip'))==native(z.read(opt+'/'+opt+'-control-'+attempt+'/accepted-column-1-day-2.zip'))
   modes={}
   for mode in ['control','forced']:
    body=z.read(opt+'/'+opt+'-'+mode+'-'+attempt+'/original/science07-richards.txt');modes[mode]=dict(**richards(body),reader_control=control(body))
   folder=opt+'/'+opt+'-forced-'+attempt+'/original/';after=next(n for n in z.namelist() if n.startswith(folder+'science07-after-'));before=after.replace('science07-after-','science07-before-');assert z.read(before)==z.read(after)
   rejected=z.read(folder+'science07-rejected-trial.txt').decode().splitlines();assert any(float(line.split()[4])>0 or float(line.split()[5])>0 for line in rejected)
   results.append(dict(optimization=opt,original_source_operations_inverse_exact=True,all_original_daily_physical_fields_exact=True,full_native_result_end_macro_bin_control_exact_to_original_prefix=True,inner_before_after_native_exact=True,native_bytes=len(z.read(before)),actual_dirty_trial_observed=True,modes=modes))
 q=dict(status='GIT_RAW_CAPSULE_ALL_MEMBERS_ORIGINAL_SOURCES_FULL_NATIVE_AND_INDEPENDENT_LOCAL_LAWS_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),data_commit=DATA,archive_sha256=H(raw),members=len(m['files'])+1,contexts=results,model_executions=0,compiler_executions=0,global_scientific_equivalence='NOT_QUALIFIED',full_energy_balance_complete=False)
 a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(q['status'],q['members'],'members')
if __name__=='__main__':main()
