"""Small exact native product views of already accepted original E47 HTTP ZIPs."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
SCI='b0723e759cd7ce0b08be4061aa015a1caace2ab3';RAW='124228af6f8b474684e6f7516023242eae2e3d9d'
PINS={'16303307432':'3e32f61cdd00cb72a4c136e351b4a33e498482b5aab59fceb5fc6c95cc4cbfbe','16303617504':'107ccb87e4614ddbe0b2fe5600065f1c18515a30a9f5ae941c4eb8f76650be83','16303657026':'76c0a5e14bcf9b1e3f2005f54e6dbe58066f5abad8cb43ae8dc0addcb5a8356c','16304785303':'eef1f6f3faf41a7d1832ae897af39bb044b1bda9f4d3c36931276f7ea9a30e26'}
def retain(previous,output):
 scope=check();files={};records=[]
 for aid,sha in PINS.items():
  body=(previous/(aid+'.zip')).read_bytes();assert H(body)==sha
  with zipfile.ZipFile(io.BytesIO(body))as z:
   bm=json.loads(z.read('build/BUILD.json'));cm=json.loads(z.read('codec/BUILD.json'));assert bm['actual_source']==cm['actual_source']==SCI and bm['compiler_sha256']==cm['compiler_sha256'] and bm['optimization']==cm['optimization'];members={};inventory={}
   names=[f'codec/{i}.o'for i in range(6)]+['codec/owner47.o','codec/codec47.o']+['build/'+s for s in ['mod_phase_energy13.o','pure_water31.o','open_water33.o','atmosphere39.o']]+['build/BUILD.json','codec/BUILD.json','owner/BUILD.json','RESULT.json','SOURCE.json']
   names += [n for n in z.namelist()if n.endswith('.mod')and n.startswith(('build/','codec/'))]
   for n in sorted(set(names)):
    b=z.read(n);members[n]=b;inventory[n]=dict(bytes=len(b),sha256=H(b),original_CRC32=z.getinfo(n).CRC)
    if n.endswith('.o'):assert H(b)==(bm if n.startswith('build/')else cm)['objects'][n.split('/')[-1]]
   record=dict(schema='SWAP5_ENERGY48_EXACT_ACCEPTED_E47_NATIVE_PRODUCT_VIEW_V1',original_source=SCI,original_HTTP_id=int(aid),original_HTTP_sha256=sha,original_HTTP_bytes=len(body),original_full_RAW=RAW,original_full_RAW_index='integration/nomacro-energy47/RAW/ENERGY47_CURRENT_RAW_V1.zip.parts.json',compiler_sha256=bm['compiler_sha256'],optimization=bm['optimization'],actual_storage_source=scope['actual_source'],all_selected_original_members_CRC_and_SHA_verified=True,old_numerical_compiles=0,model_calls=0,scientific_roles_changed=False,files=inventory);members['PRODUCT_VIEW.json']=ENC(record);buf=io.BytesIO()
   with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as out:
    for n,b in sorted(members.items()):out.writestr(n,b)
   small=buf.getvalue();path=f'integration/nomacro-energy48/RETAINED/E47_NATIVE_PRODUCTS_{aid}.zip';files[path]=small;records.append(dict(path=path,sha256=H(small),bytes=len(small),**{k:record[k]for k in ['original_source','original_HTTP_id','original_HTTP_sha256','compiler_sha256','optimization']}))
 manifest=dict(actual_storage_source=scope['actual_source'],original_scientific_raw=RAW,product_views=records,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);files['integration/nomacro-energy48/RETAINED/NATIVE_PRODUCTS_V1.json']=ENC(manifest);ref='refs/heads/codex/nomacro-energy48-native-products-data';first=put_files(scope['actual_source'],files,ref,'Preserve small exact accepted original E47 native compiler product views');tree=git('rev-parse',first+'^{tree}').decode().strip();data=git('commit-tree',tree,'-p',scope['actual_source'],'-p',RAW,'-m','Pin complete original E47 native raw ancestry for selected product views').decode().strip();git('update-ref',ref,data,first)
 for row in records:
  actual=git('cat-file','blob',data+':'+row['path']);assert H(actual)==row['sha256']
  with zipfile.ZipFile(io.BytesIO(actual))as z:
   assert z.testzip()is None;record=json.loads(z.read('PRODUCT_VIEW.json'))
   for n,pin in record['files'].items():b=z.read(n);assert len(b)==pin['bytes']and H(b)==pin['sha256']
 result=dict(data_commit=data,**manifest,all_actual_Git_CRC_and_member_SHA_verified=True);output.write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.previous,a.output)
