"""Observe the main-domain volume test on the unchanged trial trajectory."""
from observe import *
import numpy as np

def instrument(bundle,host,directory):
    directory.mkdir()
    meta,_=project.verify_bundle(bundle)
    row=meta['build']['compile'][26]
    src=Path('src/process/macropore/mod_ppa_wu05a6_rate_bundle.f90')
    check(sha(src)==row['source_sha256'],'bundle module mismatch')
    key='    result%valid=.true.\n  end subroutine evaluate_macropore_rate_bundle'
    extra="""    block
      real(real64) :: vol,lev,fraction
      lev=request%matrix_sat%matrix_level
      vol=0d0
      if(lev<900d0)then
        do ic=request%matrix_sat%bottom_domain(1),1,-1
          fraction=(lev-request%matrix_sat%z(ic))/request%matrix_sat%dz(ic)+0.5d0
          vol=vol+request%rapid%volume_main_domain_cp(ic)*min(1d0,max(0d0,fraction))
        enddo
      endif
      associate(l=>limiter_request)
      write(983)dt,lev,vol,l%accepted_storage_cm(1),l%maximum_storage_cm(1),l%potential_top_vertical_cm(1), &
       l%potential_top_lateral_cm(1),l%potential_interflow_sat_cm(1),l%potential_matrix_sat_cm(1),l%potential_outflow_cm(1), &
       result%limiter%inflow_fraction(1),result%limiter%outflow_fraction(1),sum(result%rapid_outflow_cp_cm), &
       sum(result%qexc_to_matrix_rate,dim=1)
      end associate
    end block
"""
    check(src.read_text().count(key)==1,'insertion')
    source=directory/src.name
    source.write_text(src.read_text().replace(key,extra+key))
    driver=directory/'driver.f90'
    driver.write_text((host/'driver.f90').read_text().replace(" open(981,", " open(983,file='shadow.bin',access='stream',form='unformatted',status='new')\n open(981,"))
    exe=directory/'window'
    rsp=(host/'link.rsp').read_text().replace(str(host),str(directory))
    check(rsp.count(row['object'])==1,'shadow object')
    (directory/'link.rsp').write_text(rsp.replace(row['object'],str(source)))
    sp.run(['gfortran','@link.rsp'],cwd=directory,check=True)
    return meta,exe

def match(path):
    f=np.fromfile(path/'flux.bin','<f8').reshape(-1,135)
    raw=np.fromfile(path/'shadow.bin','<f8').reshape(-1,125)
    groups={}
    for row in raw:
        groups.setdefault(row[13:].tobytes(),[]).append(row[:13])
    low=[]
    high=[]
    ambiguous=0
    for x in f:
        choices=groups.get(x[14:126].tobytes(),[])
        unique={b.tobytes():b for b in choices if b[0]==x[1]-x[0] and abs(b[12]-x[11])<=1e-14}
        check(unique,'No compatible rate')
        ambiguous+=int(len(unique)>1)
        options=[]
        for b in unique.values():
            dt,lev,vol,stock,maximum,vertical,lateral,perched,matrix,out,frac,fout,rapid=b
            income=vertical+lateral+perched+matrix
            select=(income-matrix)/dt<1e-7 and matrix/dt>1e-7
            excess=stock+income-out-vol
            hit=select and excess>1e-7
            alt=max(0.,1.-excess/income) if hit else frac
            options.append([float(select),float(hit),float(hit and alt==0),matrix*frac,(frac-alt)*matrix])
        low.append(np.min(options,axis=0))
        high.append(np.max(options,axis=0))
    def totals(rows):
        a,b,c,d,e=np.sum(rows,axis=0)
        return dict(saturated_only=int(a),binding=int(b),zero_inflow_if_bound=int(c),
                    main_matrix_inflow_cm=d,reduction_if_only_upper_bound_changed_cm=e)
    return dict(steps=len(f),evaluations=len(raw),unique=len(f)-ambiguous,ambiguous=ambiguous,
                lower=totals(low),upper=totals(high))
