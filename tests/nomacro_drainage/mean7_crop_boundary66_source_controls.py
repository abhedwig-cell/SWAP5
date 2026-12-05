"""Coherent early refusals for the bounded crop_boundary66 physical-reference contract."""
from pathlib import Path
import argparse, hashlib, json, shutil, subprocess, sys, traceback
R = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import experimental_project as e
H = lambda b: hashlib.sha256(b).hexdigest()


def main():
    p = argparse.ArgumentParser()
    for key in ('inputs','work','output'): p.add_argument('--'+key,type=Path,required=True)
    a = p.parse_args(); assert a.work.is_dir() and not list(a.work.iterdir()) and not a.output.exists()
    q = dict(status='RUNNING_CROP_BOUNDARY66_EARLY_REFERENCE_REFUSALS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
             controls=[],compiler_executions=0,model_executions=0,excluded_SWTILL1_SWBOTB9_selections=0)
    original = subprocess.run
    def blocked(*args,**kwargs): raise AssertionError('Early crop_boundary66 source control attempted a subprocess')
    subprocess.run = blocked
    try:
        cases = [('missing-reference','simple'),('foreign-reference','wofost'),('unlabelled-crop-change','simple'),
                 ('false-original-crop-hash','wofost'),('foreign-schema','simple'),('WOFOST-analytical-oxygen2','wofost')]
        for name, kind in cases:
            base = a.inputs/('water-log81-flux2-numerical-simple' if kind=='simple' else 'water-ordinary-groundwater1-numerical-wofost')
            original_inputs={f.name:H(f.read_bytes()) for f in base.iterdir() if f.is_file()}
            genuine_before=e.load(base,original_output=True)
            target = a.work/name; shutil.copytree(base,target)
            control = target/'mean7-crop-reference.json'; data = json.loads(control.read_bytes())
            if name == 'missing-reference': control.unlink()
            elif name == 'foreign-reference': data['reference_policy']='original-uncorrected-implicit-root-reference'
            elif name == 'false-original-crop-hash': data['original_crop_sha256']='0'*64
            elif name == 'foreign-schema': data['schema']='foreign-crop-reference'
            elif name == 'unlabelled-crop-change':
                path=target/'maize.crp'; path.write_bytes(path.read_bytes()+b'\n! unbound extra crop bytes\n')
            else:
                path=target/'swap.swp'; body=path.read_text(encoding='cp1252')
                import re
                body,count=re.subn(r'(?m)^([ \t]*SWCALT[ \t]*=[ \t]*)2',r'\g<1>1',body); assert count==1
                path.write_text(body,encoding='cp1252')
            if control.exists() and name not in ('unlabelled-crop-change','WOFOST-analytical-oxygen2'):
                control.write_text(json.dumps(data,indent=2)+'\n')
            try: e.load(target,original_output=True)
            except ValueError as error:
                message=str(error)
                assert any(v in message for v in ('SWCROP','crop','Crop','oxygen')),message
                q['controls'].append(dict(name=name,refusal=message,genuine_before=True,genuine_input_inventory=original_inputs,input_inventory={f.name:H(f.read_bytes()) for f in target.iterdir() if f.is_file()}))
            else: raise AssertionError('Foreign crop_boundary66 reference was accepted: '+name)
            genuine_after=e.load(base,original_output=True)
            assert {f.name:H(f.read_bytes()) for f in base.iterdir() if f.is_file()}==original_inputs
            q['controls'][-1]['genuine_after']=True
            q['controls'][-1]['original_input_bytes_unchanged']=True
        assert len(q['controls'])==6
        q['status']='SIX_COHERENT_CROP_BOUNDARY66_REFERENCE_INPUT_REFUSALS_BEFORE_COMPILER_AND_MODEL_PASS'
    except Exception as error:
        q.update(status='FAILED_CROP_BOUNDARY66_EARLY_SOURCE_CONTROLS',error=repr(error),traceback=traceback.format_exc());raise
    finally:
        subprocess.run=original;a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
    print(q['status'])


if __name__ == '__main__': main()
