"""Falsify source/admission drift; never compile or execute closed owners."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science55.current_scope import check,tree,blob,row_for,validate,FCI


def main():
    check();current=tree('HEAD');passed=0;cases=[]
    for path in ['app/hybrid_water/daily_host.py','tests/nomacro_science53/verify.py',
                 'tests/nomacro_science54/newton_wrapper.f90','tests/nomacro_science54/read_native.py']:
        altered=blob('HEAD',path)+b'\n! Unadmitted drift\n'
        candidate=dict(current);candidate[path]=row_for(altered);cases.append((candidate,{path:altered}))
    candidate=dict(current);candidate['app/soil_energy54/unknown.f90']=row_for(b'unknown')
    cases.append((candidate,{'app/soil_energy54/unknown.f90':b'unknown'}))
    altered=blob('HEAD',FCI)+b'\n# Changed old shared authority\n'
    candidate=dict(current);candidate[FCI]=row_for(altered);cases.append((candidate,{FCI:altered}))
    candidate=dict(current);del candidate['app/hybrid_water/daily_host.py'];cases.append((candidate,{}))
    for candidate,changes in cases:
        try:validate(candidate,lambda name:changes[name] if name in changes else blob('HEAD',name))
        except AssertionError:passed+=1
        else:raise AssertionError('Unadmitted source drift accepted')
    assert passed==7
    print('SCIENCE55_CURRENT_SOURCE_FALSIFICATION_PASS',passed,'controls, compiler=0, model=0')


if __name__=='__main__':main()
