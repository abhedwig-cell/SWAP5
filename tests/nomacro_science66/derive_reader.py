"""Derive a fresh dynamic reader; never execute a closed science owner."""
import json,hashlib,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
base='2083ea288626197d2f3f615e3224aa5aa1ec5709'
old=subprocess.check_output(['git','show',base+':tests/nomacro_science65/read_joint_v2.py'],cwd=R).decode()
s=old;edits=[]
def rep(a,b):
 global s
 assert a in s,a
 edits.append(dict(before=a,after=b,count=s.count(a)));s=s.replace(a,b)
start=s.index('def state(raw):');end=s.index('\ndef stocks(',start)
rep(s[start:end],'''def state(raw):
    magic,version,n,childwords=struct.unpack_from('<qqqq',raw)
    assert 1<=n<=256 and len(raw)==8*(80+11*n)
    assert (magic,version,childwords)==(0x53354A5745303636,1,52+9*n)
    identity=raw[32:96].decode();generation,time=struct.unpack_from('<qd',raw,96)
    v=struct.unpack_from('<'+str(2*n+2)+'d',raw,112);head=list(v[:n]);theta=list(v[n:2*n]);pond,gwl=v[-2:]
    assert generation>=0 and all(map(math.isfinite,[time,*v])) and pond==0
    o=128+16*n;e=o+48;childstart=e+48
    origin=[quad(raw[o+16*j:o+16*(j+1)]) for j in range(3)]
    exterior=[quad(raw[e+16*j:e+16*(j+1)]) for j in range(3)]
    child=thermal_state(raw[childstart:]);assert child['generation']==generation and child['time']==time and child['surface']==[0.,0.,0.]
    assert child['cells']==n
    return dict(identity=identity,generation=generation,time=time,head=head,theta=theta,origin=origin,exterior=exterior,thermal=child)
''')
rep('    assert 0<exp<0x7fff','    if exp==0 and fraction==0:return Fraction(0)\n    assert 0<exp<0x7fff')
start=s.index('def native_history_controls(');end=s.index('\ndef main(',start)
body=s[start:end]
body=body.replace("    old_origin=", "    n=struct.unpack_from('<q',before,16)[0];o=128+16*n;e=o+48;child=e+48\n    old_origin=")
body=body.replace('range(1,13)','range(1,15)').replace('==816','==8*(80+11*n)')
body=body.replace('160+','o+').replace('176+','o+16+').replace('208+','e+').replace('224+','e+16+')
body=body.replace('attempted[160:176]','attempted[o:o+16]').replace("attempted,128", "attempted,112+8*n")
body=body.replace('attempted[256:264]','attempted[child:child+8]').replace('attempted[:256]','attempted[:child]').replace('before[:256]','before[:child]').replace('attempted[264:]','attempted[child+8:]').replace('before[264:]','before[child+8:]')
body=body.replace('        else:\n            component=',"        elif j==13:assert struct.unpack_from('<d',attempted,112+8*(2*n-1))[0]==.9\n        elif j==14:assert struct.unpack_from('<q',attempted,16)[0]==n+1\n        else:\n            component=")
body=body.replace('attempted[256:]==before[256:]','attempted[child:]==before[child:]')
rep(s[start:end],body)
rep('def main(directory,output):','def main(directory,output,nodes):')
start=s.index("    assert build['status']");end=s.index('    maxima=',start)
rep(s[start:end],'''    assert build['status']=='ACTUAL_GENERIC_WARM_TRANSACTIONS_EXECUTED_INDEPENDENT_READ_PENDING'
    assert build['compiled_closure_files']==35
    assert H((directory/'joint66.exe').read_bytes())==build['executable_sha256']
    assert all(e['returncode']==0 for e in build['events'])
    canonical=build['canonical_compiled_model_source_sha256']
    for path,pin in canonical.items():assert H(subprocess.check_output(['git','show',source+':'+path],cwd=ROOT))==pin
    seed=(directory/'original-warm34.bits').read_bytes();assert H(seed)==build['original_state_seed_sha256']
    identity=H(b'JOINT66_MODEL_V1\\0'+json.dumps(canonical,sort_keys=True).encode()+b'\\0'+str(nodes).encode()+b'\\0'+seed)
    context_ids=[identity,H(('THERMAL66:'+identity).encode()),H(('SOIL66:'+identity).encode())]
    grid=next(v for v in build['grids'] if v['nodes']==nodes)
    assert grid['context_ids']==context_ids and grid['full_own_cold_final_exact']
    directory=directory/('N'+str(nodes))
''')
rep("[('hot',directory,1),('cold',directory/'cold',4)]","[('hot',directory/'hot',1),('cold',directory/'cold',4)]")
rep('joint65.txt','joint66.txt');rep('JOINT65_ACTUAL_REFERENCE_LITERAL63_WARM_COMPLETE_EXTERIOR_V1','JOINT66_ACTUAL_REFERENCE_LITERAL63_WARM_COMPLETE_EXTERIOR_V1')
rep("build['joint_context_identities']",'context_ids')
rep("            surface=row('SURFACE',7)", "            assert next(lines).split()==['GRID',str(nodes)]\n            surface=row('SURFACE',7)")
rep('range(1,3)','range(1,nodes+1)')
rep("                return D(str(theta)),D(str(mp.mpf(str(ks))*se**mp.mpf(str(l))*(1-(1-se**(1/m))**m)**2))",'''                if h>=0:theta=mp.mpf(str(phi));se=mp.mpf(1)
                elif h>mp.mpf('-.01'):
                    critical=mp.mpf(str(tr))+(mp.mpf(str(phi))-mp.mpf(str(tr)))*(1+(mp.mpf(str(alpha))*mp.mpf('.01'))**n)**(-m)
                    theta=critical+(mp.mpf(str(phi))-critical)/mp.mpf('.01')*(h+mp.mpf('.01'))
                    se=(theta-mp.mpf(str(tr)))/(mp.mpf(str(phi))-mp.mpf(str(tr)))
                kval=mp.mpf(str(ks)) if se>mp.mpf('.999999') else mp.mpf(str(ks))*se**mp.mpf(str(l))*(1-(1-se**(1/m))**m)**2
                return D(str(theta)),D(str(kval))''')
for name in ['H0','W0','T0','H1','W1','T1','NATIVE_LOCAL_WATER','LOCAL_WATER','WATER_COHERENCE']:
 rep("row('"+name+"',2", "row('"+name+"',nodes")
rep("row('WATER_FACE',3)","row('WATER_FACE',nodes+1)")
rep("row('WATER_KMEAN',3)","row('WATER_KMEAN',nodes+1)")
rep("row('WATER_GRADIENT',1)[0]","row('WATER_GRADIENT',nodes-1)")
rep("                assert abs(actualdt-requested)<D('1e-16')","                assert b['time']==float(a['time']+float(requested))")
rep('range(2)]','range(nodes)]');rep('range(2))','range(nodes))')
rep('                kg=(mvg(hyd[0],h0[0])[1]+mvg(hyd[1],h0[1])[1])/2\n','')
rep('''                grad=(h1[0]-h1[1])/((dz[0]+dz[1])/2)+1
                darcy=abs(kg*grad-faces[1]/(10*actualdt));assert darcy<=D('1e-9')''','''                darcy=D(0)
                for j in range(1,nodes):
                    kg=(mvg(hyd[j-1],h0[j-1])[1]+mvg(hyd[j],h0[j])[1])/2
                    grad=(h1[j-1]-h1[j])/((dz[j-1]+dz[j])/2)+1
                    error=abs(kg*grad-faces[j]/(10*actualdt));darcy=max(darcy,error)
                    assert error<=D('1e-9') and abs(kmean[j]-kg)<=D('1e-9')
                    assert abs(gradient[j-1]-grad)<=D('1e-12')''')
rep("and EX(q['cp'][0])==4180 and EX(q['cp'][2])==1005", "and EX(q['cp'][0])==material[0][5] and EX(q['cp'][2])==material[0][7]")
rep('rain*4180*rainT','rain*material[0][5]*rainT');rep('liquid*4180*skin','liquid*material[0][5]*skin')
rep('6513','6613');rep('6514','6614');rep("'6517'","'6617'");rep('range(1,13)','range(1,15)')
rep("(directory/'final.bin')", "(directory/'hot/final.bin')")
rep('(directory/name)',"(directory/'hot'/name)")
rep('actual_full_parent_native_bytes=816','actual_full_parent_native_bytes=8*(80+11*nodes),nodes=nodes')
rep('all_twelve_native_attempted_and_after_frames_read','all_fourteen_native_attempted_and_after_frames_read')
rep("p.add_argument('--output',type=Path,required=True)","p.add_argument('--output',type=Path,required=True);p.add_argument('--nodes',type=int,required=True)")
rep('main(a.directory,a.output)','main(a.directory,a.output,a.nodes)')
destination=R/'tests/nomacro_science66/read_joint.py'
destination.write_bytes(s.encode())
destination.with_name('READER_DERIVATION_V1.json').write_text(json.dumps(dict(baseline=base,original_reader='tests/nomacro_science65/read_joint_v2.py',original_sha256=hashlib.sha256(old.encode()).hexdigest(),new_sha256=hashlib.sha256(s.encode()).hexdigest(),edits=edits),indent=2)+'\n')
