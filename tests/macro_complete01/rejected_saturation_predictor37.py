"""REJECTED V37 experiment: both O0/O2 still refused original day65 at .892.

Not a production policy. Recover its exact source/build from commit1e5abb5827
and retained V37 bundles; current V36 does not import or dispatch this helper.
"""
from donor_sources import replace

def render(source):
    source=source.replace('\r\n','\n')
    source=replace(source,'   logical                          :: flnonconv, flnonconv3',
        '''   logical                          :: flnonconv, flnonconv3
   logical                          :: saturation_predictor_used
   integer,save                     :: saturation_predictor_log=0''')
    source=replace(source,'   iBackTr        = 0',
        '   iBackTr        = 0\n   saturation_predictor_used=.false.')
    needle='         if (sump < sumold .OR. Fmax < CritDevBalCp) goto 1'
    source=replace(source,needle,needle+'''
         ! A discrete whole-profile SATFLOW regime can raise the merit at the
         ! first crossing. Use this physical event once as an intermediate
         ! predictor, within the existing iteration/trial budget. This cannot
         ! bypass fresh_coupled_candidate_checks or the independent mass gate.
         if(swmacro==1.and.itry==1.and..not.saturation_predictor_used)then
            if(all(h(1:NN)>=0d0).and.any(hold(1:NN)<0d0).and.all(ieee_is_finite(F(1:NN))))then
               saturation_predictor_used=.true.
               if(saturation_predictor_log==0)open(newunit=saturation_predictor_log, &
                  file='macro_saturation_predictor.txt',status='replace')
               write(saturation_predictor_log,*)t1900,dt,numbit,itry,sumold,sump,Fmax
               goto 1
            end if
         end if''')
    return source
