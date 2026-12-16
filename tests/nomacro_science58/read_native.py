"""Read all original native archives in memory, never execute downloaded code."""
import argparse,hashlib,io,json,struct,subprocess,sys,zipfile
from decimal import localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy13'))
from tests.nomacro_science58.native_variant import read_native_variant,SCI,COMPILERS,REQUIRED
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='b08a531e2b8b025e5e66ebfc6f80391cd5d47a06';RAW='integration/nomacro-science58/RAW/SCIENCE58_NATIVE_ORIGINAL_HTTP_V1.zip';SHA='3693a188c18a5ba30e07cb69014b1f947b6dd771f86c34edfa519983269026f2'
LOCAL='1134c9c3f8e8f846063553193593bb2deb8cc4a5';LOCAL_PATH='integration/nomacro-science58/RAW/SCIENCE58_LOCAL_OPEN_PHYSICAL_AND_GROSS_DONOR_V1.zip';LOCAL_SHA='182114c4aad9dfd6d2dd2b4a72928b83664718885ff83aefc61248239e1c3fb4'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
class View:
    def __init__(self,z,p='component'):self.rootzip=z;self.prefix=p
    def __truediv__(self,name):return View(self.rootzip,self.prefix+'/'+str(name))
    def read_bytes(self):return self.rootzip.read(self.prefix)
    def read_text(self):return self.read_bytes().decode().replace('\r\n','\n')
def archive(data,path,sha):
    b=git('show',data+':'+path);assert H(b)==sha;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
    for name,pin in mf['files'].items():
        raw=z.read(pin.get('member',name));assert len(raw)==pin['bytes']and H(raw)==pin['sha256']
    return z,mf

def read(output):
    assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip()
    z,mf=archive(DATA,RAW,SHA);local,lm=archive(LOCAL,LOCAL_PATH,LOCAL_SHA)
    assert mf['scientific_actor']==SCI and mf['original_run_id']==48592303022
    apis=json.loads(z.read('ORIGINAL_ARTIFACTS_API.json'));jobs=json.loads(z.read('ORIGINAL_JOBS_API.json'))
    assert len(apis)==len(jobs)==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in jobs)
    reports=[];contexts=set();source_pins={};word_images={};cross_equal=True
    with localcontext()as ctx:
        ctx.prec=100
        for api in apis:
            body=z.read('original-http/'+str(api['id'])+'.zip');assert len(body)==api['size_in_bytes']and H(body)==api['digest'][7:]
            assert api['workflow_run']['head_sha']==SCI and api['workflow_run']['id']==48592303022
            native=zipfile.ZipFile(io.BytesIO(body));assert native.testzip()is None and len(native.namelist())==len(set(native.namelist()))
            pins={}
            for name in native.namelist():
                assert not name.startswith('/')and'..'not in name.split('/');b=native.read(name);pins[name]=dict(bytes=len(b),sha256=H(b))
                if name.startswith('component/')and name.endswith('.bin')and len(b)==176 and struct.unpack_from('<q',b)[0]==0x53354F50454E3538:
                    if name in word_images:cross_equal=cross_equal and word_images[name]==b
                    else:word_images[name]=b
            source=json.loads(native.read('SOURCE.json'));observed=json.loads(native.read('RESULT.json'));build=json.loads(native.read('component/BUILD.json'))
            assert source['actual_source']==observed['actual_source']==build['actual_source']==SCI
            for name,pin in source['source_files'].items():
                b=native.read('SOURCE_SNAPSHOT/'+name);assert H(b)==pin and b==git('show',SCI+':'+name)
                assert git('show','HEAD:'+name)==b,('Changed actual native dependency',name);source_pins[name]=pin
            assert '.github/workflows/nomacro-science58.yml'in source['source_files']
            for name in REQUIRED:assert git('show',SCI+':'+name)==git('show','30deeb9e765cdcb1aee38069b8d4a0b6c9f9998a:'+name)
            context=(build['compiler_sha256'],build['optimization']);assert context not in contexts;contexts.add(context)
            r=read_native_variant(View(native));assert len(r['contexts'])==8 and len(r['gross_zero_net_zero_heat_discriminator'])==3
            assert observed['accepted_open_thermal_intervals']==11 and observed['component_processes']==2 and observed['compiler_link_commands']==1
            assert observed['excluded_pair_actual_selections']==0 and not observed['whole_SWAP_energy_qualified']and not observed['canonical_admitted']
            r.update(original_HTTP_id=api['id'],original_HTTP_bytes=len(body),original_HTTP_sha256=H(body),compiler_sha256=build['compiler_sha256'],original_members=pins)
            reports.append(r)
    assert contexts=={(c,o)for c in COMPILERS for o in('O0','O2')}
    result=dict(status='INDEPENDENT_NATIVE_FOUR_OPEN_SOIL_PHASE_FULL_ENERGY_GROSS_DONOR_REFUSAL_AND_COLD_PASS',actual_reader_source=reader,original_scientific_actor=SCI,original_run_id=48592303022,raw_data=DATA,raw_path=RAW,raw_sha256=SHA,variants=reports,source_dependency_sha256=source_pins,all_original_HTTP_members_crc_and_sha_read=True,all_four_native_physical_continuation_words_exact=cross_equal,cross_host_exact_word_equality_is_observation_not_substitute_for_fixed_physical_budgets=True,actual_compile_link_commands=4,actual_component_processes=8,actual_accepted_open_thermal_intervals=44,actual_trial_calls=216,bounded_prescribed_liquid_flux_physical_phase_full_energy_native_four_qualified=True,general_coupled_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,downloaded_binaries_executed=False,compiler_executions=0,model_executions=0,original_model_periods=0,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2));print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);read(p.parse_args().output)
