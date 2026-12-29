"""Exact small views of original E51 native partial-component products; no rebuild."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2)+'\n').encode()
SCI='bce38ccbc1e49a6ef771f0fb1e7afea2981d3c60';RAW='df616698fb75ad8a514ae7a34c3907f1b661d12c';CLOSURE='165598b1011ac76fa9b62b5630e43cd83e4c8668'
REF='refs/heads/codex/nomacro-energy52-retained-partial-products-data';INDEX='integration/nomacro-energy52/RETAINED/PARTIAL51_PRODUCTS_V1.json'

def retain(originals,output):
 scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
 cb=git('cat-file','blob',CLOSURE+':integration/nomacro-energy51/AUDIT/ENERGY51_SCIENCE_CLOSURE_V1.zip');assert H(cb)=='43d7fcf44d912e5ca6a569407b62b0ce0fc2849cd7473ad4e6809ad87fbb219c'
 cz=zipfile.ZipFile(io.BytesIO(cb));assert cz.testzip()is None;api=json.loads(cz.read('native-main/API.json'));assert api['run']['head_sha']==SCI and api['run']['conclusion']=='success'
 files={};views=[];unit='src/process/mod_partial_phase_soil51.f90';assert git('cat-file','blob','HEAD:'+unit)==git('cat-file','blob',SCI+':'+unit)
 for row in api['artifacts']:
  aid=row['id'];archive=(originals/(str(aid)+'.zip')).read_bytes();assert len(archive)==row['size_in_bytes']and H(archive)==row['digest'][7:]
  with zipfile.ZipFile(io.BytesIO(archive))as z:
   bm=z.read('physics/BUILD.json');meta=json.loads(bm);assert meta['actual_source']==SCI and meta['compiler_executions']==7 and meta['original_numeric_models_recompiled']is False
   source=z.read('SOURCE_SNAPSHOT/'+unit);assert H(source)==meta['sources'][unit] and source.replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+unit)
   members={'original/physics-BUILD.json':bm,'original/SOURCE.json':z.read('SOURCE.json'),'original/SCIENTIFIC_SOURCE.commit':git('cat-file','commit',SCI),'original/'+unit:source}
   selected={}
   for name,key in [('partial51.o','objects'),('mod_partial_phase_soil51.mod','produced_interfaces')]:
    body=z.read('physics/shared/'+name);assert H(body)==meta[key][name];members[name]=body;selected[name]=dict(original_HTTP_member='physics/shared/'+name,bytes=len(body),sha256=H(body))
  view=dict(schema='E52_ORIGINAL_E51_NATIVE_PARTIAL_PRODUCT_VIEW_V1',original_source=SCI,original_run=48464456289,original_HTTP=row,original_raw_data=RAW,original_full_HTTP_read_closure=CLOSURE,original_full_HTTP_reader='dbd0916f683a1307139cc1d6d1008d18aff80a3c',compiler_sha256=meta['compiler_sha256'],optimization=meta['optimization'],actual_preparation_source=actor,selected_original_members=selected,files={n:dict(bytes=len(b),sha256=H(b))for n,b in members.items()},no_product_or_source_rebuild=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
  members['PRODUCT_VIEW.json']=ENC(view);buf=io.BytesIO()
  with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
   for n,b in sorted(members.items()):z.writestr(n,b)
  body=buf.getvalue();path=f'integration/nomacro-energy52/RETAINED/PARTIAL51_{aid}.zip';files[path]=body;views.append(dict(path=path,bytes=len(body),sha256=H(body),compiler_sha256=meta['compiler_sha256'],optimization=meta['optimization'],original_HTTP_id=aid,original_HTTP_sha256=H(archive)))
 index=dict(schema='E52_EXACT_NATIVE_PARTIAL51_PRODUCT_VIEWS_V1',actual_preparation_source=actor,original_scientific_source=SCI,original_raw_data=RAW,original_full_read_closure=CLOSURE,product_views=views,original_source_and_product_bytes_preserved=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);assert len(views)==len({(r['compiler_sha256'],r['optimization'])for r in views})==4;files[INDEX]=ENC(index)
 env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
 def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
 command('read-tree','--empty')
 for name,body in sorted(files.items()):
  oid=command('hash-object','-w','--stdin',input=body).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+name)
 tree=command('write-tree').decode().strip();data=command('commit-tree',tree,'-p',actor,'-p',SCI,'-p',RAW,'-p',CLOSURE,input=b'Pin exact original native4 E51 partial products for E52 reuse without recompilation\n').decode().strip()
 for name,body in files.items():
  b=git('cat-file','blob',data+':'+name);assert b==body
  if name.endswith('.zip'):
   with zipfile.ZipFile(io.BytesIO(b))as z:
    assert z.testzip()is None;view=json.loads(z.read('PRODUCT_VIEW.json'))
    for n,pin in view['files'].items():p=z.read(n);assert len(p)==pin['bytes']and H(p)==pin['sha256']
 assert git('rev-parse','HEAD').decode().strip()==actor;command('update-ref',REF,data)
 result=dict(data_commit=data,ref=REF,index_path=INDEX,index_sha256=H(files[INDEX]),actual_preparation_source=actor,product_views=4,total_zip_bytes=sum(v['bytes']for v in views),all_actual_Git_CRC_and_member_SHA_read_back=True,no_original_numerical_compilation_or_model_replay=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);(output/'CUSTODY.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--originals',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.originals,a.output)
