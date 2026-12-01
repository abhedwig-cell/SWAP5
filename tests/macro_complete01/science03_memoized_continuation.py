"""Pure per-trial common-clock memoization, preserving the represented law.

Each controller owns one immutable trial history. Cache keys are exact Python
binary64 time values; cached scalar values never substitute for enclosures.
No cache survives a controller/proposal, enters native state, or alters identity.
"""
from science03_continuing_water import ContinuingWater,ContinuingControl


class MemoizedControl(ContinuingControl):
    def __init__(self,*args):
        super().__init__(*args)
        self.reference_values={};self.reference_hits=0

    def reference(self,t):
        if t in self.reference_values:
            self.reference_hits+=1
            return self.reference_values[t]
        value=super().reference(t)
        self.reference_values[t]=value
        return value


class MemoizedWater(ContinuingWater):
    def make_control(self,old,history,point,tick):
        if not old.history.future:return super().make_control(old,history,point,tick)
        return MemoizedControl(self,old,history,point,tick)
