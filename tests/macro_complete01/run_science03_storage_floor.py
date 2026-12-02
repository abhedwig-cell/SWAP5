"""Exact-source IC storage-floor discriminator; no original field period.

CALCGWL,SATFLOW,VOLUNDR and the selected unmodified original projection
statements are compiled together. Other MACRORATE processes are absent and
the top-inflow/capacity branch is inactive in this declared controlled column.
"""
import json
from pathlib import Path
import re
import subprocess
import time
import zipfile
from run_science03_geometry import RES
from run_science03_closed_fill_phase import RAW as CLOSED
from run_science03 import COMPILER,REPO,command,sha

RAW=CLOSED.parent/'storage-floor-law';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-storage-floor';folder.mkdir(exist_ok=True)
    archive_path=REPO/'reference/swap-4.3.1/source-archives/SWAP.ZIP'
    with zipfile.ZipFile(archive_path) as z:
        rate=z.read('SWAP/macrorate.f90').decode('utf-8-sig').replace('\r\n','\n')
        calc=z.read('SWAP/calcgwl.f90')
    (folder/'calcgwl.f90').write_bytes(calc)
    sat=re.search(r'^      subroutine SATFLOW\(',rate,re.M).start()
    end=re.search(r'^      subroutine ABSORPTION\(',rate,re.M).start()
    (folder/'satflow.f90').write_text(rate[sat:end])
    begin=rate.lower().index('      real(8) function volundr(')
    end=rate.lower().index('      end function volundr',begin)+len('      end function VolUndr')
    (folder/'volundr.f90').write_text(rate[begin:end]+'\n')
    # Keep the original executed statements, including its numerical threshold.
    tmp=re.search(r'^.*WaSrMpDmTmp\s*= WaSrMpDm\(id\) \+ FlwInDmTot - FlwOutDmTot\(id\).*$',rate,re.M).group()
    floor=re.search(r'^.*WaSrMpDmMin = dmin1\(VlMpUndrGwL,WaSrMpDm\(id\)\).*$',rate,re.M).group()
    excess=re.search(r'^.*FlwOutDmExces\(id\) = 0.d0\n.*if \(WaSrMpDmTmp < WaSrMpDmMin\) FlwOutDmExces\(id\) = WaSrMpDmMin - WaSrMpDmTmp.*$',rate,re.M).group()
    begin=rate.index('            FrFlwOut       = 1.d0')
    end=rate.index('            if (swmbf == 1 .OR.',begin)
    factor=rate[begin:end]
    begin=rate.index('            WaSrMpDmMax = VlMpDm(id)')
    end=rate.index('!           Decrease inflow terms of domain',begin)
    maximum=rate[begin:end]
    fragments=dict(temporary_storage=tmp,minimum_storage=floor,outflow_excess=excess,outflow_factor=factor,groundwater_inflow_ceiling=maximum)
    (RAW/(opt+'-original-fragments.json')).write_text(json.dumps(fragments,indent=2)+'\n')
    wrapper='''subroutine original_floor_projection(old,under,incoming,outgoing,dt,fraction,newwater)
 use MOD_arrays,only:madm
 implicit none
 real(8),intent(in)::old,under,incoming,outgoing,dt
 real(8),intent(out)::fraction,newwater
 real(8)::WaSrMpDm(madm),FlwOutDmTot(madm),FlwOutDmExces(madm)
 real(8)::FlwInDmTot,WaSrMpDmTmp,WaSrMpDmMin,VlMpUndrGwL,FrFlwOut
 integer::id
 id=2;WaSrMpDm=0d0;FlwOutDmTot=0d0;FlwOutDmExces=0d0
 WaSrMpDm(id)=old;VlMpUndrGwL=under;FlwInDmTot=incoming;FlwOutDmTot(id)=outgoing
'''+tmp+'\n'+floor+'\n'+excess+'\n'+factor+'''
 fraction=FrFlwOut
 newwater=old+incoming-fraction*outgoing
end subroutine
'''
    wrapper+='''
subroutine original_standard_projection(old,under,capacity,incoming,outgoing,dt,fractionin,fractionout,newwater)
 use MOD_arrays,only:madm
 implicit none
 real(8),intent(in)::old,under,capacity,incoming,outgoing,dt
 real(8),intent(out)::fractionin,fractionout,newwater
 real(8)::WaSrMpDm(madm),FlwOutDmTot(madm),FlwOutDmExces(madm),VlMpDm(madm)
 real(8)::FlwInMtxSatDmPot(madm),FlwInTopVrtDmPot(madm),FlwInTopLatDmPot(madm)
 real(8)::FlwInDmTot,WaSrMpDmTmp,WaSrMpDmMin,VlMpUndrGwL,FrFlwOut
 real(8)::WaSrMpDmMax,FrFlwIn,FlwInDmExces,FlwInTopExcesTot
 integer::id
 id=2;WaSrMpDm=0d0;FlwOutDmTot=0d0;FlwOutDmExces=0d0;VlMpDm=0d0
 FlwInMtxSatDmPot=0d0;FlwInTopVrtDmPot=0d0;FlwInTopLatDmPot=0d0;FlwInTopExcesTot=0d0
 WaSrMpDm(id)=old;VlMpUndrGwL=under;FlwInDmTot=incoming;FlwOutDmTot(id)=outgoing
 VlMpDm(id)=capacity;FlwInMtxSatDmPot(id)=incoming
'''+tmp+'\n'+maximum+'\n'+floor+'\n'+excess+'\n'+factor+'''
 fractionin=FrFlwIn;fractionout=FrFlwOut
 newwater=old+fractionin*incoming-fractionout*outgoing
end subroutine
'''
    (folder/'original_projection.f90').write_text(wrapper)
    fixture=(HERE/'science03_satflow_fixture.f90').read_text()
    fixture=fixture.replace('real(8)::z(macp)=0d0,dz(macp)=2d0','real(8)::z(macp)=0d0,dz(macp)=2d0,disnod(macp+1)=2d0,zbotcp(macp)=0d0')
    fixture=fixture.replace('real(8)::ksatfit(macp)=.25d0,h(macp)=0d0,dt=.01d0','''real(8)::ksatfit(macp)=.25d0,h(macp)=0d0,dt=.01d0
 integer::swbotb=5,nodgwl,bpegwl,npegwl
 real(8)::gwlinp=0d0,pond=0d0,t1900=0d0,gwl,pegwl,pegwl_bot,gwlm1=-5d0,gwlconv=1d9
 real(8)::theta(macp),thetas(macp)''')
    fixture+='''
module MOD_swap_base
 implicit none
 integer::swmacro=1,i_instance=1
end module
module MOD_swap_mp
 implicit none
 real(8)::CritUndSatVol=.1d0,gwlflcpzo
 integer::nodgwlflcpzo
end module
'''
    old_fixture=(HERE/'science03_fixture.f90').read_text();fixture+=old_fixture[old_fixture.index('subroutine swap_warning'):]
    (folder/'fixture.f90').write_text(fixture)
    probe=HERE/'science03_storage_floor_probe.f90';exe=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    limiter=REPO/'src/process/macropore/mod_ppa_wu05a6_top_inflow_limiter.f90'
    sources=[folder/name for name in ('fixture.f90','calcgwl.f90','satflow.f90','volundr.f90','original_projection.f90')]+[limiter,probe]
    recipe=command([COMPILER,*flags,*sources,'-o',exe],folder)
    value=dict(recipe=recipe,compiler_sha256=sha(COMPILER),original_archive_sha256=sha(archive_path),
        executable=str(exe),source_sha256={str(p):sha(p) for p in sources},
        scope='Original CALCGWL,SATFLOW,VOLUNDR and exact selected standard IC projection statements; controlled3cell state, not full MACRORATE or original field input.')
    if recipe['returncode']==0:value['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(value,indent=2)+'\n');assert recipe['returncode']==0,value
    return value


def run():
    for opt in ('O0','O2'):
        receipt=build(opt);begin=time.monotonic();r=command([receipt['executable']],RAW)
        (RAW/(opt+'-route.json')).write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
        rows=[];coupled=[];upper=[];typed=[]
        for line in r['stdout'].splitlines():
            tokens=line.split()
            if tokens[0]=='COUPLED':coupled.append(list(map(float,tokens[1:])))
            elif tokens[0]=='UPPER':upper.append(list(map(float,tokens[1:])))
            elif tokens[0]=='TYPED':typed.append(list(map(float,tokens[1:])))
            else:rows.append(dict(mode=int(tokens[0]),values=list(map(float,tokens[1:]))))
        result=dict(status='ORIGINAL_COMPONENT_STORAGE_FLOOR_DISCRIMINATOR_EXECUTED',optimization=opt,
            seconds=time.monotonic()-begin,rows=rows,coupled=coupled,upper=upper,typed=typed,source_sha256=sha(Path(__file__)),probe_sha256=sha(HERE/'science03_storage_floor_probe.f90'))
        (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(optimization=opt,seconds=result['seconds'],fixed_contexts=len(rows),coupled_contexts=len(coupled)+len(upper),typed=typed)))


if __name__=='__main__':run()
