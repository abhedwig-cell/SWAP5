"""Portable research checkpoint for the separately identified MOD40 trajectory.
Never import this capsule into the public adapter. All source and packet
identities must match in a newly built bundle before the next day is attempted.
"""
import argparse,hashlib,json,math,zipfile,sys
from pathlib import Path
from run40 import build,run_day,read_native,require,digest,project
H=lambda b:hashlib.sha256(b).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def code_identity(bundle):
 a=load(bundle/'APPLICATION.json')
 return dict(optimization=a['build']['optimization'],compiler_sha256=a['build']['compiler_sha256'],
             sources={r['source']:r['source_sha256'] for r in a['build']['compile']},
             host_sources=a['host_sources'],original_inputs=a['project']['original_inputs'])
def operator_identity(binding):
 return {k:binding[k]for k in ('physical_operator','material_id','public_material_id','optimization','driver','exchange','inputs')}
def validate(rows,end,mat):
 require(rows and all(r['day']==i for i,r in enumerate(rows,1)),'Noncontiguous accepted days')
 require(all(a['final']==b['initial']for a,b in zip(rows,rows[1:])),'Broken native chain')
 require(all(abs(r['residual_cm'])<=1e-9 and 0<=r['maximum_child_component_residual_cm']<=1e-10 for r in rows),'Daily balances')
 require(abs(math.fsum(r['residual_cm']for r in rows))<=1e-9,'Cumulative residual')
 for i,r in enumerate(rows):
  a,b=r['stocks_start_cm'],r['stocks_cm']
  if i:require(a==rows[i-1]['stocks_cm'],'Interrupted inventory chain')
  project.check_components(r['components_cm'],a,b,r['maximum_child_component_residual_cm'])
  residual=math.fsum([sum(b),-sum(a),-r['external_in_cm'],r['external_out_cm']])
  require(abs(residual)<=1e-9 and abs(residual-r['residual_cm'])<=1e-10,'Independent daily balance')
 require(abs(math.fsum([sum(rows[-1]['stocks_cm']),-sum(rows[0]['stocks_start_cm']),-math.fsum(r['external_in_cm']for r in rows),math.fsum(r['external_out_cm']for r in rows)]))<=1e-9,'Independent cumulative balance')
 s=read_native(end,mat)
 require(s['clock']==len(rows)and H(end)==rows[-1]['final']and s['stocks_cm']==rows[-1]['stocks_cm'],'Final native owner')
def seal(bundle,work,out,day=None):
 binding=load(work/'binding.json');records=[json.loads(line)for line in (work/'accepted.jsonl').read_text().splitlines()if line.strip()]
 rows=records[:day] if day is not None else records
 require(rows and (day is None or day==len(rows)),'Requested checkpoint unavailable')
 n=len(rows);end=(work/f'day-{n:04d}'/'candidate.bin').read_bytes();mat=(work/'input/native-input/material.bin').read_bytes()
 for r in rows:
  if 'stocks_start_cm' not in r:
   origin=(work/f"day-{r['day']:04d}"/'candidate.bin-initial.bin').read_bytes()
   require(H(origin)==r['initial'],'Origin bytes differ')
   r['stocks_start_cm']=read_native(origin,mat)['stocks_cm']
 validate(rows,end,mat)
 raw=''.join(json.dumps(r,allow_nan=False)+'\n'for r in rows).encode()
 manifest=dict(schema='MOD40-resume/1',source_identity=code_identity(bundle),operator_identity=operator_identity(binding),day=n,seed_sha256=H(end),history_sha256=H(raw))
 with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  z.writestr('manifest.json',json.dumps(manifest,sort_keys=True));z.writestr('accepted.jsonl',raw);z.writestr('native.bin',end)
 print('sealed',n,digest(out),flush=True)
def resume(bundle,work,capsule,last):
 with zipfile.ZipFile(capsule)as z:
  require(set(z.namelist())=={'manifest.json','accepted.jsonl','native.bin'},'Unexpected checkpoint members')
  manifest=json.loads(z.read('manifest.json'));raw=z.read('accepted.jsonl');rows=[json.loads(l)for l in raw.splitlines()];end=z.read('native.bin')
 require(manifest['schema']=='MOD40-resume/1'and manifest['source_identity']==code_identity(bundle),'Source/compiler surface changed')
 require(manifest['day']==len(rows)and manifest['seed_sha256']==H(end)and manifest['history_sha256']==H(raw)and len(rows)<last<=481,'Wrong restart day or seed')
 work=project.new_output(work,bundle,capsule);work.mkdir(parents=True)
 binding=build(bundle,work);require(operator_identity(binding)==manifest['operator_identity'],'Physical operator or prepared input changed')
 validate(rows,end,(work/'input/native-input/material.bin').read_bytes())
 (work/'accepted.jsonl').write_bytes(raw)
 d=work/f'day-{len(rows):04d}';d.mkdir();seed=d/'candidate.bin';seed.write_bytes(end)
 for day in range(len(rows)+1,last+1):
  seed=run_day(work,binding,day,seed);print(day,digest(seed),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('seal','resume'));p.add_argument('bundle',type=Path);p.add_argument('work',type=Path);p.add_argument('capsule',type=Path);p.add_argument('--day',type=int);a=p.parse_args()
 if a.mode=='seal':seal(a.bundle.resolve(),a.work.resolve(),a.capsule.resolve(),a.day)
 else:require(a.day is not None,'Resume requires last day');resume(a.bundle.resolve(),a.work.resolve(),a.capsule.resolve(),a.day)
