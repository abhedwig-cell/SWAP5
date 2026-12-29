"""Select unchanged E52 products from actual retained original HTTP ZIP bytes."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2,ensure_ascii=True)+'\n').encode()
SCI='6dd2bd710172d4166fdbb22cdc13d31d02a06ccb';RAW='0780aef07e753c6e8842e704bc211f3ea39bf921';READER='48656634fc2d625158e021d9102f88470b3418ea'
REF='refs/heads/codex/nomacro-energy52-retained-transition-products-data';INDEX='integration/nomacro-energy52/RETAINED/TRANSITION52_PRODUCTS_V1.json'
def retain(output):
 scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
 ix=json.loads(git('cat-file','blob',RAW+':integration/nomacro-energy52/RAW/ENERGY52_NATIVE_RAW_V1.zip.parts.json'));parts=[]
 for row in ix['parts']:
  b=git('cat-file','blob',RAW+':'+row['path']);assert len(b)==row['bytes']and H(b)==row['sha256'];parts.append(b)
 raw=b''.join(parts);assert len(raw)==ix['bytes']and H(raw)==ix['sha256']=='e2cd09c99a994c1340a78d44c9ca969ff1d0204fcdc71d66bbf2d179b105f035'
 outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip()is None
 qualification=json.loads((ROOT/'integration/nomacro-energy52/NATIVE4_QUALIFICATION_V1.json').read_bytes());assert qualification['scientific_actor']==SCI and qualification['actual_independent_reader']==READER
 units={'terminal52.o':'src/process/mod_terminal_explicit_soil52.f90','owner52.o':'app/soil_energy52/owner.f90','codec52.o':'app/soil_energy52/codec.f90'}
 mods=['mod_terminal_explicit_soil52.mod','mod_transition52_owner.mod','mod_transition52_codec.mod'];files={};views=[]
 for row in qualification['contexts']:
  aid=row['artifact_id'];original=outer.read(f'original-http/{aid}.zip');assert len(original)==row['bytes']and H(original)==row['sha256']and row['all_original_HTTP_and_fresh_arithmetic_pass']
  with zipfile.ZipFile(io.BytesIO(original))as z:
   assert z.testzip()is None;bm=z.read('physics/BUILD.json');meta=json.loads(bm);assert meta['actual_source']==SCI and meta['compiler_executions']==7 and not meta['original_numeric_models_recompiled']
   assert meta['compiler_sha256']==row['compiler_sha256']and meta['optimization']==row['optimization'];members={'original/physics-BUILD.json':bm,'original/SOURCE.json':z.read('SOURCE.json'),'original/SCIENTIFIC_SOURCE.commit':git('cat-file','commit',SCI)};selected={}
   for name,path in units.items():
    source=z.read('SOURCE_SNAPSHOT/'+path);assert H(source)==meta['sources'][path]and source.replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+path)==git('cat-file','blob','HEAD:'+path);members['original/'+path]=source
   for name in [*units,*mods]:
    body=z.read('physics/shared/'+name);assert H(body)==meta['objects'if name in units else'produced_interfaces'][name];members[name]=body;selected[name]=dict(original_HTTP_member='physics/shared/'+name,bytes=len(body),sha256=H(body))
  view=dict(schema='E52_ORIGINAL_NATIVE_TRANSITION_PRODUCT_VIEW_V1',original_source=SCI,original_run=48475371107,original_HTTP=row,original_raw_data=RAW,original_full_HTTP_reader=READER,compiler_sha256=meta['compiler_sha256'],optimization=meta['optimization'],actual_preparation_source=actor,selected_original_members=selected,files={n:dict(bytes=len(b),sha256=H(b))for n,b in members.items()},no_product_or_source_rebuild=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
  members['PRODUCT_VIEW.json']=ENC(view);buf=io.BytesIO()
  with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
   for n,b in sorted(members.items()):z.writestr(n,b)
  body=buf.getvalue();path=f'integration/nomacro-energy52/RETAINED/TRANSITION52_{aid}.zip';files[path]=body;views.append(dict(path=path,bytes=len(body),sha256=H(body),compiler_sha256=meta['compiler_sha256'],optimization=meta['optimization'],original_HTTP_id=aid,original_HTTP_sha256=H(original)))
 index=dict(schema='E52_EXACT_NATIVE_TRANSITION_PRODUCT_VIEWS_V1',actual_preparation_source=actor,original_scientific_source=SCI,original_raw_data=RAW,original_full_read_method=READER,product_views=views,original_source_and_product_bytes_preserved=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);assert len(views)==len({(r['compiler_sha256'],r['optimization'])for r in views})==4;files[INDEX]=ENC(index)
 env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
 def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
 command('read-tree','--empty')
 for name,body in sorted(files.items()):
  oid=command('hash-object','-w','--stdin',input=body).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+name)
 tree=command('write-tree').decode().strip();data=command('commit-tree',tree,'-p',actor,'-p',SCI,'-p',RAW,'-p',READER,input=b'Pin actual original native E52 terminal owner codec products without rebuilding\n').decode().strip()
 for name,body in files.items():
  b=git('cat-file','blob',data+':'+name);assert b==body
  if name.endswith('.zip'):
   with zipfile.ZipFile(io.BytesIO(b))as z:
    assert z.testzip()is None;v=json.loads(z.read('PRODUCT_VIEW.json'))
    for n,pin in v['files'].items():p=z.read(n);assert len(p)==pin['bytes']and H(p)==pin['sha256']
 assert git('rev-parse','HEAD').decode().strip()==actor;command('update-ref',REF,data)
 result=dict(data_commit=data,ref=REF,index_path=INDEX,index_sha256=H(files[INDEX]),actual_preparation_source=actor,product_views=4,total_zip_bytes=sum(v['bytes']for v in views),all_actual_Git_CRC_and_member_SHA_read_back=True,no_original_numerical_compilation_or_model_replay=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);(output/'CUSTODY.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.output)
