"""Experimental main-domain ceiling only. Uses the independent MOD35 conservative limiter."""
from observe import *
def instrument(bundle,host,directory,continuous=False):
    directory.mkdir()
    meta,_=project.verify_bundle(bundle)
    row=meta['build']['compile'][26]
    src=Path('src/process/macropore/mod_ppa_wu05a6_rate_bundle.f90')
    check(sha(src)==row['source_sha256'],'bundle module mismatch')
    key='    call evaluate_standard_inflow_limit(limiter_request,result%limiter)'
    extra="""    ! Private MOD36 diagnostic. Only the main domain has a complete volume
    ! profile here. Use the fixed accepted groundwater supplied by the provider.
    block
      real(real64) :: vol,lev,fraction,incoming
      associate(l=>limiter_request)
      incoming=l%potential_top_vertical_cm(1)+l%potential_top_lateral_cm(1)+ &
        l%potential_interflow_sat_cm(1)+l%potential_matrix_sat_cm(1)
      if((incoming-l%potential_matrix_sat_cm(1))/dt<1d-7.and.l%potential_matrix_sat_cm(1)/dt>1d-7)then
        lev=request%matrix_sat%matrix_level
        vol=0d0
        if(lev<900d0)then
          do ic=request%matrix_sat%bottom_domain(1),1,-1
            fraction=(lev-request%matrix_sat%z(ic))/request%matrix_sat%dz(ic)+0.5d0
            vol=vol+request%rapid%volume_main_domain_cp(ic)*min(1d0,max(0d0,fraction))
          enddo
        endif
        vol=min(vol,l%maximum_storage_cm(1))
        if(l%accepted_storage_cm(1)+incoming-l%potential_outflow_cm(1)>vol+1d-7)then
          l%maximum_storage_cm(1)=vol
        endif
      endif
      end associate
    end block
"""
    if continuous:
        extra=extra.replace("if(l%accepted_storage_cm(1)+incoming-l%potential_outflow_cm(1)>vol+1d-7)then","if(incoming>0d0)then")
    check(src.read_text().count(key)==1,'insertion')
    source=directory/src.name
    source.write_text(src.read_text().replace(key,extra+key))
    exe=directory/'window'
    rsp=(host/'link.rsp').read_text().replace(str(host/'window'),str(exe)).replace('-J'+str(host),'-J'+str(directory))
    check(rsp.count(row['object'])==1,'experiment object')
    (directory/'link.rsp').write_text(rsp.replace(row['object'],str(source)))
    sp.run(['gfortran','@link.rsp'],cwd=directory,check=True)
    return meta,exe
