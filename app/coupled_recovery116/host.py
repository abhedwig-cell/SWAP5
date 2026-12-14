"""Opt-in coupled trial abort and verified native worker replacement.

The original host and physics remain literal. Kernel abort is not a claim that
the terminated legacy worker's private heap was restored.
"""
import ast,copy,hashlib,json,math,os,struct,subprocess,textwrap,types
from dataclasses import dataclass
from pathlib import Path
from app.soil_energy112.original_project import host as parent
from app.coupled_recovery116.kernel_source import adapter,driver,PROTOCOL
from app.coupled_recovery116.transport import AbortableDayPipe116

R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
PARENT_HOST_SHA='1eef03d3e584b45d3b0add87089616cae9d83846c9b3f48fa879adb5e09d0ba9'


@dataclass(frozen=True)
class AcceptedOrigin116:
    checkpoint: Path
    day: int
    binding: dict
    name: str='original'


def parent_functions(start):
    raw=(R/'app/hybrid_water/daily_host.py').read_bytes().replace(b'\r\n',b'\n')
    if H(raw)!=PARENT_HOST_SHA:raise ValueError('Changed complete admitted daily host')
    text=raw.decode();tree=ast.parse(text)
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='DailyHost')
    init=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='__init__')
    loop=next(n for n in init.body if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='start')
    namespace={**parent.__dict__,'start_process':start}
    exec(compile(ast.get_source_segment(text,init),'literal-daily-host116-init','exec'),namespace)
    source='def spawn(self,stack,donor,case,output,starts,checkpoint_enabled,runtime,project):\n'+textwrap.indent(ast.get_source_segment(text,loop),'    ')+'\n'
    exec(compile(source,'literal-daily-host116-worker-loop','exec'),namespace)
    return namespace['__init__'],namespace['spawn']


def kernel_identity(kernel,record):
    kernel=Path(kernel)
    if H(kernel.read_bytes())!=record['executable_sha256']:raise ValueError('Unbound abort-control executable')
    for name,render in [('adapter116.f90',adapter),('main116.f90',driver)]:
        body,inverse=render()
        if (kernel.parent/name).read_bytes()!=body or record['generated'][name]!=H(body) or record['complete_source_inverses'][name]!=inverse:
            raise ValueError('Foreign complete abort-control source')
    for name,sha in record['unchanged_kernel_source_sha256'].items():
        if H((R/name).read_bytes())!=sha:raise ValueError('Changed kernel dependency: '+name)
    return dict(protocol=PROTOCOL,executable_sha256=record['executable_sha256'],generated=record['generated'],
        unchanged_kernel_source_sha256=record['unchanged_kernel_source_sha256'],flags=record['flags'],
        controller_sha256=H(Path(__file__).read_bytes()),transport_sha256=H((Path(__file__).parent/'transport.py').read_bytes()))


class CoupledRecoveryHost116(parent.DailyHost):
    def __init__(self,stack,donor,kernel,case,output,project,base_binding,origins,kernel_record,forcing,*,trial_observer=None,max_recoveries=1):
        if project.macro or project.age or type(max_recoveries) is not int or max_recoveries<0:
            raise ValueError('Unsupported recovery domain or limit')
        if base_binding['build'].get('direct_day_kernel') is not None:raise ValueError('This explicit route uses the owned day pipe')
        self.stack=stack;self.donor=Path(donor);self.case=Path(case);self.records=[];self.max_recoveries=max_recoveries
        self.clean_donor_sha256=H(self.donor.read_bytes())
        if base_binding['build']['actual_energy_donor_sha256']!=self.clean_donor_sha256:raise ValueError('Changed original donor')
        self.trial_observer=Path(trial_observer) if trial_observer is not None else None
        self._use_observer=self.trial_observer is not None
        self.worker_environment=dict(SWAP5_ENERGY08='1',SWAP5_ENERGY24='1',SWAP5_ENERGY26='1',SWAP5_ENERGY17='0',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(Path(forcing).resolve()),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
        control=kernel_identity(kernel,kernel_record)
        control.update(parent_binding=copy.deepcopy(base_binding),trial_observer_sha256=H(self.trial_observer.read_bytes()) if self.trial_observer else None,
                       observer_role='REJECTED_TRIAL_ONLY_NO_PROPOSAL' if self.trial_observer else None)
        binding=copy.deepcopy(base_binding);binding['build']['actual_kernel_sha256']=control['executable_sha256'];binding['build']['coupled_recovery116']=control
        self.output=Path(output);self.output.mkdir(exist_ok=False)
        starts=[]
        for i,origin in enumerate(origins,1):
            if origin.binding!=base_binding:raise ValueError('Initial native origin must retain its exact original binding')
            if type(origin.day) is not int or origin.day<1:raise ValueError('Recovery requires an accepted native origin')
            decoded=self.output/('initial-origin-'+str(i))
            receipt=parent.verify_checkpoint(origin.checkpoint,origin.day,origin.binding,decoded)
            starts.append(parent.ColumnStart('original',origin.day,decoded,receipt,origin.name))
            self.records.append(dict(checkpoint=Path(origin.checkpoint),checkpoint_sha256=H(Path(origin.checkpoint).read_bytes()),checkpoint_binding=copy.deepcopy(origin.binding),recoveries=0,aborted=False,observer=self.trial_observer is not None))
        self._parent_init,self._spawn=parent_functions(self._start)
        self._parent_init(self,stack,self.donor,Path(kernel),self.case,self.output,starts,checkpoint_enabled=True,runtime=True,binding=binding,model=project.model,project=project)
        for i,(column,record) in enumerate(zip(self.columns,self.records),1):
            column.last_checkpoint=record['checkpoint']
            self._assert_kernel(i)
        (self.output/'BINDING116.json').write_text(json.dumps(binding,indent=2)+'\n')

    def _start(self,stack,command,directory,name,*,direct_identity=None):
        if name=='kernel':
            if direct_identity is not None:raise ValueError('Unexpected alternate kernel transport')
            process,log=parent.start_process(stack,command,directory,name)
            return AbortableDayPipe116(process,log),log
        if name!='donor' or Path(command[0])!=self.donor:raise ValueError('Unowned private worker launch')
        actual=list(command)
        if self._use_observer:actual[0]=self.trial_observer
        if not self._use_observer and H(self.donor.read_bytes())!=self.clean_donor_sha256:raise ValueError('Original donor changed')
        stderr=stack.enter_context((directory/(name+'.stderr')).open('w'))
        process=stack.enter_context(subprocess.Popen(actual,cwd=directory,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr,text=True,encoding='cp1252',errors='replace',env={**os.environ,**self.worker_environment}))
        stack.callback(parent.stop_process,process)
        transcript=stack.enter_context((directory/(name+'.stdout')).open('w',encoding='utf8'))
        return process,transcript

    def _assert_kernel(self,number):
        column=self.columns[number-1];state=self.host.snapshot(number)
        values=[self.project.start_clock+column.day,math.fsum(column.stocks),*column.stocks,*column.pressure]
        words=[f'{struct.unpack("<Q",struct.pack("<d",v))[0]:016X}' for v in values]
        if state['ticket']!=column.day or state['revision']!=column.revision or state['words']!=words:
            self.usable=False;raise RuntimeError('Kernel state differs from the accepted column')
        return state

    def step(self,column,*,checkpoint=True):
        if checkpoint is not True:raise ValueError('Recoverable coupled steps require durable accepted checkpoints')
        if not self.usable or type(column) is not int or not 1<=column<=len(self.columns):raise ValueError('Unavailable column')
        current=self.columns[column-1];record=self.records[column-1]
        if current.refused or record['aborted']:raise ValueError('Retired worker requires verified replacement')
        before=self._assert_kernel(column)
        if H(record['checkpoint'].read_bytes())!=record['checkpoint_sha256']:raise ValueError('Accepted checkpoint changed')
        parent.clear_checkpoint_stage(current,record['checkpoint_binding'],column)
        self.host.allow_proposal=not record['observer']
        try:row=super().step(column,checkpoint=True)
        except RuntimeError:
            if current.worker.poll() is None or self.host.phase!='WAIT_PROPOSAL':raise
            acknowledgement=self.host.abort(column,current.day+1,current.revision,self.project.start_clock+current.day)
            after=self._assert_kernel(column)
            if before!=after or H(record['checkpoint'].read_bytes())!=record['checkpoint_sha256']:
                self.usable=False;raise RuntimeError('Aborted coupled trial changed its accepted origin')
            current.refused=True;record['aborted']=True;self.usable=True
            return dict(**acknowledgement,worker_returncode=current.worker.poll(),kernel_before=before,kernel_after=after,
                        accepted_checkpoint_sha256=record['checkpoint_sha256'],scientific_mass_result_available=False,
                        accepted_solute_stock=current.solute_stock)
        if row['committed']:
            record.update(checkpoint=current.last_checkpoint,checkpoint_sha256=H(current.last_checkpoint.read_bytes()),checkpoint_binding=copy.deepcopy(self.binding))
            self._assert_kernel(column)
        return row

    def recover(self,column):
        if not self.usable or type(column) is not int or not 1<=column<=len(self.columns):raise ValueError('Unavailable column')
        old=self.columns[column-1];record=self.records[column-1]
        if not record['aborted'] or not old.refused or old.worker.poll() is None:raise ValueError('No confirmed retired worker trial')
        if record['recoveries']>=self.max_recoveries:raise ValueError('Explicit recovery limit reached')
        before=self._assert_kernel(column)
        if H(record['checkpoint'].read_bytes())!=record['checkpoint_sha256']:raise ValueError('Accepted checkpoint changed')
        attempt=record['recoveries']+1;origin=self.output/f'recovery-origin-{column}-{attempt}'
        receipt=parent.verify_checkpoint(record['checkpoint'],old.day,record['checkpoint_binding'],origin)
        start=parent.ColumnStart('original',old.day,origin,receipt,f'recovered-{column}-{attempt}')
        self._use_observer=False
        collector=types.SimpleNamespace(columns=[])
        self._spawn(collector,self.stack,self.donor,self.case,self.output,[start],True,True,self.project)
        fresh=collector.columns[0]
        if (fresh.stocks!=old.stocks or fresh.pressure!=old.pressure or fresh.solute_stock!=old.solute_stock or
            fresh.aquifer_state!=old.aquifer_state or fresh.age_state!=old.age_state or fresh.age_effluent!=old.age_effluent or
            getattr(fresh,'extended_drainage_state',None)!=getattr(old,'extended_drainage_state',None)):
            parent.stop_process(fresh.worker);raise RuntimeError('Replacement worker differs from accepted complete initialization')
        fresh.revision=old.revision;fresh.last_checkpoint=record['checkpoint']
        self.columns[column-1]=fresh
        after=self._assert_kernel(column)
        if before!=after:self.usable=False;raise RuntimeError('Worker replacement changed the existing kernel')
        record.update(recoveries=attempt,aborted=False,observer=False)
        return dict(column=column,recovery=attempt,retired_worker_pid=old.worker.pid,replacement_worker_pid=fresh.worker.pid,
                    kernel_pid=self.host.process.pid,kernel_before=before,kernel_after=after,
                    accepted_checkpoint_sha256=record['checkpoint_sha256'],accepted_solute_stock=fresh.solute_stock,
                    same_legacy_worker_private_heap_restored=False)
