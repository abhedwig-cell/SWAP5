"""Declare manufactured initial temperature before any new production output."""
import argparse,hashlib,json,pathlib,re,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,control,output):
 c=json.loads(control.read_bytes());assert c['status']=='PROSPECTIVE_INDEPENDENT_INITIAL_STATE_FIXED_BEFORE_PRODUCTION' and not c['qualified']
 output.mkdir(exist_ok=False)
 shutil.copytree(previous/'case',output/'original-case')
 shutil.copyfile(previous/'energy28.dat',output/'original-energy28.dat')
 case=output/'case';shutil.copytree(previous/'case',case)
 path=case/'swap.swp';text=path.read_text(encoding='cp1252')
 pattern=r'(  TSOILTB =\n)(.*?)(\* End of table)'
 match=re.search(pattern,text,re.S);assert match
 rows=match[2].splitlines();assert len(rows)==4
 value=c['uniform_initial_temperature_C'];assert 0<value<=50
 replacement=''.join(row.split()[0]+' '+repr(value)+'\n' for row in rows)
 text=text[:match.start(2)]+replacement+text[match.end(2):]
 path.write_text(text,encoding='cp1252',newline='\n')
 forcing=output/'energy29.dat';forcing.write_text('ENERGY29_ORIGINAL_DAY_SNOW_SOIL_V1\n0\n0 15 15 15 15 15\n15 15\n0\n2100 -50 50\nEXPLICIT_CONTROL_CP_ICE_2100_NOT_HISTORICAL\n3\n1 0 0 0 1 1 1 20\n2 2001480 0 0 1 1 1 0\n3 2001480 0 0 1 1 1 0\n',encoding='ascii',newline='\n')
 result=dict(status='INPUT_FIXED_BEFORE_NEW_PRODUCTION',control_sha256=H(control.read_bytes()),initial_temperature_C=value,forcing_sha256=H(forcing.read_bytes()),source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),manufactured_not_measured=True,model_executions=0,compiler_executions=0)
 (output/'INPUT_ROLES.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('previous','control','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
 a=p.parse_args();prepare(a.previous,a.control,a.output)
