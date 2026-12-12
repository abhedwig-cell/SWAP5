"""Read literal original conductive model and distinguish stock from conduction.

This is source/algebra evidence, never a new thermal numerical qualification.
"""
import argparse
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
ZIP_SHA='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
E52='b488b39acf365a54e43f3fe1764042235a83919c'
E52_PATH='integration/nomacro-energy52/AUDIT/ENERGY52_SCIENCE_CLOSURE_V1.zip'
E52_SHA='56ef8973bb08fcd01985a0d149a6067bd0cfa76e75ea153f36381fc704a39aba'

def main(provider,output):
    def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
    assert not git('status','--porcelain')
    actual=git('rev-parse','HEAD').decode().strip()
    raw=(provider/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP').read_bytes()
    assert H(raw)==ZIP_SHA
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        body=z.read('SWAP/temperature.f90')
    text=body.decode('cp1252');lines=text.splitlines()
    numerical=text[text.index('   subroutine temperature_numeric(task)'):text.index('      subroutine DeVries')]
    selected={
      'midpoint_water_material':'theave(1:numnod) = 0.5d0 * (theta(1:numnod) + thetm1(1:numnod))',
      'original_material_call':'call DeVries(2, theave, heacap, heacnd)',
      'interior_capacity_diagonal':'thomb(i) = heacap(i) - thoma(i) - thomc(i)',
      'interior_old_temperature_rhs':'thomf(i) = heacap(i) * tmpold(i)',
      'fixed_temperature_contact':'thomf(i) = heacap(i) * tmpold(i) - thoma(i) * TeTop',
      'specified_top_heat_flux':'thomf(i) = heacap(i) * tmpold(i) + QTtop * dt/dz(i)',
      'zero_lower_conduction':'qhbot    = 0.0d0',
      'lower_fixed_temperature':'thomf(i)  = heacap(i) * tmpold(i) - thomc(i) * TeBot',
      'two_condition_top_constraint':'thomf(i) = TeTop - disnod(i)/heacon(i) * QTtop',
      'original_linear_capacity':'HeaCap(1:numnod) = (fQuartz(layer(1:numnod))*cdQuartz + fClay(layer(1:numnod))*cdClay + fOrg(layer(1:numnod))*cdOrg + theta(1:numnod)*cdWat + fAir(1:numnod)*cdAir) * 1.0d-6',
      'bounded_air_volume':'fAir(1:numnod) = dmax1(0.0d0, THETAS(1:numnod) - theta(1:numnod))'}
    matches={}
    for role,expression in selected.items():
        at=[i+1 for i,line in enumerate(lines) if line.strip()==expression]
        assert at,(role,'Literal source changed')
        matches[role]=dict(lines=at,literal=expression)
    # These are actual declarations, not a claim that an unimported physical
    # contribution vanishes. Original numerical model is a conduction model.
    imports=[l.strip() for l in numerical.splitlines() if l.strip().lower().startswith('use ')]
    assert 'use variables,          only: theta, thetm1' in imports
    assert 'use variables,          only: t1900, dt, thetsl' in imports
    assert all(not any(w in l.lower() for w in ('qrot','qtop','qssdi','qdra'))for l in imports)
    # Exact symbolic coefficient identity for the linear-mixture domain. There
    # are no manufactured temperatures, water amounts or extra model intervals.
    inventory={'C1T1':F(1),'C0T0':F(-1)}
    conduction={'C1T1':F(1,2),'C0T1':F(1,2),'C1T0':F(-1,2),'C0T0':F(-1,2)}
    difference={k:inventory.get(k,F(0))-conduction.get(k,F(0)) for k in set(inventory)|set(conduction)}
    expected={'C1T1':F(1,2),'C0T1':F(-1,2),'C1T0':F(1,2),'C0T0':F(-1,2)}
    assert difference==expected
    inherited=git('show',E52+':'+E52_PATH)
    assert H(inherited)==E52_SHA
    result=dict(status='ORIGINAL_CONDUCTIVE_SOURCE_AND_EXACT_SYMBOLIC_STOCK_CONTRACT_READ',
      actual_reader_source=actual,reader_sha256=H(Path(__file__).read_bytes()),
      original_archive_sha256=ZIP_SHA,member='SWAP/temperature.f90',member_sha256=H(body),
      original_numerical_imports=imports,literal_source_evidence=matches,
      exact_identity='C1*T1-C0*T0 - ((C1+C0)/2)*(T1-T0) = ((C1-C0)/2)*(T1+T0)',
      symbolic_coefficients={k:str(v)for k,v in sorted(difference.items())},
      identity_scope='Fixed solid composition and porosity, original linear mixture with theta0 and theta1 within [0,theta_s]; energy per volume times unchanged dz. Not frozen soil or changing geometry.',
      interpretation='The original midpoint-capacity conduction increment alone is not the complete inventory increment when capacity changes. Net physical residual additionally requires actual water/gas donor/export enthalpy and all active boundary ports; the identity alone is not an observed B1 heat error.',
      E52_retained=dict(data=E52,path=E52_PATH,sha256=H(inherited),actual_Git_bytes_read=True,
                        original_native_scientific_identity_unchanged=True),
      no_new_full_energy_promotion=True,original_B1_heat_defect_established=False,
      production_repair_selected=False,whole_SWAP_energy_qualified=False,
      historical_scientific_equivalence='NOT_QUALIFIED',
      model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(result,indent=2,ensure_ascii=True)+'\n').encode())
    print(json.dumps({k:v for k,v in result.items() if k not in ('literal_source_evidence','original_numerical_imports')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.provider,a.output)
