"""Independent native pointwise laws from original-object theta/dz witnesses."""
from decimal import Decimal,localcontext
import json,math,struct
from mean7_constituents61_archive_science import H,scalar,geometry
from mean7_constituents61_module_science import input_values
from coefficient55_checkpoint_science import native_records


def densities(raw):
    lines=raw.decode('cp1252').splitlines();at=next(i for i,line in enumerate(lines) if line.split()[:2]==['ORES','OSAT'])
    header=lines[at].split();result=[]
    for line in lines[at+1:]:
        value=line.split('!',1)[0].strip()
        if not value:continue
        if value.startswith('*'):break
        fields=value.split();assert len(fields)==len(header);result.append(float(fields[header.index('BDENS')]))
    assert len(result)==2
    return result


def law(witness,native,end,inputs,row):
    n=struct.unpack_from('<i',witness)[0];assert n==34 and len(witness)==4+16*n
    theta=struct.unpack_from('<34d',witness,4);widths=struct.unpack_from('<34d',witness,4+8*n)
    assert all(math.isfinite(v) and v>0 for v in (*theta,*widths)) and widths==geometry(inputs['Kavg_Szymkiewicz_0001_0034.unf'])
    water_error=abs(math.fsum(v*dz for v,dz in zip(theta,widths))-row['stock_end_cm'][0]);assert water_error<=1e-10
    records=native_records(end);integer=lambda i:struct.unpack('<i',records[i])[0]
    assert integer(2)==n and integer(5)==0;at=6;evaporation=integer(at);assert evaporation in (0,1,2)
    at+=1+(1 if evaporation==1 else 2 if evaporation==2 else 0)
    assert integer(at)==0 and integer(at+1)==0;kind=integer(at+2);assert kind in (1,2)
    dissolved=struct.unpack('<34d',records[at+3]);assert all(math.isfinite(v) and v>=0 for v in dissolved)
    with localcontext() as context:
        context.prec=80;D=Decimal.from_float
        if kind==1:
            conserved=struct.unpack_from('<36d',native,48)[:n];assert native[:8]==b'S5MCT061'
            layers=struct.unpack('<34i',native_records(inputs['Kavg_Szymkiewicz_0001_0034.unf'])[1])
            rho=densities(inputs['swap.swp']);sorption=scalar(inputs['swap.swp'],'SWSP')==1
            kf=input_values(inputs['swap.swp'],'KF') if sorption else [0.,0.]
            exponent=scalar(inputs['swap.swp'],'FREXP') if sorption else 1.
            cref=scalar(inputs['swap.swp'],'CREF') if sorption else 1.
            errors=[]
            for t,c,m,dz,layer in zip(theta,dissolved,conserved,widths,layers):
                forward=D(t)*D(c)+D(rho[layer-1])*D(kf[layer-1])*D(cref)*(D(c)/D(cref))**D(exponent)
                errors.append(abs(forward-D(m))*D(dz))
            l1=sum(errors);assert l1<=Decimal('1e-10')
            return dict(status='INDEPENDENT_NATIVE_ORIGINAL_THETA_CML_CMSY_FREUNDLICH_LAW_PASS',
                        water_volume_error_cm=water_error,integrated_absolute_constitutive_error_mg_cm2=str(l1),nodes=n,
                        actual_native_theta_dz_sha256=H(witness),CDE_sorption=sorption)
        size=40+16*(n+24);cache_at=len(native)-332-size
        method=int(scalar(inputs['swap.dra'],'DRAMET'));levels=int(scalar(inputs['swap.dra'],'NRLEVS')) if method==3 else 1
        offset=cache_at-(8*(3*n+41+levels)+20);amount=struct.unpack_from('<34d',native,offset)
        stock=row['age_state_cm_day'][:3];limit=8192*2**-52*max(1.,*map(abs,stock))
        errors=[abs(D(t)*D(c)-D(m))*D(dz) for t,c,m,dz in zip(theta,dissolved,amount,widths)]
        assert all(error<=D(limit) for error in errors)
        return dict(status='INDEPENDENT_NATIVE_ORIGINAL_THETA_AGEML_AGEMSY_NODE_LAW_PASS',
                    water_volume_error_cm=water_error,maximum_node_AGE_law_error_cm_day=str(max(errors)),
                    integrated_absolute_AGE_law_error_cm_day_additional_metric=str(sum(errors)),
                    integrated_AGE_metric_is_owning_acceptance=False,unchanged_owning_node_scaled_limit_cm_day=limit,
                    nodes=n,actual_native_theta_dz_sha256=H(witness))
