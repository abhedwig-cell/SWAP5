"""Private MOD37 differential experiment. No production edits."""
import sys, os
from pathlib import Path as P
sys.path.insert(0,os.environ.get('MOD36_STUDY',str(P(__file__).resolve().parent.parent/'andelst-pond36')))
from observe import *
import re
def build37(op,mode):
    d=P(os.environ['MOD36_SCRATCH']).resolve()
    b=P(os.environ['BUNDLE_'+op]).resolve()
    host=d/('limit'+op)
    stage=P(os.environ['MOD37_SCRATCH']).resolve()/(mode+op)
    stage.mkdir()
    meta,_=project.verify_bundle(b)
    rsp=(host/'link.rsp').read_text().replace(str(host),str(stage))
    # Keep MOD36 source exactly unless deliberately replacing it.
    rate_src=host/'mod_ppa_wu05a6_rate_bundle.f90'
    check(sha(rate_src)=='6bd4655833286a3ffb62ec190fedfcac39ba67e2cee33dc2c52221d7b19aecfe','MOD36 cap source')
    rate=rate_src.read_text()
    if mode.startswith('potential'):
        old='        lev=request%matrix_sat%matrix_level'
        new="""        ! Experimental cap from positive ordinary matrix donors, not zero crossing.
        lev=-huge(0d0)
        do ic=1,request%matrix_sat%bottom_domain(1)
          if(result%saturated%qin_matrix_sat_rate(1,ic)>0d0)then
            lev=max(lev,request%matrix_sat%matrix_head(ic)+request%matrix_sat%z(ic))
          endif
        enddo"""
        check(rate.count(old)==1,'cap expression')
        rate=rate.replace(old,new)
        if mode=='potential-shadow':
            k='        vol=min(vol,l%maximum_storage_cm(1))'
            rate=rate.replace(k,k+"\n        write(0,*) 'MOD37_SHADOW',dt,lev,request%matrix_sat%matrix_level,vol, &\n            l%accepted_storage_cm(1),incoming,l%potential_outflow_cm(1),l%maximum_storage_cm(1)")
        if mode=='potential-strict':
            rate=rate.replace('>vol+1d-7','>vol')
        old='          l%maximum_storage_cm(1)=vol'
        rate=rate.replace(old,"          write(0,*) 'MOD37_BIND',lev,request%matrix_sat%matrix_level,vol,l%accepted_storage_cm(1)\n"+old)
    (stage/'mod_ppa_wu05a6_rate_bundle.f90').write_text(rate)
    if mode.startswith('potential'):
        (stage/'link.rsp').write_text(rsp)
        sp.run(['gfortran','@link.rsp'],cwd=stage,check=True)
        return b,meta,stage
    row=meta['build']['compile'][214]
    src=P(row['source'])
    if not src.is_file():src=P('src/runtime/mod_fmr_serialized_reference_backend.f90')
    check(sha(src)==row['source_sha256'],'backend hash')
    source=src.read_text()
    k='        if (any(full%macropore%icp_bottom_domain /= half%macropore%icp_bottom_domain)) return'
    check(source.count(k)==1,'topology hook')
    source=source.replace(k,k.replace(' return',' then')+"\n          write(0,*) 'MOD37_TOPO',full%macropore%icp_bottom_domain,half%macropore%icp_bottom_domain\n          return\n        endif")
    k='        if(rutter_atomic_owned(self).and.self%boesten_evaporation_active)then'
    i=source.index('  real(real64) function fmr_macropore_physical_temporal_error')
    j=source.index(k,i)
    log="""        if(value>self%temporal_tolerance_cm)then
          write(0,*) 'MOD37_TEMP',value,self%temporal_tolerance_cm, &
            maxval(abs(full%pressure_head-half%pressure_head)), &
            maxloc(abs(full%pressure_head-half%pressure_head)), &
            full%groundwater_level,half%groundwater_level, &
            abs(full%ponding_depth-half%ponding_depth), &
            maxval(abs(full%macropore%water_domain_cp-half%macropore%water_domain_cp)), &
            maxval(abs(full%macropore%volume_domain_cp-half%macropore%volume_domain_cp)), &
            maxval(abs(full%macropore%dynamic_volume_cp-half%macropore%dynamic_volume_cp))
        endif
"""
    source=source[:j]+log+source[j:]
    p=stage/src.name
    p.write_text(source)
    check(rsp.count(row['object'])==1,'backend replacement')
    (stage/'link.rsp').write_text(rsp.replace(row['object'],str(p)))
    sp.run(['gfortran','@link.rsp'],cwd=stage,check=True)
    return b,meta,stage
def run(op,mode,days):
    b,meta,stage=build37(op,mode)
    for n in days:
        seed=P(os.environ['MOD36_SCRATCH']).resolve()/('v'+op+'-1')/str(n)/'end.bin-initial.bin'
        p=stage/str(n)
        try:day(b,meta,stage/'window',seed,n,p,None)
        except Exception as e:print(n,repr(e),flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],list(map(int,sys.argv[3:])))
