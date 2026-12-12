"""Opt-in cumulative acceptance over the unchanged E08 process/native adapter."""
import copy
import json
from pathlib import Path
import zipfile
from app.soil_energy08.transactions import EnergyColumn as ParentColumn
from app.soil_energy08 import original_project as model
from app.soil_energy08.protocol import frames
from .ledger import advance, digest, restore, require


def runtime():
    return {p.name:model.H(p.read_bytes()) for p in sorted(Path(__file__).parent.glob('*.py'))}


class EnergyColumn(ParentColumn):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.runtime=runtime();self.ledger=None;self._ledger_proposal=None
        if self.origin:
            with zipfile.ZipFile(self.origin) as z: manifest=json.loads(z.read('checkpoint.json'))
            record=manifest['receipt'].get('energy09')
            require(type(record) is dict, 'Restart has no cumulative energy origin; explicit guarded origin required')
            require(record['runtime'] == self.runtime and record['binding_sha256'] == digest(self.binding)
                    and record['native_files'] == manifest['files'], 'Cumulative restart identity differs')
            restore(record['ledger']);self.ledger=copy.deepcopy(record['ledger'])
        self._accepted_ledger_digest=digest(self.ledger)

    def check(self):
        super().check()
        require(runtime() == self.runtime, 'Cumulative acceptance runtime changed')
        require(digest(self.ledger) == self._accepted_ledger_digest, 'Accepted cumulative ledger changed')

    def prepare(self):
        proposal=super().prepare()
        try:
            _,candidate,_,ready,receipt=self.pending
            trace=candidate.parent/'original/energy08-trace.txt'
            state=self.ledger;count=0
            for time,duration,request,result in frames(trace):
                state=advance(state,time,duration,request,result);count+=1
            require(count > 0, 'Empty energy proposal')
            start=self.ledger['body']['end'] if self.ledger else state['body']['start']
            require(abs(state['body']['end']-start-1) <= 1e-8, 'Incomplete daily energy window')
            with zipfile.ZipFile(candidate) as z: manifest=json.loads(z.read('checkpoint.json'))
            receipt=copy.deepcopy(receipt)
            receipt['energy09']=dict(runtime=self.runtime,binding_sha256=digest(self.binding),native_files=manifest['files'],ledger=state)
            self.pending=(*self.pending[:4],receipt)
            self._ledger_proposal=(copy.deepcopy(state),trace,model.H(trace.read_bytes()),digest(receipt))
            self.check();return proposal
        except Exception:
            self.pending=None;self._ledger_proposal=None
            raise

    def verify(self,proposal):
        super().verify(proposal)
        require(self._ledger_proposal is not None, 'Missing prepared cumulative ledger')
        state,trace,trace_hash,receipt_hash=self._ledger_proposal
        require(model.H(trace.read_bytes()) == trace_hash and digest(self.pending[4]) == receipt_hash,
                'Prepared energy trace or cumulative receipt changed')
        require(self.pending[4]['energy09']['ledger'] == state, 'Prepared cumulative state changed')

    def discard(self,proposal):
        super().discard(proposal);self._ledger_proposal=None

    def accept(self,proposal):
        self.verify(proposal);state=copy.deepcopy(self._ledger_proposal[0])
        target=super().accept(proposal)
        self.ledger=state;self._accepted_ledger_digest=digest(state);self._ledger_proposal=None
        return target
