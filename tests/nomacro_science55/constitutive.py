"""Independent 100-digit MvG/face/local laws at the already observed points."""
import argparse
import copy
from decimal import Decimal as D, localcontext
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import subprocess
import zipfile
from read_equations import equation_frames,materials

ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
B=lambda s:D.from_float(float(s))


def power(x,p):
    assert x>0
    return (p*x.ln()).exp()


def law(head,cof):
    r,s,ks,alpha,lam,n,m=cof[:7]
    assert head<D('-.01') and alpha>0 and n>1 and 0<m<1 and s>r and ks>0
    assert cof[8]==0 and cof[21]==cof[22]==0
    assert abs(m-(1-1/n))<=D(16)*D(2)**-52
    theta=r+(s-r)/power(1+power(abs(alpha*head),n),m)
    se=(theta-r)/(s-r)
    assert 0<se<cof[10]<1,'Outside selected ordinary unsaturated branch'
    k=ks*power(se,lam)*(1-power(1-power(se,1/m),m))**2
    return theta,k


def assess(frame,material,origin):
    lines=frame.decode().splitlines();header=lines[0].split()
    n=int(header[3]);bot=int(header[4]);top=header[5]=='T'
    assert n==34 and bot==6 and material['swsophy']==0 and material['swkmean']==2
    assert material['sw_use_elas']==0
    rows=[list(map(B,l.split()[2:]))for l in lines[1:]]
    assert len(rows)==n
    dt=B(header[2]);qtop,qbot=map(B,header[8:10])
    with localcontext() as ctx:
        ctx.prec=100;eps=D(2)**-52
        theta=[];theta0=[];ks=[];actual_k=[];theta_errors=[];k_errors=[];means=[]
        for i,(row,node) in enumerate(zip(rows,material['actual_material'])):
            assert node['hydraulic_model']==1 and D(node['hysteresis_index'])==-1
            assert D(node['frost_factor'])==1
            cof=list(map(D,node['actual_original_cofgen']))
            t,k=law(row[13],cof);t0,_=law(B(origin[i]),cof)
            actual=D(node['conductivity_cm_day'])
            assert abs(row[3]-t)<=128*eps*max(D(1),abs(t)),('Retention',i)
            assert abs(row[2]-t0)<=128*eps*max(D(1),abs(t0)),('Origin retention',i)
            assert abs(actual-k)<=4096*eps*max(abs(k),D('1e-300')),('Conductivity',i,str(actual-k))
            theta.append(t);theta0.append(t0);ks.append(k);actual_k.append(actual)
            theta_errors.extend((abs(row[3]-t),abs(row[2]-t0)));k_errors.append(abs(actual-k))
        for i in range(1,n):
            # Literal original SWKMEAN2 is same-thickness weighting.
            observed_mean=(rows[i-1][0]*actual_k[i-1]+rows[i][0]*actual_k[i])/(rows[i-1][0]+rows[i][0])
            assert abs(rows[i][7]-observed_mean)<=128*eps*max(abs(observed_mean),D('1e-300')),('Face law',i)
            means.append((rows[i-1][0]*ks[i-1]+rows[i][0]*ks[i])/(rows[i-1][0]+rows[i][0]))
        residuals=[]
        for i,row in enumerate(rows):
            dz,fraction,_,_,sink,source,root,kup,_,_,_,_,_,head,spacing,_=row
            terms=[(theta[i]-theta0[i])*fraction*dz/dt,sink,-source,root]
            if i:
                grad=(rows[i-1][13]-head)/spacing+1
                terms.append(-means[i-1]*grad)
            elif top:
                # This is the actual measured exterior boundary port, not an
                # invented atmospheric/pond constitutive or donor heat law.
                grad=(B(header[14])-head)/spacing+1
                terms.append(-kup*grad)
            else:terms.append(qtop)
            if i<n-1:
                grad=(head-rows[i+1][13])/rows[i+1][14]+1
                terms.append(means[i]*grad)
            else:terms.append(-qbot)
            residuals.append(sum(terms,D(0)))
        return dict(node_relations=n,independent_interior_face_relations=n-1,
            maximum_theta_representation_difference=str(max(theta_errors)),
            maximum_conductivity_representation_difference_cm_day=str(max(k_errors)),
            maximum_independent_physical_local_residual_cm_day=str(max(map(abs,residuals))),
            maximum_independent_integrated_residual_cm=str(max(map(abs,residuals))*dt),
            independent_column_residual_cm_day=str(sum(residuals,D(0))),
            original_ordinary_unsaturated_mvg_and_face_relations_pass=True,
            physical_local_residual_target_pass=max(map(abs,residuals))<=D('1e-9'))


def main(directory,provider,output):
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
    raw=(provider/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP').read_bytes()
    assert H(raw)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        readswap=z.read('SWAP/readswap.f90').decode('cp1252')
        functions=z.read('SWAP/functions.f90').decode('cp1252')
        assert readswap.count('fl_use_tables = .TRUE.')==1
        assert 'else if (swsophy == 0) then' in readswap
        assert 'fl_use_kh_power = RDinqr(\'h_power\')' in readswap
        assert '(dzup * kup + dzlow * klow) / (dzup + dzlow)'in functions
        source_units={n:H(z.read('SWAP/'+n))for n in ('readswap.f90','MOD_MvG_functions.f90','functions.f90')}
    text=(directory/'case/swap.swp').read_text(encoding='cp1252')
    text='\n'.join(l.split('!',1)[0]for l in text.splitlines()if not l.lstrip().startswith('*'))
    assert re.search(r'(?im)^\s*SWSOPHY\s*=\s*0\s*$',text)
    assert re.search(r'(?im)^\s*SWHYST\s*=\s*0\s*$',text)
    assert not re.search(r'(?i)\bh_power\b',text)
    producer=json.loads((directory/'RESULT.json').read_bytes())
    eq=(directory/'case/science07-richards.txt').read_bytes()
    mat=(directory/'case/science55-material.txt').read_bytes()
    assert H(eq)==producer['local_equation_observation_sha256']
    assert H(mat)==producer['material_observation_sha256']
    b=(directory/'case/accepted-origin.bin').read_bytes();assert len(b)==3928
    origin=struct.unpack_from('<490d',b,8)[:34]
    frames=equation_frames(eq);material=materials(mat)
    reports=[dict(role=role,**assess(f,m,origin))for role,f,m in zip(
        ('original_unrevalidated_retry','clean_direct_reference'),frames,material)]
    corrupted=copy.deepcopy(material[0])
    corrupted['actual_material'][0]['conductivity_cm_day']=str(D(corrupted['actual_material'][0]['conductivity_cm_day'])*D('1.01'))
    try:assess(frames[0],corrupted,origin)
    except AssertionError:control='FORGED_NODAL_CONDUCTIVITY_WITH_UNCHANGED_F_REJECTED'
    else:raise AssertionError('Constitutive drift admitted')
    result=dict(status='INDEPENDENT_100_DIGIT_OBSERVED_MVG_AND_INTERIOR_FACE_LAWS_READ',
        actual_reader_source=actual,actual_reader_sha256=H(Path(__file__).read_bytes()),
        original_build_source=producer['actual_binary_source'],actual_original_source_unit_sha256=source_units,
        actual_case_swsophy0_hysteresis0_no_power_input=True,
        original_source_initializes_tables_and_power_false_before_explicit_branches=True,
        contexts=reports,false_constitutive_control=control,
        all_prospective_local_physical_residual_targets_pass=all(r['physical_local_residual_target_pass']for r in reports),
        scope='Only these already observed ordinary unsaturated MvG points, given actual measured exterior boundary/source/root fluxes. No general atmosphere/pond, root physiological, or thermal-port law qualification.',
        complete_exterior_energy_for_this_water_only_probe_qualified=False,
        original_B1_heat_defect_established=False,production_repair_selected=False,
        whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--provider',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.directory,a.provider,a.output)
