! Derivative of the unchanged original SingleKcomponents liquid branches.
! No vapor/temperature-dependent constitutive extension is selected here.
 FUNCTION RIA12LiquidDerivative(hIn) RESULT(dKdh)
 USE DoublePrec, ONLY: dp
 USE Numbers, ONLY: zero, one
 USE SHPvariables, ONLY: iLayer, mu, UHCChj, UHCCExpo, hdTarget, UHCCpars, HeatOn
 USE KVapor, ONLY: VaporCond
 IMPLICIT NONE
 REAL(dp), INTENT(IN) :: hIn
 REAL(dp) :: dKdh,h,k,alpha,n,gamma,tau,x,g,ag,f,dlogg,dlogk
 IF (VaporCond.OR.HeatOn) ERROR STOP 'RIA12 liquid Jacobian requires inactive VaporCond and HeatOn'
 dKdh=zero
 h=-ABS(hIn)
 ! Preserve the exact original branch order and strict/inclusive boundaries.
 IF (hIn>UHCCpars(iLayer,1)) RETURN
 IF (h < -ABS(hdTarget(iLayer))) RETURN
 IF (h >= -ABS(UHCCpars(iLayer,1))) RETURN
 CALL SingleKcomponents(hIn,zero,k)
 ! SingleKcomponents owns both original Kmin floors, including their equality.
 IF (k==zero) RETURN
 IF (h < -ABS(UHCChj(iLayer))) THEN
   dKdh=k*mu/h
 ELSE
   alpha=UHCCpars(iLayer,2)
   n=UHCCpars(iLayer,3)
   gamma=UHCCpars(iLayer,5)
   tau=UHCCpars(iLayer,6)
   x=ABS(alpha*h)**n
   g=vGfactor(h,alpha,n)
   dlogg=(one-n)*x/(h*(one+x))
   dlogk=tau*dlogg
   IF (gamma/=zero) THEN
     ag=ABS(alpha*h)**UHCCExpo(iLayer)*g
     f=one-ag
     dlogk=dlogk-gamma*ag*(UHCCExpo(iLayer)/h+dlogg)/f
   END IF
   dKdh=k*dlogk
 END IF
 END FUNCTION RIA12LiquidDerivative
