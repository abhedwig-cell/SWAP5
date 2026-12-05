"""Target only composed groundwater hydraulic carry; coherent envelopes, zero days."""
from pathlib import Path
import argparse,hashlib,io,json,math,struct,subprocess,sys,zipfile
E=Path(__file__).parent;W=E.parent;R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser()
    for key in ('inputs','reference-work','build','profile','output'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    if True:
     project=m.e.load(a.inputs,original_output=True);bundle=a.build;meta,inputs=m.validate_bundle(bundle,a.reference_work,project);br=(bundle/'BUILD.json').read_bytes();profile=a.profile;prior=json.loads((profile/'RESULT.json').read_bytes());assert prior['actual_BUILD_sha256']==H(br)
     checkpoint=profile/'trajectory/accepted-column-1-day-2.zip';original=checkpoint.read_bytes()
     with zipfile.ZipFile(io.BytesIO(original)) as z:base={n:z.read(n) for n in z.namelist()}
     raw=base['macro.bin'];switch=m.e.switches((a.inputs/'swap.swp').read_text(encoding='cp1252'));kind=switch['SWSOLU'];cal=switch['SWCALT'];assert switch['SWBOTB']==1 and switch['SWHEA']==1 and (kind or cal==2);head=[1,34,0,1,1,0,0,0,1] if kind==1 else ([3,34,0,2,1,0,0,0,1,cal,1,0,1] if kind==2 else [5,34,0,0,1,0,0,0,1,2,1,0,0]);needle=struct.pack('<'+str(len(head))+'i',*head)*2;assert raw.count(needle)==1;at=raw.index(needle);offset=at+len(needle);n=34;variants=[]
     for role,edits in [('both-domain-copies',[(at+4*(len(head)-1),'i',2),(at+4*(2*len(head)-1),'i',2)]),('NaN-head',[(offset,'d',math.nan)]),('NaN-theta',[(offset+8*n,'d',math.nan)]),('negative-capacity',[(offset+8*(4*n+2),'d',-1.)]),('finite-volume-mismatch',[(offset+8*(5*n+3),'d',struct.unpack_from('<d',raw,offset+8*(5*n+3))[0]+1e-4)])]:
      b=bytearray(raw)
      for pos,fmt,value in edits:struct.pack_into('<'+fmt,b,pos,value)
      variants.append((role,bytes(b)))
     root=a.output;root.mkdir();row=dict(name=a.inputs.name,actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(br),controls=[])
     for role,value in [('genuine-before',raw),*variants,('genuine-after',raw)]:
      target=root/role;target.mkdir();files=dict(base);manifest=json.loads(files['checkpoint.json']);manifest['files']['macro.bin']=H(value);files['macro.bin']=value;files['checkpoint.json']=json.dumps(manifest,indent=2).encode()+b'\n';attack=target/'coherent-envelope.zip'
      with zipfile.ZipFile(attack,'x',zipfile.ZIP_DEFLATED) as z:
       for name,b in files.items():z.writestr(name,b)
      origin=target/'origin';receipt=m.h.verify_checkpoint(attack,2,meta['binding'],origin);worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',2,origin,receipt),True,True,project)
      exe=m.h.executable(bundle,'day_donor');cp=subprocess.run([exe,'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=30)
      (target/'native.stdout').write_bytes(cp.stdout);(target/'native.stderr').write_bytes(cp.stderr);genuine=role.startswith('genuine');ready=b'HYBRID_READY' in cp.stdout;assert ready==genuine and b'HYBRID_DAY_RETURN' not in cp.stdout,(role,cp.stderr[-900:])
      assert (cp.returncode==100) if genuine else (cp.returncode!=0 and (b'groundwater' in cp.stderr.lower()))
      row['controls'].append(dict(role=role,READY=ready,returncode=cp.returncode,coherent_envelope_sha256=H(attack.read_bytes()),stdout_sha256=H(cp.stdout),stderr_sha256=H(cp.stderr),original_binding_receipt_unchanged=True,physical_model_days=0))
      assert checkpoint.read_bytes()==original and (bundle/'BUILD.json').read_bytes()==br
     row.update(status='FIVE_COHERENT_HYDRAULIC_NATIVE_REFUSALS_TWO_GENUINE_INITIALIZATIONS_PASS',model_days=0,compiler_executions=0,actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),native_domain=head);(a.output/'RESULT.json').write_text(json.dumps(row,indent=2)+'\n');print(row['status'],flush=True)

if __name__=='__main__':main()
