"""Read-only actual constitutive context: source initial and own refusal heads."""
import argparse,json,struct,zlib
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
 p=argparse.ArgumentParser()
 for key in ('cache','initial','native','build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.cache.read_text());initial=json.loads(a.initial.read_text());assert d['build_complete'] and d['compiler_sha256']==sha(FC)
 b=a.native.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0] and struct.unpack_from('<q',b,13*8)[0]==112
 native_heads=b[26*8:(26+112)*8]
 packet=a.initial.parent/'initial-context.bin';assert sha(packet)==initial['payload_sha256'];body=packet.read_bytes();fields={x['name']:x for x in initial['schema']}
 field=lambda name:body[fields[name]['offset']:fields[name]['offset']+fields[name]['bytes']]
 build=a.build_dir.resolve();out=a.result_dir.resolve();build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 input_packet=out/'hydraulic-input.bin';input_packet.write_bytes(field('coefficients')+field('heads')+native_heads+field('matrix_area'))
 source=ROOT/'tests/macro_core/hydraulic_context_case.f90';snapshot=build/source.name;snapshot.write_bytes(source.read_bytes())
 flags=[f for f in d['flags'] if not f.startswith('-J')]+['-J'+str(build)]
 result=dict(scope='Read-only actual MvG evaluation at source initial and actual owned refusal heads; not a new water step or a changed physical operator.',optimization=d['optimization'],compiler_sha256=sha(FC),cache_sha256=sha(a.cache),initial_receipt_sha256=sha(a.initial),native_sha256=sha(a.native),source_sha256=sha(snapshot),snapshot=str(snapshot),complete=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 obj=build/'context.o';c=command([FC,*flags,'-c',snapshot,'-o',obj],build,20);result['compile']=c;persist();assert c['returncode']==0,c
 objects=[]
 for row in d['objects'][:-1]:assert sha(row['object'])==row['object_sha256'];objects.append(row['object'])
 exe=build/'context.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*objects,obj,'-o',exe]))
 result['link']=command([FC,'@'+str(rsp)],build,20);persist();assert result['link']['returncode']==0
 result['run']=command([exe,input_packet,out/'hydraulic-output.bin'],out,20);persist();assert result['run']['returncode']==0
 v=struct.unpack('<'+str(7*112)+'d',(out/'hydraulic-output.bin').read_bytes())
 node=47;result['node48']=dict(initial_head_cm=v[node],refusal_head_cm=v[112+node],initial_theta=v[224+node],refusal_theta=v[336+node],initial_conductivity_cm_day=v[448+node],refusal_conductivity_cm_day=v[560+node],matrix_area_fraction=v[672+node])
 result['complete']=True;result['files']={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')};persist();print(json.dumps(result['node48']))
if __name__=='__main__':main()
