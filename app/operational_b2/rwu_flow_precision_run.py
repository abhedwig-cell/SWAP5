"""Native-init-only exact captured-state RWU numerical-precision component."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
import rwu_flow_precision_patch as patch

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def once(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a))
 return s.replace(a,b,1)
def instrument(s):
 tol='operational_effective_tol2' if 'operational_effective_tol2' in s else 'Tol_2'
 a='   contains\n'
 s=once(s,a,'   public::RWU_micro,test_branch,test_selected_xp,test_last_fun_arg,test_final_fxp\n   integer::test_branch=0\n   real(8)::test_selected_xp=0,test_last_fun_arg=0,test_final_fxp=0\n'+a)
 s=once(s,f'   if (dabs(fxp1) < {tol}) then\n',f'   if (dabs(fxp1) < {tol}) then\n      test_branch=1\n')
 s=once(s,f'   else if (dabs(fxp2) < {tol}) then\n',f'   else if (dabs(fxp2) < {tol}) then\n      test_branch=2\n')
 a=f'      xp  = zbrend2(myFun, xp1, xp2, fxp1, fxp2, {tol})\n';s=once(s,a,'      test_branch=3\n'+a)
 s=once(s,'   ! Final calculations: set return variables \n','   test_selected_xp=xp;test_final_fxp=fxp\n   ! Final calculations: set return variables \n')
 s=once(s,'if (iMicro == 1) then\n   ! initial guess\n','test_last_fun_arg=xp\nif (iMicro == 1) then\n   ! initial guess\n')
 return s

def main():
 ap=argparse.ArgumentParser()
 for name in ['base','snapshot','r2','allocated','proof']:ap.add_argument('--'+name,type=Path,required=True)
 ap.add_argument('--reuse-objects',action='store_true')
 a=ap.parse_args();a.proof.mkdir(exist_ok=True);app=Path(__file__).resolve().parent
 capture=json.loads((a.snapshot/'RECEIPT.json').read_text());assert capture['required_snapshot_coverage']
 assert not capture['timed_out'] and capture['inputs_unchanged'] and all(capture['accepted_prefix_byteexact'].values())
 data={};role=None
 for line in (a.snapshot/'stdout.txt').open():
  if 'RWU12STATE_INPUT_ROLE_NL_MICRO_OPT' in line:
   v=line.split('RWU12STATE_INPUT_ROLE_NL_MICRO_OPT',1)[1].split();role=int(v[0]);data[role]={'NL':int(v[1]),'micro':int(v[2]),'optimal':v[3]}
  if role is not None and 'RWU12STATE_' in line:
   words=line.split();tag=words[0]
   if tag!='RWU12STATE_INPUT_ROLE_NL_MICRO_OPT':data[role][tag]=words[1:]
 assert set(data)=={1,2} and all(v['micro']==1 and v['optimal']=='F' for v in data.values())
 v=data[1];nl=v['NL'];assert data[2]['NL']==nl
 shapes=[int(x) for x in v['RWU12STATE_TABLE_SHAPE']]
 assert shapes==[801,shapes[1],801,shapes[1]] and data[2]['RWU12STATE_TABLE_SHAPE']==v['RWU12STATE_TABLE_SHAPE']
 layers=shapes[1]
 # The used IO recipe printed NL columns although this array is layer-indexed.
 # Retain/compare ONLY the declared valid columns; never consume diagnostic
 # out-of-shape tails. Every physically used table entry is captured here.
 for state in data.values():
  for tag in ['RWU12STATE_MTABLE_DEFINED431','RWU12STATE_KTABLE_DEFINED431']:
   state[tag]=state[tag][:431*layers]
 same=['RWU12STATE_INPUT_DZ','RWU12STATE_INPUT_H','RWU12STATE_INPUT_LRV','RWU12STATE_INPUT_ALPTOT',
  'RWU12STATE_CONTROL','RWU12STATE_FLAGS','RWU12STATE_PARAMETERS','RWU12STATE_MTABLE_DEFINED431','RWU12STATE_KTABLE_DEFINED431']
 assert all(v[tag]==data[2][tag] for tag in same),'captured immutable native inputs differ'
 # Bind public result vectors/donors independently to the preceding exact R2 run.
 donors={};sinks={};current=None
 targets={float(data[k]['RWU12STATE_INPUT_TPOT'][0]):k for k in [1,2]}
 for line in (a.r2/'stdout.txt').open():
  tag='IO12R2_DEFINED_ROOT potential_actual_cmday ed_mms heat_Wm2'
  if tag in line:current=targets.get(float(line.split(tag,1)[1].split()[0]))
  if current is not None:
   for tag,store in [('IO12R2_DEFINED_ROOT_SINK_CMDAY',sinks),('IO12R2_DEFINED_ROOT_DONOR_C',donors)]:
    if tag in line:store[current]=[float(x) for x in line.split(tag,1)[1].split()][:nl]
 assert set(donors)==set(sinks)=={1,2} and donors[1]==donors[2]
 assert all(sinks[k]==[float(x) for x in data[k]['RWU12STATE_OUTPUT_UPW']] for k in [1,2])
 table=[f'{nl} 1 {layers}',*[' '.join(v[t]) for t in ['RWU12STATE_INPUT_DZ','RWU12STATE_INPUT_H','RWU12STATE_INPUT_LRV','RWU12STATE_INPUT_ALPTOT']],
  ' '.join(map(repr,donors[1])),' '.join(data[k]['RWU12STATE_INPUT_TPOT'][0] for k in [1,2]),
  *[' '.join(data[k]['RWU12STATE_OUTPUT_UPW']) for k in [1,2]],
  *[' '.join(v[t]) for t in ['RWU12STATE_CONTROL','RWU12STATE_FLAGS','RWU12STATE_PARAMETERS','RWU12STATE_MTABLE_DEFINED431','RWU12STATE_KTABLE_DEFINED431']]]
 text='\n'.join(table)+'\n';(a.proof/'captured.in').write_text(text)
 build=json.loads((a.base/'BUILD_OPERATIONAL.json').read_text());assert build['source_ref']==capture['source_ref']
 cmd=next(c for c in build['commands'] if '-c'in c and Path(c[c.index('-c')+1]).name.lower()=='rwu_micro.f90')
 original=Path(cmd[cmd.index('-c')+1]);objects=[Path(s.strip('"')) for s in (a.base/'link_objects.rsp').read_text().splitlines() if s.strip()]
 retained=[p for p in objects if p.name.lower() not in ['rwu_micro.o','swap_main.o']];retained_sha={str(p):sha(p) for p in retained}
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'ACTUAL_CAPTURED_NATIVE_INIT_ONLY_NO_FIELD_GO','source_ref':build['source_ref'],
  'capture_receipt_sha256':sha(a.snapshot/'RECEIPT.json'),'R2_receipt_sha256':sha(a.r2/'RECEIPT.json'),
  'captured_input_sha256':sha(a.proof/'captured.in'),'variants':{},'sources':{p.name:sha(p) for p in [Path(__file__),Path(patch.__file__),app/'rwu_flow_precision_driver.f90']},
  'snapshot_table_scope':{'declared_shape':shapes,'valid_defined_rows':431,'valid_layer_columns':layers,
   'discarded_out_of_shape_diagnostic_columns':list(range(layers+1,nl+1)),'no_ignored_physical_inputs':True}}
 for opt in ['O0','O2']:
  report['variants'][opt]={}
  for variant in ['reference','candidate']:
   d=a.allocated/(opt+'-'+variant);reuse=a.reuse_objects and (d/'root.o').exists();d.mkdir(exist_ok=reuse)
   source=d/original.name
   expected=original.read_text()
   if not reuse:
    shutil.copyfile(original,source)
    if variant=='candidate':patch.patch_rwu(source)
    production_sha=sha(source);source.write_text(instrument(source.read_text()))
   else:
    smoke=d/'verify-source.f90';shutil.copyfile(original,smoke)
    if variant=='candidate':patch.patch_rwu(smoke)
    production_sha=sha(smoke);assert instrument(smoke.read_text())==source.read_text()
   cc=list(cmd);cc[cc.index('-O2')]='-'+opt;cc[cc.index('-J')+1]=str(d);cc[cc.index('-c')+1]=str(source);cc[cc.index('-o')+1]=str(d/'root.o');cc[1:1]=['-I',str(d)]
   def run(c,label,cwd=d,child=env,timeout=120):
    cp=subprocess.run(c,cwd=cwd,env=child,capture_output=True,timeout=timeout)
    (cwd/(label+'.stdout')).write_bytes(cp.stdout);(cwd/(label+'.stderr')).write_bytes(cp.stderr)
    if cp.returncode:raise RuntimeError((label,cp.returncode,cp.stdout[-1500:],cp.stderr[-2200:]))
   if not reuse:run(cc,'compile')
   rsp=d/'objects.rsp';rsp.write_text('\n'.join('"'+p.as_posix()+'"' for p in retained)+'\n')
   exe=d/'component.exe';run([build['compiler'],'-'+opt,'-ffree-line-length-none','-I',str(d),'-I',str(a.base/'gnu'),str(app/'rwu_flow_precision_driver.f90'),str(d/'root.o'),'@'+str(rsp),'-o',str(exe)],'link')
   # Original ON must reproduce actual pair BEFORE trying any refined ON.
   for mode in ['ON','OFF'] if variant=='reference' else ['OFF','ON']:
    raw=d/mode;raw.mkdir(exist_ok=reuse)
    for name,value in capture['inputs_sha256'].items():assert sha(a.snapshot/name)==value;shutil.copyfile(a.snapshot/name,raw/name)
    (raw/'captured.in').write_text(text);child=dict(env,SWAP_OPERATIONAL_B2='1' if mode=='ON' else '0',RWU_ASSERT_CAPTURED='1' if variant=='reference' and mode=='ON' else '0')
    run([str(exe)],'native',cwd=raw,child=child,timeout=30)
    stdout=(raw/'native.stdout').read_text();report['variants'][opt][variant+'-'+mode]={'stdout':stdout,'payload_sha256':sha(raw/'physical.dat'),'production_source_sha256':production_sha,'exe_sha256':sha(exe)}
    if variant=='reference' and mode=='ON':assert stdout.count('CAPTURED_SINK_MAXDIFF')==2
  assert report['variants'][opt]['reference-OFF']['payload_sha256']==report['variants'][opt]['candidate-OFF']['payload_sha256']
  (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 assert retained_sha=={str(p):sha(p) for p in retained}
 report['status']='PASS_NATIVE_EXECUTION_QUALITY_REVIEW_REQUIRED';report['actual_field_GO']=False
 (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'receipt':str(a.proof/'RECEIPT.json')}))
if __name__=='__main__':main()
