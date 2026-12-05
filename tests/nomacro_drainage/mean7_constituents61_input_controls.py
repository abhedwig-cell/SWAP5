"""Actual frontend refusals and valid alternate input identity; zero compiler/model."""
from pathlib import Path
import argparse,hashlib,json,math,struct,subprocess,sys,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from experimental_project import load,switches
from mean7_constituents61 import describe
from mean7_constituents61_native import binding,metadata
from mean7_table60_inputs import control
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert a.output.is_dir() and not list(a.output.iterdir())
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 q=dict(status='RUNNING_MEAN7_INPUT_CONTROLS',actual_source=head,refusals=[],valid_alternatives=[],positive_inputs=[],blocked_calls=[],compiler_executions=0,model_executions=0,excluded_tillage9_model_selections=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save();old=subprocess.Popen
 def guarded(cmd,*args,**kwargs):
  if not isinstance(cmd,(list,tuple)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in mean7 frontend controls')
  return old(cmd,*args,**kwargs)
 subprocess.Popen=guarded
 try:
  manifest=json.loads((a.inputs/'INPUTS.json').read_bytes());assert len(manifest['cases'])==6
  for case in [v['name'] for v in manifest['cases']]:
   source=a.inputs/case;parent=load(source,original_output=True);selected=describe(source);name=selected['filename'];raw=(source/name).read_bytes();parts=[];offset=0
   while offset<len(raw):length=struct.unpack_from('<i',raw,offset)[0];parts.append(offset+4);offset+=8+length
   assert len(parts)==5
   q['positive_inputs'].append(dict(name=case,table_sha256=H(raw),input_binding=binding(parent),nodes=parent.nodes,metadata=metadata(parent)));save()
   variants=[]
   def mutate(label,offset,fmt,value,role='MALFORMED_OR_FOREIGN_PARAMETER_REFUSAL'):
    b=bytearray(raw);struct.pack_into(fmt,b,offset,value);variants.append((label,bytes(b),None,None,role))
   variants.extend([('truncated',raw[:-1],None,None,'MALFORMED_RECORD'),('trailing',raw+b'X',None,None,'MALFORMED_RECORD'),('missing-file',None,None,None,'MISSING_PARAMETER_FILE')])
   for label,offset,fmt,value in [('record-start',0,'<i',19),('record-end',24,'<i',19),('profile',4,'<i',2),('layers',8,'<i',99),('nodes',12,'<i',2**30),('heads',16,'<i',2**30),('index-policy',20,'<i',2),('layer-assignment',parts[1],'<i',2),('thickness',parts[2],'<d',selected['dz'][0]+2e-6),('nonfinite-thickness',parts[2],'<d',math.nan),('nonfinite-head',parts[3],'<d',math.nan),('duplicate-head',parts[3]+8,'<d',selected['table'].heads[0]),('negative-K',parts[4],'<d',-1.),('nonfinite-K',parts[4],'<d',math.nan)]:mutate(label,offset,fmt,value)
   for label,key,value,role in [('implicit','SWKIMPL','1','ORIGINAL_INVALID_IMPLICIT_MEAN7'),('macro','SWMACRO','1','EXCLUDED_NONMACRO_SCOPE'),('crop','SWCROP','1','NOT_ADMITTED_FIRST_MEAN7_COMPOSITION'),('heat','SWHEA','1','NOT_ADMITTED_FIRST_MEAN7_COMPOSITION'),('foreign-constituent','SWSOLU','3','INVALID_CONSTITUENT_SELECTOR'),('reaction-pair','SWSP',str(1-switches((source/'swap.swp').read_text(encoding='cp1252'))['SWSP']),'NOT_ADMITTED_FIRST_MEAN7_CONSTITUENT_REACTION_PAIR'),('regrid','SWDISCRVERT','1','NOT_ADMITTED_FIRST_MEAN7_COMPOSITION'),('fixed-irrigation','SWIRFIX','1','NOT_ADMITTED_FIRST_MEAN7_COMPOSITION')]:
    variants.append((label,raw,key,value,role))
   for label,body,key,value,role in variants:
    target=a.output/(case+'-'+label);target.mkdir()
    for path in source.rglob('*'):
     if not path.is_file() or path.name==name:continue
     out=target/path.relative_to(source);out.parent.mkdir(parents=True,exist_ok=True);data=path.read_bytes()
     if key and path.name=='swap.swp':data=control(data.decode('cp1252'),key,value).encode('cp1252')
     out.write_bytes(data)
    if body is not None:(target/name).write_bytes(body)
    try:load(target,original_output=True)
    except ValueError as error:
     message=str(error);assert 'mean7' in message.lower(),(case,label,message)
     q['refusals'].append(dict(name=case+'-'+label,role=role,error=message,actual_table_sha256=None if body is None else H(body),actual_input_inventory={p.relative_to(target).as_posix():H(p.read_bytes()) for p in target.rglob('*') if p.is_file()}));save()
    else:raise AssertionError('Actual frontend accepted '+case+'-'+label)
   for label,offset,value in [('valid-new-K',parts[4],selected['table'].values[0]+1e-4),('within-original-dz-tolerance',parts[2],selected['dz'][0]+.25e-6)]:
    target=a.output/(case+'-'+label);target.mkdir();changed=bytearray(raw);struct.pack_into('<d',changed,offset,value)
    for path in source.rglob('*'):
     if path.is_file():dest=target/path.relative_to(source);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(bytes(changed) if path.name==name else path.read_bytes())
    alternate=load(target,original_output=True);assert binding(alternate)!=binding(parent) and metadata(alternate)['input_sha256']!=metadata(parent)['input_sha256']
    q['valid_alternatives'].append(dict(name=case+'-'+label,table_sha256=H(changed),new_input_binding=binding(alternate),parent_input_binding=binding(parent),actual_original_input_tolerance_unchanged=True));save()
  assert not q['blocked_calls'] and len(q['refusals'])==150 and len(q['valid_alternatives'])==12 and len(q['positive_inputs'])==6
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
  q['status']='ONE_HUNDRED_FIFTY_CONSTITUENT61_FRONTEND_REFUSALS_TWELVE_VALID_BINDINGS_AND_SIX_POSITIVES_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_MEAN7_FRONTEND_CONTROLS_NOT_A_MODEL_RESULT',error=repr(error),traceback=traceback.format_exc());raise
 finally:subprocess.Popen=old;save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
