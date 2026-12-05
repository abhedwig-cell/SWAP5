"""Read-only certified native controls through the actual application entry."""
import argparse,json,struct,zlib
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser()
 for k in ('prefix','build','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.prefix.read_text());build=json.loads(a.build.read_text());assert d['complete']and build['build_complete']
 exe=Path(build['executable']);assert sha(exe)==build['executable_sha256']
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 origin=a.prefix.parent/'day-boundary-checkpoint.bin';original=origin.read_bytes();assert zlib.crc32(original[:-4])==struct.unpack('<I',original[-4:])[0]
 words=list(struct.unpack('<'+'q'*((len(original)-4)//8),original[:-4]));assert words[1]==4;n=words[13];start=len(words)-(4+2*n)
 r=dict(scope='Read-only actual native4certificate, original grid/ID/heat mismatch, malformed certificate and live-owner refusals; no water/model periods rerun.',prefix_sha256=sha(a.prefix),build_sha256=sha(a.build),native_sha256=sha(origin),runs={},complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 def execute(key,control,source):
  argv=list(d['runs']['forcing-window-day']['argv']);assert len(argv)==32 and argv[31]=='canopy-endpoint-control'
  argv[0]=str(exe);argv[3]='forcing-window-day-cold';argv[4]=str(out/(key+'.bin'));argv[5]=str(source);argv[27]='continuous-head-native';argv.append(control)
  c=command(argv,out,20);r['runs'][key]=c;persist();assert c['returncode']==0,c
  assert 'ANDELST_CERTIFIED_NATIVE_REFUSAL_PASS' in c['stdout']and'ANDELST_BOOTSTRAP_MASS'not in c['stdout']
 for mode in ('wrong-z','wrong-dz','wrong-heat','wrong-id','existing-owner'):execute(mode,mode,origin)
 before=out/'existing-owner.bin-before.bin';after=out/'existing-owner.bin-after.bin';assert before.read_bytes()==after.read_bytes()==original
 for label,idx,value in [('nan-original-z',start+4,0x7FF0000000000001),('wrong-identity-schema',start,2),('wrong-identity-nodes',start+2,n+1)]:
  changed=words.copy();changed[idx]=value;body=struct.pack('<'+'q'*len(changed),*changed);path=out/(label+'.bin');path.write_bytes(body+struct.pack('<I',zlib.crc32(body)));execute(label,'invalid-capsule',path)
 changed=words.copy();z=struct.unpack('<d',struct.pack('<q',changed[start+4]))[0];changed[start+4]=struct.unpack('<q',struct.pack('<d',z+.01))[0];body=struct.pack('<'+'q'*len(changed),*changed);path=out/'wrong-original-grid.bin';path.write_bytes(body+struct.pack('<I',zlib.crc32(body)));execute('wrong-original-grid','invalid-capsule',path)
 legacy=a.prefix.parent.parent/('continuous-original-prefix-'+d['optimization']+'-189')/'day-boundary-checkpoint.bin';assert struct.unpack_from('<q',legacy.read_bytes(),8)[0]==3;execute('legacy-uncertified-refused','invalid-capsule',legacy)
 assert origin.read_bytes()==original
 r.update(complete=True,maximum_route_seconds=max(x['seconds']for x in r['runs'].values()),files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in out.glob('*.bin')},canonical_admitted=False,full_macro_goal_achieved=False);persist();print(d['optimization'],'CERTIFIED_NATIVE_READONLY_CONTROLS_PASS',len(r['runs']),r['maximum_route_seconds'])
if __name__=='__main__':main()
