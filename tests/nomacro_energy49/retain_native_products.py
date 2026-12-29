"""Preserve actual selected E47/E48 products with original full HTTP identities."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
E47='124228af6f8b474684e6f7516023242eae2e3d9d';SCI47='b0723e759cd7ce0b08be4061aa015a1caace2ab3';E48='42922c03ed4b900560a04d3e648d1bd186eb55d8';SCI48='2213abea6633fb591f7e2745def1695195586879'
ROWS=[
 (16303307432,'3e32f61cdd00cb72a4c136e351b4a33e498482b5aab59fceb5fc6c95cc4cbfbe',16327107264,'e929803435aa23fb8718e54de6a4c5ae2776f123ca221877c1b8eaad2eef4292'),
 (16303617504,'107ccb87e4614ddbe0b2fe5600065f1c18515a30a9f5ae941c4eb8f76650be83',16325188438,'f2a1f875b956fa1bab8f5a15a3ea3e8adc9ef09f3fae04ffd98fd8af0e6dbff6'),
 (16303657026,'76c0a5e14bcf9b1e3f2005f54e6dbe58066f5abad8cb43ae8dc0addcb5a8356c',16323794361,'d46ff690c1421aec6942402fa9c74aa3c9902af4a6f9237aed3d69dadf789e7c'),
 (16304785303,'eef1f6f3faf41a7d1832ae897af39bb044b1bda9f4d3c36931276f7ea9a30e26',16325018609,'928c429529f4bf08ddefb7c423d0fb84ae8c02cdb74b78dacac4e63f28c1e2ac')]
def retain(original,audit):
 scope=check();raw=git('cat-file','blob',E48+':integration/nomacro-energy48/RAW/ENERGY48_NATIVE_RAW_V1.zip');assert H(raw)=='9b94ad291d3ff0a1014869e203cf8029d19af6c8c9a1c8a0e4ce27d181b61480';outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip()is None;members={};views=[]
 for aid,pin,bid,pin48 in ROWS:
  body=(original/f'{aid}.zip').read_bytes();assert H(body)==pin;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip()is None
  support=outer.read(f'native-main/{bid}.zip');assert H(support)==pin48;q=zipfile.ZipFile(io.BytesIO(support));assert q.testzip()is None
  app=json.loads(z.read('build/BUILD.json'));sm=json.loads(q.read('build/owned/BUILD.json'));assert app['actual_source']==SCI47 and sm['actual_source']==SCI48 and app['compiler_sha256']==sm['compiler_sha256']and app['optimization']==sm['optimization'];assert len(app['objects'])==95
  chosen={};inventory={}
  names=[n for n in z.namelist()if n.startswith('build/')and(n.endswith('.mod')or n in['build/'+o for o in app['objects']]or n in ['build/BUILD.json','build/day_kernel','build/day_kernel.exe','build/restart_publish.dll','build/restart_publish.so','build/swap.f90','build/swap_main.f90','build/macropore.f90','build/original_temperature47.f90']or n.startswith('build/producer-case/')and not n.endswith('/'))]
  for name in names:
   b=z.read(name);rel='application/'+name.removeprefix('build/');chosen[rel]=b;inventory[rel]=dict(original_scientific_source=SCI47,original_HTTP_id=aid,original_HTTP_full_zip_sha256=pin,original_HTTP_member=name,bytes=len(b),sha256=H(b))
  for name in ['words48.o','observer43.o','mod_owner_words48.mod','mod_open_phase43_observer.mod','BUILD.json']:
   key=('build/shared/'if name.endswith('.mod')else'build/owned/')+name;b=q.read(key)
   if name.endswith('.o'):assert H(b)==sm['objects'][name]
   rel='support48/'+name;chosen[rel]=b;inventory[rel]=dict(original_scientific_source=SCI48,original_HTTP_id=bid,original_HTTP_full_zip_sha256=pin48,original_HTTP_member=key,bytes=len(b),sha256=H(b))
  for name,pin_ in app['objects'].items():assert H(chosen['application/'+name])==pin_
  view=dict(schema='ENERGY49_EXACT_ORIGINAL_NATIVE_PRODUCTS_VIEW_V1',original47_data=E47,original48_data=E48,original47_source=SCI47,original48_source=SCI48,compiler_sha256=app['compiler_sha256'],optimization=app['optimization'],application_objects=95,original_support48_objects=2,files=inventory,old_numerical_compiles=0,model_calls=0);chosen['PRODUCT_VIEW.json']=ENC(view);buf=io.BytesIO()
  with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as v:
   for n,b in sorted(chosen.items()):v.writestr(n,b)
  payload=buf.getvalue();path=f'integration/nomacro-energy49/RETAINED/ORIGINAL_NATIVE_{aid}_V1.zip';members[path]=payload;views.append(dict(original47_HTTP_id=aid,original48_HTTP_id=bid,path=path,sha256=H(payload),bytes=len(payload),compiler_sha256=app['compiler_sha256'],optimization=app['optimization'],files=len(inventory)))
 index=dict(schema='ENERGY49_RETAINED_FOUR_CONTEXT_NATIVE_PRODUCTS_V1',actual_storage_source=scope['actual_source'],product_views=views,original47_data=E47,original48_data=E48,all_selected_actual_original_bytes=True,compiler_calls=0,model_calls=0,excluded_pair_actual_selections=0);indexpath='integration/nomacro-energy49/RETAINED/NATIVE_PRODUCTS_V1.json';members[indexpath]=ENC(index);ref='refs/heads/codex/nomacro-energy49-native-products-data';first=put_files(scope['actual_source'],members,ref,'Retain exact original native application and word recorder products without recompilation');tree=git('rev-parse',first+'^{tree}').decode().strip();data=git('commit-tree',tree,'-p',scope['actual_source'],'-p',E47,'-p',E48,'-m','Pin actual original E47 and E48 compiler product identities and source ancestry').decode().strip();git('update-ref',ref,data,first)
 for row in views:
  actual=git('cat-file','blob',data+':'+row['path']);assert H(actual)==row['sha256']
  with zipfile.ZipFile(io.BytesIO(actual))as z:
   assert z.testzip()is None;view=json.loads(z.read('PRODUCT_VIEW.json'))
   for name,pin_ in view['files'].items():b=z.read(name);assert len(b)==pin_['bytes']and H(b)==pin_['sha256']
 result=dict(data_commit=data,ref=ref,index_path=indexpath,product_views=views,all_actual_Git_CRC_and_member_hashes_verified=True,compiler_calls=0,model_calls=0,excluded_pair_actual_selections=0);(audit/'NATIVE_PRODUCT_CUSTODY_RESULT.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--original',type=pathlib.Path,required=True);p.add_argument('--audit',type=pathlib.Path,required=True);a=p.parse_args();retain(a.original,a.audit)
