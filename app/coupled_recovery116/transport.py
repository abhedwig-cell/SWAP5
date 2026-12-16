"""Explicit transport for owned day proposals and aborts in the same kernel.

This implements the existing host's transport interface. It wraps a private pipe
process; it does not load a native day-kernel library or change global dispatch.
It does not restore or restart a legacy donor worker.
"""
import math
from app.soil_energy08.original_project import host
from direct_day_kernel import NativeDayKernel


class AbortableDayPipe116(NativeDayKernel):
    def __init__(self, process, transcript):
        self.process=process
        self.log=transcript
        self.phase='IDLE'
        self.pending=None
        self.grid={}
        self.allow_proposal=True

    def poll(self):return self.process.poll()
    def terminate(self):return self.process.terminate()
    def wait(self,**kwargs):return self.process.wait(**kwargs)

    def _send(self,text):
        try:host.send(self.process,text)
        except Exception:
            self.phase='POISONED'
            raise

    def write(self,text):
        if self.phase!='IDLE':raise ValueError('A pending/uncertain trial needs an owned proposal or abort')
        self._send(text)

    def receive(self,prefixes):
        if self.phase=='POISONED':raise RuntimeError('Uncertain kernel exchange cannot be reused')
        try:key,rows=host.receive(self.process,self.log,prefixes)
        except Exception:
            self.phase='POISONED'
            raise
        if key=='DAILY_REQUEST':
            if self.phase!='IDLE':self.phase='POISONED';raise RuntimeError('Overlapping kernel request')
            fields=rows[key]
            if len(fields)!=4:self.phase='POISONED';raise RuntimeError('Incomplete kernel owner')
            column,ticket=map(int,fields[:2]);t0,t1=map(float,fields[2:])
            if column<1 or ticket<0 or not all(map(math.isfinite,[t0,t1])) or t1<=t0:
                self.phase='POISONED';raise RuntimeError('Invalid kernel owner or clock')
            self.pending=(column,ticket+1,t0,t1)
            self.phase='WAIT_PROPOSAL'
        elif key in ('DAILY_ACCEPTED','DAILY_REFUSED'):
            if self.phase!='WAIT_DISPOSITION':self.phase='POISONED';raise RuntimeError('Unexpected kernel disposition')
            if tuple(map(int,rows[key][:2]))!=self.pending[:2]:
                self.phase='POISONED';raise RuntimeError('Foreign kernel disposition')
            self.pending=None;self.phase='IDLE'
        return key,rows

    def submit(self,values):
        if self.phase!='WAIT_PROPOSAL':raise ValueError('No owned proposal is outstanding')
        if self.allow_proposal is not True:raise ValueError('This private trial image cannot publish a proposal')
        column,day,_,_=self.pending
        if (column not in self.grid or len(values)!=self.grid[column]+12 or
            type(values[0]) is not int or values[0]!=day or
            any(type(v) not in (int,float) or not math.isfinite(v) for v in values)):
            raise ValueError('Incomplete, foreign or nonfinite owned proposal')
        self._send(f'0 {column} {day}\n'+ ' '.join(map(str,values)))
        self.phase='WAIT_DISPOSITION'

    def abort(self,column,day,revision,clock):
        if type(column) is not int or type(day) is not int or self.phase!='WAIT_PROPOSAL' or self.pending[:2]!=(column,day):
            raise ValueError('No matching outstanding private worker trial')
        if type(revision) is not int or revision<0 or type(clock) not in (int,float) or not math.isfinite(clock) or clock!=self.pending[2]:
            raise ValueError('Abort origin differs from the accepted owner/clock')
        self._send(f'1 {column} {day}')
        self.phase='WAIT_ABORT'
        try:
            key,rows=host.receive(self.process,self.log,{'DAILY_ABORTED116','DAILY_ACCEPTED','DAILY_REFUSED'})
            fields=rows[key]
            if key!='DAILY_ABORTED116' or len(fields)!=4 or tuple(map(int,fields[:3]))!=(column,day,revision) or float(fields[3])!=clock:
                raise RuntimeError('Kernel did not acknowledge the unchanged accepted origin')
        except Exception:
            self.phase='POISONED'
            raise
        self.pending=None;self.phase='IDLE'
        return dict(column=column,day=day,committed=False,worker_trial_aborted=True,
                    accepted_revision=revision,accepted_clock=clock,kernel_pid=self.process.pid)

    def snapshot(self,column):
        if self.phase!='IDLE':raise ValueError('Cannot query state during a pending/uncertain trial')
        if type(column) is not int or column<1:raise ValueError('Invalid snapshot column')
        self._send(f'-1 {column}')
        try:
            _,rows=host.receive(self.process,self.log,{'DAILY_STATE116'});fields=rows['DAILY_STATE116']
            if len(fields)<12 or int(fields[0])!=column:raise RuntimeError('Foreign or incomplete kernel snapshot')
            if any(len(x)!=16 or any(c not in '0123456789ABCDEF' for c in x) for x in fields[3:]):
                raise RuntimeError('Malformed kernel physical words')
            nodes=len(fields[3:])-8
            if nodes<1 or column in self.grid and self.grid[column]!=nodes:
                raise RuntimeError('Kernel grid changed')
            self.grid[column]=nodes
            return dict(column=column,ticket=int(fields[1]),revision=int(fields[2]),words=fields[3:])
        except Exception:
            self.phase='POISONED'
            raise
