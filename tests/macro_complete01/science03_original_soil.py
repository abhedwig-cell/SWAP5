"""Bounded calls to pristine hydraulic functions, not a copied MvG formula."""
import ctypes
import hashlib
import math
import os
from pathlib import Path

PARAMETERS = (
    (.055,.405,.0289,1.0930,-10.502,1.,1.,-10.),
    (.055,.405,.0289,1.0930,-10.502,3.08,3.08,-10.),
    (.100,.393,.0075,1.1080,-14.455,.17,.17,-10.),
    (.010,.395,.0172,1.0925,-5.819,1.63,1.63,-10.),
    (0.,.444,.0117,1.0735,-.254,2.51,2.51,-10.),
    (.005,.442,.0078,1.0870,-7.713,1.25,1.25,-10.),
    (.010,.525,.0050,1.0800,-7.465,1.37,1.37,-10.),
    (.010,.525,.0050,1.0800,-7.465,10.,10.,-10.),
)


class Soil:
    def __init__(self, build, layer):
        if layer not in range(1,9):
            raise ValueError('Soil layer')
        self.layer, self.build = layer, build
        path=Path(build['library'])
        if hashlib.sha256(path.read_bytes()).hexdigest()!=build['library_sha256']:
            raise ValueError('Foreign native library bytes')
        self.directory=os.add_dll_directory('C:/msys64/ucrt64/bin')
        self.library=ctypes.CDLL(str(path))
        self.library.science03_soil_init.argtypes=[]
        self.library.science03_soil_init.restype=None
        self.library.science03_soil_eval.argtypes=[ctypes.c_int,ctypes.c_double,
             *([ctypes.POINTER(ctypes.c_double)]*3)]
        self.library.science03_soil_eval.restype=None
        self.library.science03_soil_init()
        self.theta_r,self.theta_s=PARAMETERS[layer-1][:2]
        self.parallel=.33 if layer<4 else .5

    def identity(self):
        return dict(provider='PRISTINE_MOD_MVG_AND_BOUNDED_INVERSE_V1',
                    original_source_sha256=self.build['original_source_sha256'],
                    probe_sha256=self.build['probe_sha256'],layer=self.layer,
                    parameters=PARAMETERS[self.layer-1],parallel=self.parallel)

    def coefficients(self):
        function=self.library.science03_soil_coefficients
        function.argtypes=[ctypes.c_int,ctypes.POINTER(ctypes.c_double)]
        function.restype=None
        values=(ctypes.c_double*42)()
        function(self.layer,values)
        return tuple(values)

    def evaluate(self, head):
        if not math.isfinite(head):
            raise ValueError('Nonfinite head')
        theta,conductivity,capacity=ctypes.c_double(),ctypes.c_double(),ctypes.c_double()
        self.library.science03_soil_eval(self.layer,head,ctypes.byref(theta),
                                         ctypes.byref(conductivity),ctypes.byref(capacity))
        result=theta.value,conductivity.value,capacity.value
        if not all(math.isfinite(x) and x>=0 for x in result):
            raise ValueError('Invalid native hydraulic result')
        return result

    def from_theta(self, theta):
        if not self.theta_r < theta <= self.theta_s:
            raise ValueError('Unsupported native theta')
        if theta == self.theta_s:
            return 0.,self.evaluate(0.)[1]
        lo,hi=-1.,0.
        used=0
        while True:
            used+=1
            value=self.evaluate(lo)[0]
            if abs(value-theta)<2e-14:
                return lo,self.evaluate(lo)[1]
            if value < theta:break
            if lo <= -1e12 or used>=64:
                raise ValueError('Theta outside bounded inverse')
            hi,lo=lo,10*lo
        for _ in range(64-used):
            head=(lo+hi)/2
            current,conductivity,_=self.evaluate(head)
            if abs(current-theta)<2e-14:
                return head,conductivity
            if current>theta:hi=head
            else:lo=head
        raise RuntimeError('Native inverse work limit')
