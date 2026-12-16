"""Explicit manufactured Snow/ET/heat inputs; original soil coefficients literal."""
import argparse,hashlib,json,pathlib,re,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
BASE='a1b92baadcd1df91963de3ce7c1afd7aa0061ab0'
def prepare(output):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    output.mkdir(exist_ok=False);source=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook';case=output/'case'
    before={p.relative_to(source).as_posix():H(p.read_bytes()) for p in source.rglob('*') if p.is_file()}
    shutil.copytree(source,case);path=case/'swap.swp';text=path.read_text(encoding='cp1252')
    def value(key):
        rows=re.findall(r'(?mi)^[ \t]*'+key+r'[ \t]*=[ \t]*([^!\r\n]+)',text);assert len(rows)==1;return rows[0].strip()
    assert float(value('SNOWCOEF'))==.3 and float(value('SNOWINCO'))==22
    changes=dict(TSTART='2002-05-01',TEND='2002-05-04',SWCROP='0',SWETR='1',SWDIVIDE='0',SWSNOW='1',
        SWIRFIX='0',SWMACRO='0',SWTILL='0',SWFROST='0',SWSOLU='0',SWHYST='0',SWHEA='1',SWCALT='2',
        SWMETDETAIL='0',SWRAIN='0',SWTOPBHEA='1',SWBOTBHEA='1',SWKIMPL='0',SWSOPHY='0',SWMONTH='0')
    for key,v in changes.items():
        pattern=r'(?mi)^([ \t]*'+key+r'[ \t]*=[ \t]*)([^!\r\n]+)'
        text,count=re.subn(pattern,lambda m:m[1]+v+' ',text)
        if key=='SWTILL' and count==0:
            assert v=='0' # Explicitly inactive; no tillage parameters synthesized.
            text+='\n  SWTILL = 0 ! Energy28 explicit inactive tillage\n'
        else:assert count==1,(key,count)
    assert not re.search(r'(?mi)^[ \t]*SWSUBLIM[ \t]*=',text) # Actual original optional default0.
    text+='\n* Energy28 manufactured control: existing SnowCoef0.3/SnowInco22 preserved; ETref0/Tair2 in May.\n'
    path.write_text(text,encoding='cp1252',newline='\n')
    met=case/'283.met';lines=met.read_text(encoding='cp1252').splitlines();count=0
    for i,line in enumerate(lines):
        row=line.split(',')
        if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in ('01','02','03'):
            row[5]=row[6]='2.0';row[9]=row[10]=row[11]='0.0';lines[i]=','.join(row);count+=1
    assert count==3;met.write_text('\n'.join(lines)+'\n',encoding='cp1252',newline='\n')
    after={p.relative_to(case).as_posix():H(p.read_bytes()) for p in case.rglob('*') if p.is_file()}
    assert set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met'}
    # No production temperature, melt, phase inventory or residual was read.
    # The nonconductive control heater amount is a fixed pre-execution input.
    forcing=output/'energy28.dat'
    forcing.write_text('ENERGY28_ORIGINAL_DAY_SNOW_SOIL_V1\n0\n0 15 15 15 15 15\n15 15\n'
        '0\n2100 -50 50\nEXPLICIT_CONTROL_CP_ICE_2100_NOT_HISTORICAL\n3\n'
        '1 2001480 0 0 1 1 1\n2 2001480 0 0 1 1 1\n3 2001480 0 0 1 1 1\n',encoding='ascii',newline='\n')
    roles=dict(role='Manufactured bare positive-Snow/ETref0/Tair2/prescribed independent heat/G0 scenario; not measured weather or historical calibration',
        actual_materializer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
        source_baseline=BASE,source_case=str(source.relative_to(ROOT)),original=before,controlled=after,
        explicit_selector_and_date_changes=changes,existing_snow_coefficient=.3,existing_initial_snow_cm=22,
        original_soil_coefficients_and_all_other_case_files_literal=True,forcing_sha256=H(forcing.read_bytes()),
        forcing_contract='Prospective Energy28; no application parser/model qualification yet',
        source_et_columns='Original MET header ETref index10 (mm/day) and Wet index11; actual original daily SWETR1 reader',
        altered_weather_rows=3,original_time_step_limits_unchanged=True,original_application_temperature_profile_unchanged=True,
        external_nonconductive_heat_J_m2_day=2001480,contact_J_cm2_K=0,
        actual_production_outputs_used_to_generate_heat=False,compiler_executions=0,model_executions=0,
        excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False)
    (output/'INPUT_ROLES.json').write_text(json.dumps(roles,indent=2)+'\n');print(json.dumps({k:v for k,v in roles.items() if k not in ('original','controlled')}));return case,forcing,roles
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.output.resolve())
