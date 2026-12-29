"""Decode actual AGE tail and original affine water law without stream rewriting."""
from pathlib import Path
import argparse,hashlib,json,math,struct,zipfile
from coefficient55_checkpoint_science import native_records
H=lambda b:hashlib.sha256(b).hexdigest()


def observe(profile,build,inputs):
    profile,build,inputs=map(Path,(profile,build,inputs));q=json.loads((profile/'RESULT.json').read_bytes());meta=json.loads((build/'BUILD.json').read_bytes())
    assert q['actual_BUILD_sha256']==H((build/'BUILD.json').read_bytes())
    n=meta['project']['nodes'];native=meta['identity']['external_coefficient55'];entries=native['input_domain'][3];tw=entries*native['input_domain'][2];words=native['actual_input_bit_words']
    assert native['input_domain'][0] in (5801,5802) and native['process58']['kind']=='age' and native['native_codec'] in ('S5CAI058','S5CAC058','S5GAI058','S5GAC058') and words==6*tw+12*n
    lines=(inputs/'swap.swp').read_text(encoding='cp1252').splitlines()
    at=next(i for i,s in enumerate(lines) if s.split()[:2]==['ISUBLAY','ISOILLAY']);layers=[];widths=[]
    for line in lines[at+1:]:
        value=line.split('!',1)[0].strip()
        if not value:continue
        if value.startswith('*'):break
        sub,lay,size,count=value.split();count=int(count)
        layers.extend([int(lay)]*count);widths.extend([float(size)/count]*count)
    assert len(layers)==len(widths)==n
    paths=sorted((profile/'trajectory').glob('accepted-column-1-day-*.zip'))
    for root in sorted(profile.glob('own-cold-*')):
        if root.is_dir() and not root.name.endswith('-origin'):paths.extend(sorted(root.glob('accepted-column-1-day-*.zip')))
    out=[]
    for path in paths:
        with zipfile.ZipFile(path) as z:
            receipt=json.loads(z.read('checkpoint.json'));raw=z.read('macro.bin');end=z.read('result.end')
            assert receipt['binding']==meta['binding'] and all(H(z.read(name))==digest for name,digest in receipt['files'].items())
        row=receipt['receipt'];records=native_records(end);heads=struct.unpack('<'+str(n)+'d',records[3]);assert list(heads)==row['pressure_head_cm']
        assert raw[:8]==native['native_codec'].encode() and struct.unpack_from('<i',raw,8)[0]==n
        block=raw[-344-16*words:-344];assert len(block)==16*words and block[:8*words]==block[8*words:]
        values=struct.unpack('<'+str(words)+'d',block[:8*words]);assert all(map(math.isfinite,values))
        footer=struct.unpack('<8s20i64s64sddi',raw[-344:-108]);assert footer[0]==b'S5CFXA58' and list(footer[1:11])==native['input_domain'] and footer[1:11]==footer[11:21]
        theta=[]
        for node,(head,lay) in enumerate(zip(heads,layers)):
            params=values[6*tw+12*node:6*tw+12*(node+1)];ores,osat,ksat,alpha,lexp,npar,mpar=params[:7]
            if head>=0:w=osat
            elif head>-.01:
                critical=ores+(osat-ores)/(1+(abs(alpha*-.01)**npar))**mpar;capacity=(osat-critical)/.01;w=min(critical+capacity*(head+.01),osat)
            else:
                x=abs(head);index=min(entries,1+int(100*x) if head>-1 else 101+int(100*math.log10(x)));offset=(lay-1)*entries+index-1;w=values[offset]+values[tw+offset]*x
            theta.append(w)
        water_error=abs(math.fsum(w*dz for w,dz in zip(theta,widths))-row['stock_end_cm'][0]);assert water_error<=1e-10
        # Locate the actual duplicated complete calendar header. No projection,
        # old frozen source execution or replacement of its EOF assertion.
        positions=[];offset=0;marker=struct.pack('<2i',1,n)
        while (offset:=raw.find(marker,offset))>=0:
            if offset+160<=len(raw):
                header=struct.unpack_from('<20i',raw,offset)
                if raw[offset:offset+80]==raw[offset+80:offset+160] and 0<=header[2]<=5 and header[3]==6068+10*n+(3*n+3)*header[2]:positions.append((offset,header))
            offset+=1
        assert len(positions)==1;offset,header=positions[0];start=offset+160+16*header[3];levels=header[2];doubles=3*n+41+levels
        assert start+8*doubles+20==len(raw)-344-16*words
        age=struct.unpack_from('<'+str(doubles)+'d',raw,start);assert all(map(math.isfinite,age))
        bulk,concentration,output=age[:n],age[n:2*n],age[2*n:3*n];assert min(*bulk,*concentration,*output)>=0
        index=3*n;stock,pond_age,previous_pond_age=age[index:index+3];index+=3
        assert age[index:index+3]==(0.,0.,0.);index+=3
        cumulative=age[index:index+8];index+=8;assert list(cumulative)==row['age_state_cm_day'][3:]
        index+=5+levels+3;water=age[index:index+8];index+=8;amount=age[index:index+8];index+=8;totals=age[index:index+3];index+=3
        assert index==doubles and list(totals)==row['age_state_cm_day'][:3] and stock==row['age_state_cm_day'][1]
        assert list(water)==row['age_effluent'][:8] and list(amount)==row['age_effluent'][8:16]
        limit=8192*2.**-52*max(1.,*map(abs,totals))
        amount_error=abs(math.fsum(v*dz for v,dz in zip(bulk,widths))-totals[0])
        law_error=max(abs(c*w-b)*dz for c,w,b,dz in zip(concentration,theta,bulk,widths))
        assert amount_error<=limit and law_error<=limit and abs(row['stock_end_cm'][1]*previous_pond_age-stock)<=limit
        day,period,cumulative_reset,interval_reset=struct.unpack_from('<idii',raw,start+8*doubles)
        assert day==row['day'] and cumulative_reset in (0,1) and interval_reset in (0,1)
        out.append(dict(path=str(path),sha256=H(path.read_bytes()),day=day,water_error_cm=water_error,AGE_amount_error_cm_day=amount_error,maximum_local_AGE_constitutive_error_cm_day=law_error,owning_scaled_AGE_limit_cm_day=limit,complete_private_tail_and_external_witness_layout_checked=True))
    assert len(out)>=3
    return dict(status='INDEPENDENT_ACTUAL_EXTERNAL_AFFINE_WATER_NATIVE_AGE_AMOUNT_AND_CONSTITUTIVE_LAW_PASS',actual_BUILD_sha256=q['actual_BUILD_sha256'],original_actual_producer=q['actual_source'],native_nodes=len(out)*n,checkpoints=out,compiler_executions=0,model_executions=0,numerical_heat_PDE_equivalence_claimed=False,canonical_admission=False)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('profile','build','inputs','output'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();q=observe(a.profile,a.build,a.inputs);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])
