"""Read current native evidence independently; never execute the model."""
import argparse,hashlib,importlib.util,io,json,os,re,struct,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--result',type=Path,required=True);a=p.parse_args();d=a.result;r=json.loads((d/'result.json').read_text())
 assert r['qualification']=='LOCAL_FULL_WET_DAY_AND_OWN_COLD_PASS'
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 raw=subprocess.check_output(['git','show','HEAD:integration/macro-wet12/CACHED_RAW.zip'],cwd=ROOT,env=env)
 assert H(raw)=='9bbf1d0fc4a1ae5b4fe3d0f52aee071685672add29caddd1a1cecdf30ca2e583'
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  bodies={}
  for row in json.loads(z.read('manifest.json'))['files']:
   b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['path']]=b
 material=bodies['O0-build004/input/material.bin']
 spec=importlib.util.spec_from_file_location('reader',ROOT/'tests/macro_window09/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
 natives={};cross_host={}
 for name,reported in r['native_files'].items():
  b=(d/name).read_bytes();assert H(b)==reported['sha256'];decoded=reader.read_native(d/name,material);assert decoded==reported
  old=bodies['O0-cached/'+name];assert len(b)==len(old)
  # Standard codec promises exact same-platform continuation. Cross-host byte
  # equality is an additional observation, never a substituted physical test.
  n=(len(b)-4)//8;q=struct.unpack('<'+'q'*n,b[:-4]);oq=struct.unpack('<'+'q'*n,old[:-4]);v=struct.unpack('<'+'d'*n,b[:-4]);ov=struct.unpack('<'+'d'*n,old[:-4])
  assert q[:24]==oq[:24]and q[250:262]==oq[250:262]and q[3174:]==oq[3174:]
  cross_host[name]=[dict(word=i,ubuntu=v[i],windows=ov[i],word_distance=abs(x-y),absolute=abs(v[i]-ov[i]))for i,(x,y)in enumerate(zip(q,oq))if x!=y]
  natives[name]=decoded
 assert (d/'day.bin').read_bytes()==(d/'cold.bin').read_bytes()and natives['original-1.002.bin']['clock']==1.002 and natives['day.bin']['clock']==2
 residuals={};fluxes={}
 for label,name in [('primary','day'),('cold','cold')]:
  run=r['runs'][label];assert run['returncode']==0 and not run['censored']and run['seconds']<=20 and run['limit_seconds']==20 and run['deadline_includes_process_creation']
  rows=re.findall(r'WET12_INVENTORY\s+([^\r\n]+)',run['stdout']);assert len(rows)==1
  t,before,after,ins,outs,recorded=map(float,rows[0].split());x=natives[name+'.bin-initial.bin']['stock_cm'];y=natives[name+'.bin']['stock_cm']
  assert t==2 and abs(x-before)<=1e-10 and abs(y-after)<=1e-10
  residuals[label]=y-x-ins+outs;assert abs(residuals[label])<=1e-9;fluxes[label]=(ins,outs)
 prefix=re.findall(r'DAY11_INVENTORY\s+([^\r\n]+)',r['input_custody']['prefix_record']['stdout']);assert len(prefix)==1
 t,first,joined,pin,pout,pres=map(float,prefix[0].split());assert t==1.002 and abs(joined-natives['original-1.002.bin']['stock_cm'])<=1e-10
 residuals['whole_original_day']=natives['day.bin']['stock_cm']-first-pin-fluxes['primary'][0]+pout+fluxes['primary'][1];assert abs(residuals['whole_original_day'])<=1e-9
 steps=re.findall(r'WET12_STEP\s+([^\r\n]+)',r['runs']['primary']['stdout']);assert len(steps)==505
 for row in steps:
  v=list(map(float,row.split()));assert v[3]==0 and min(v[4:8])>=0 and abs(v[8])<=1e-9
 assert r['source_windows']==23 and r['outer_steps']==505 and abs(r['full_day_independent_mass_residual_cm'])<=1e-9
 assert r['original_detailed_rain_cm']=='1.2074'and r['input_immutable']and r['own_cold_full_native_exact']
 audit=dict(qualification='UBUNTU_SAME_PLATFORM_EXACT_RESTART_AND_INDEPENDENT_BALANCE_PASS',native_executions=0,native_files=natives,residuals_cm=residuals,maximum_native_seconds=r['maximum_native_seconds'],result_sha256=H((d/'result.json').read_bytes()),cross_host_differences=cross_host,cross_host_bitwise='PASS'if not any(cross_host.values())else'FAIL_RETAINED_NOT_A_SAME_PLATFORM_RESTART_FAILURE',cross_host_scientific_equivalence='NOT_QUALIFIED',MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
 (d/'INDEPENDENT_AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps({k:v for k,v in audit.items()if k not in ('native_files','cross_host_differences')}))
if __name__=='__main__':main()
