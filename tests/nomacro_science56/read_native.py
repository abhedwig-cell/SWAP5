"""Fresh independent 100-digit read of four original native HTTP archives.
No binaries are executed, no models or compiler run, and no archive is extracted.
"""
import argparse,hashlib,io,json,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy13'))
from tests.nomacro_energy13.oracle import observe
from tests.nomacro_energy13.run import parse,write_packet
from tests.nomacro_science56.run import binding_packet
from tests.nomacro_science56.driver56 import source as driver_source
from tests.nomacro_science56.read import EXPECTED
SCI='b61005482e45694e37757a5ae1de9d8634c55e11'
DATA='0cba5e461573aa75203a7398b87f8159f8ba8076';RAW='integration/nomacro-science56/RAW/SCIENCE56_NATIVE_ORIGINAL_HTTP_V1.zip';SHA='0c42b3df73389fe54dc5475afb238fd392be776c1ff0c70b4843c457b521681f'
COMPILERS={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
class Text:
    def __init__(self,value=''):self.value=value
    def read_text(self):return self.value
    def write_text(self,value):self.value=value

def read(output):
    assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip()
    body=git('show',DATA+':'+RAW);assert H(body)==SHA
    outer=zipfile.ZipFile(io.BytesIO(body));assert outer.testzip()is None
    mf=json.loads(outer.read('MANIFEST.json'));assert mf['scientific_actor']==SCI and mf['original_run_id']==48563336004
    for n,pin in mf['files'].items():
        b=outer.read(n);assert len(b)==pin['bytes']and H(b)==pin['sha256']
    apis=json.loads(outer.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(outer.read('ORIGINAL_JOBS_API.json'))
    assert len(apis)==len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
    results=[];cross_images={};contexts=set();source_pins={}
    for api in apis:
        raw=outer.read('original-http/'+str(api['id'])+'.zip');assert len(raw)==api['size_in_bytes']and H(raw)==api['digest'][7:]
        assert api['workflow_run']['head_sha']==SCI and api['workflow_run']['id']==48563336004
        z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()))
        pins={}
        for name in z.namelist():
            assert not name.startswith('/')and'..'not in name.split('/');b=z.read(name);pins[name]=dict(bytes=len(b),sha256=H(b))
        source=json.loads(z.read('SOURCE.json'));result=json.loads(z.read('RESULT.json'));build=json.loads(z.read('component/BUILD.json'));producer=json.loads(z.read('component/RESULT.json'))
        assert source['actual_source']==result['actual_source']==build['actual_source']==producer['actual_source']==SCI
        opt=build['optimization'];compiler=build['compiler_sha256'];assert compiler in COMPILERS and opt in ('O0','O2')and result['compiler_sha256']==compiler
        assert (compiler,opt)not in contexts;contexts.add((compiler,opt))
        for name,pin in source['source_files'].items():
            b=z.read('SOURCE_SNAPSHOT/'+name);assert H(b)==pin and b==git('show',SCI+':'+name);source_pins[name]=pin
            assert git('show','HEAD:'+name)==b,('Changed actual native dependency',name)
        assert '.github/workflows/nomacro-science56.yml'in source['source_files']
        assert z.read('component/driver56.f90').decode().replace('\r\n','\n')==driver_source().replace('\r\n','\n')
        for name,pin in build['source_sha256'].items():
            normalized=name.replace('\\','/')
            if normalized.endswith('/driver56.f90'):assert H(z.read('component/driver56.f90'))==pin
            else:
                match=[n for n in source['source_files']if normalized.endswith('/'+n)];assert len(match)==1,(name,match)
                b=z.read('SOURCE_SNAPSHOT/'+match[0]);assert pin in (H(b),H(b.replace(b'\n',b'\r\n')))
        for name,pin in build['pure_helper_sha256'].items():
            b=z.read('SOURCE_SNAPSHOT/'+name);assert pin in (H(b),H(b.replace(b'\n',b'\r\n')))
        assert build['exit_code']==0 and build['compiler_link_commands']==result['compile_link_commands']==1
        assert H(z.read('component/binding56.exe'))==producer['executable_sha256']
        assert result['component_processes']==producer['component_processes']==14 and result['binding_calls']==42
        assert not result['actual_soil_phase_state_producer_qualified']and not result['soil_freezing_curve_qualified']and not result['whole_SWAP_energy_qualified']
        assert producer['model_executions']==producer['original_model_periods']==producer['excluded_pair_actual_selections']==0
        rows=[]
        for name,status in EXPECTED.items():
            base='component/'+name+'/'
            inputs=json.loads(z.read(base+'INPUT.json'));c,h=inputs['caloric'],inputs['hydraulic'];assert inputs['expected_status']==status
            buf=Text();write_packet(buf,c);assert buf.value==z.read(base+'caloric.txt').decode().replace('\r\n','\n')
            binding_packet(buf,h);assert buf.value==z.read(base+'binding.txt').decode().replace('\r\n','\n')
            for prefix in ('phase','binding'):
                before=z.read(base+prefix+'-before.bin');after=z.read(base+prefix+'-after.bin');assert before==after
                key=name+'/'+prefix
                if key in cross_images:assert cross_images[key]==before,('Different native input image',api['id'],key)
                else:cross_images[key]=before
            for prefix in ('control','control-binding'):assert z.read(base+prefix+'-before.txt')==z.read(base+prefix+'-retry.txt')
            lines=z.read(base+'binding-result.txt').decode().splitlines();flags=lines[0].split()
            assert int(flags[0])==status and(flags[2]=='T')==(status==0)and flags[3:]==['F','F']
            parent=parse(Text(z.read(base+'parent-result.txt').decode()));ref=observe(c);assert ref==json.loads(z.read(base+'INDEPENDENT_CALORIC.json'))
            with localcontext()as ctx:
                ctx.prec=100;ex=D.from_float
                masses=[[sum(ex(c[key][i][j])for i,p in enumerate(c['phase'])if p in(1,2,3))-ex(h['water'+str(k)][j])for j in range(len(h['water0']))]for k,key in enumerate(('m0','m1'))]
                ports={key:[sum(ex(c[key][i][j])for i,p in enumerate(c['phase'])if p in(1,2,3))-ex(h[key][j])for j in range(len(h[key]))]for key in('face','source_in','source_out')}
                water=[ex(h['water1'][j])-ex(h['water0'][j])-ex(h['face'][j])+ex(h['face'][j+1])-ex(h['source_in'][j])+ex(h['source_out'][j])for j in range(len(h['water0']))]
                maxima=[max(abs(v)for row in masses for v in row),max(abs(v)for row in ports.values()for v in row),max(map(abs,water))]
                if int(flags[1])==0:
                    assert len(lines)==10
                    for line,value in zip(lines[1:4],maxima):assert abs(D(line)-value)<=D('1e-30')
                    for line,vector in zip(lines[4:],[*masses,ports['face'],ports['source_in'],ports['source_out'],water]):
                        vals=list(map(D,line.split()));assert len(vals)==len(vector)and all(abs(a-b)<=D('1e-30')for a,b in zip(vals,vector))
                local_mass=max(abs(D(v))for v in ref['mass_residual']);local_energy=max(abs(D(v))for v in ref['energy_residual'])
                if status==0:
                    assert max(maxima)<=ex(1e-12)and local_mass<=ex(1e-12)and local_energy<=ex(1e-5)
                    assert parent['admissible']and not parent['phase_equilibrium']and not parent['whole_swap']
                    for key,values in ref.items():
                        tol=[D('6.25e-14'),D('6.25e-14'),D('6.25e-7')]if key=='columns'else[D('6.25e-14')if key in('mass_residual','phase_column')else D('6.25e-7')]*len(values)
                        assert len(parent[key])==len(values)and all(abs(ex(v)-D(f))<=t for v,f,t in zip(parent[key],values,tol))
                else:assert not parent['admissible']and not parent['evaluated']
                if name=='opposite-local-water-errors':assert sum(masses[0])==sum(masses[1])and maxima[0]>ex(1e-12)and local_mass==local_energy==0
                elif name in('extra-throughflow','extra-cancelling-gross-sources'):assert maxima[1]==1 and maxima[2]==0 and int(flags[1])==0
                elif name=='stacked-endpoint-tolerances':assert maxima[0]<=ex(1e-12)and maxima[1]==0 and maxima[2]>ex(1e-12)
                elif name=='unknown-active-donor':assert c['face'][0][0]>0 and c['boundary_t_known'][0][0]is False and int(flags[1])==1
                elif name=='opposite-local-heat-errors':assert D(ref['columns'][2])==0 and local_energy==1 and int(flags[1])==5
            rows.append(dict(name=name,status=status,binding_maxima_kg_m2=list(map(str,maxima)),maximum_caloric_mass_residual_kg_m2=str(local_mass),maximum_caloric_energy_residual_J_m2=str(local_energy),input_bytes_unchanged=True,clean_same_process_retry_exact=True))
        results.append(dict(original_HTTP_id=api['id'],original_HTTP_bytes=len(raw),original_HTTP_sha256=H(raw),optimization=opt,compiler_sha256=compiler,actual_binary_source=SCI,executable_sha256=producer['executable_sha256'],original_members=pins,contexts=rows))
    assert contexts=={(c,o)for c in COMPILERS for o in('O0','O2')}
    report=dict(status='INDEPENDENT_NATIVE_FOUR_FULL_WATER_AND_CALORIC_RECEIPT_INTERFACE_PASS',actual_reader_source=reader,original_scientific_actor=SCI,original_run_id=48563336004,raw_data=DATA,raw_path=RAW,raw_sha256=SHA,variants=results,source_dependency_sha256=source_pins,all_original_HTTP_members_crc_and_sha_read=True,all_four_native_input_snapshots_exact=True,two_valid_contexts_per_variant=True,twelve_actual_refusals_per_variant=True,actual_compile_link_commands=4,actual_component_processes=56,actual_binding_calls=168,downloaded_binaries_executed=False,compiler_executions=0,model_executions=0,original_model_periods=0,whole_SWAP_energy_qualified=False,actual_soil_phase_state_producer_qualified=False,soil_freezing_curve_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(report,indent=2));print(report['status']);return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);read(p.parse_args().output)
