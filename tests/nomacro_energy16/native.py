"""Actual public original project and complete native cold continuation."""
import argparse,copy,hashlib,io,json,os,re,shutil,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08 import original_project as model
from app.soil_energy08.protocol import frames
from run import observe
from build import provider_archive
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt,energy12=False):
    output.mkdir(exist_ok=False);start=time.monotonic();commands=[]
    z,manifest,prefix,parent_metadata,provenance=provider_archive(opt,energy12)
    provider=output/'provider';recovered={}
    for n in z.namelist():
        if n.startswith(prefix):
            b=z.read(n);assert H(b)==manifest[n]['sha256'];p=provider/n.removeprefix(prefix);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);recovered[n]=H(b)
    assert len(recovered)>500
    original=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook';case=output/'case';shutil.copytree(original,case)
    before={p.name:H(p.read_bytes()) for p in original.iterdir() if p.is_file()}
    p=case/'swap.swp';s=p.read_text(encoding='cp1252')
    s,n=re.subn(r'(?mi)^([ \t]*SWCROP[ \t]*=[ \t]*)1(?=[ \t!\r\n])',r'\g<1>0',s);assert n==1
    p.write_text(s,encoding='cp1252')
    p=case/'283.met';lines=p.read_text(encoding='cp1252').splitlines();changed=0
    for i,line in enumerate(lines):
        row=line.split(',')
        if len(row)==12 and row[3]=='2002' and row[2]=='01' and row[1] in ('01','02'):
            row[4:10]=['18000.0','10.0','22.0','1.4','2.0','0.000'];row[10:12]=['2.0','0.000'];lines[i]=','.join(row);changed+=1
    assert changed==2;p.write_text('\n'.join(lines)+'\n',encoding='cp1252')
    after={p.name:H(p.read_bytes()) for p in case.iterdir() if p.is_file()}
    assert {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met'}
    forcing=output/'energy16.dat';forcing.write_text('ENERGY16_BARE_SURFACE_V1\n0\n15 12 10 8 7 9\n15 8\n',encoding='ascii')
    roles=dict(role='Explicit warm bare-soil native coupling control, not original measured heat or field-data equivalence',
      carrier=str(original),original=before,controlled=after,alterations='SWCROP0; only first two original meteorological rows receive labelled radiation/temperature/humidity/wind/no-rain controls; original soil/water parameters retained',
      forcing_sha256=H(forcing.read_bytes()),recovered_original_provider_members=recovered,excluded_pair_actual_selections=0)
    roles['recovered_provider_provenance']=provenance
    (output/'INPUT_ROLES.json').write_text(json.dumps(roles,indent=2)+'\n',encoding='utf8')
    def command(args):
        commands.append(list(map(str,args)));q=subprocess.run(args,cwd=ROOT,capture_output=True,timeout=240)
        name='command-'+str(len(commands));(output/(name+'.stdout')).write_bytes(q.stdout);(output/(name+'.stderr')).write_bytes(q.stderr)
        assert q.returncode==0,(name,q.stdout.decode(errors='replace')[-2500:],q.stderr.decode(errors='replace')[-2000:])
    command([sys.executable,'-B',str(ROOT/'tools/solute/run_original_project.py'),'--project',str(case),'--reference-work',str(provider),
      '--build-only','--kernel-opt',opt,'--donor-opt',opt,'--output',str(output/'parent')])
    model.preflight(case,forcing,surface_energy=True)
    model.build(output/'parent',provider/'build',output/'energy',opt,case)
    model.run(output/'energy',case,forcing,output/'full',2,surface_energy=True)
    first=output/'full/accepted-column-1-day-1.zip';assert first.is_file();original_checkpoint=H(first.read_bytes())
    model.run(output/'energy',case,forcing,output/'cold',2,surface_energy=True,restart=first,restart_day=1)
    full=list(frames(output/'full/original/energy08-trace.txt'));cold=list(frames(output/'cold/original/energy08-trace.txt'))
    cut=full[0][0]+1;assert [f for f in full if f[0]>=cut-1e-8]==cold and len(cold)>0
    fullskin=(output/'full/original/energy16-surface.txt').read_text().splitlines();coldskin=(output/'cold/original/energy16-surface.txt').read_text().splitlines()
    assert [row for row in fullskin if float(row.split()[1])>=cut-1e-8]==coldskin
    def native(path):
        with zipfile.ZipFile(path) as a:return {n:a.read(n) for n in model.host.CHECKPOINT_FILES}
    assert native(output/'full/accepted-column-1-day-2.zip')==native(output/'cold/accepted-column-1-day-2.zip')
    assert H(first.read_bytes())==original_checkpoint
    # Every actual native thermal step receives the independent complete soil
    # and skin inventory. The helper's small-driver file is not a physics input.
    for kind in ('full','cold'):
        d=output/kind/'original'
        observations=observe(d,len(list(frames(d/'energy08-trace.txt'))))
        (output/(kind+'-INDEPENDENT.json')).write_text(json.dumps(observations,indent=2)+'\n',encoding='utf8')
    binding=json.loads((output/'full/BINDING.json').read_bytes())
    assert binding['energy_model']['contract']=='original-daily-bare-surface-energy16-v1'
    old_binding=model.identity(output/'energy',case,forcing,surface_energy=False)
    assert old_binding!=binding and old_binding['energy_model']['contract']!=binding['energy_model']['contract']
    wrong=copy.deepcopy(binding);wrong['energy_model']['contract']=old_binding['energy_model']['contract']
    refusal=None
    try:model.host.verify_checkpoint(first,1,wrong,output/'wrong-contract-origin')
    except ValueError as ex:refusal=str(ex)
    assert refusal is not None
    result=dict(status='ACTUAL_PUBLIC_METEOROLOGICAL_SURFACE_ENERGY_ALL_STEPS_AND_COMPLETE_NATIVE_COLD_PASS',
      actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,
      commands=commands,unique_new_primary_days=2,cold_continuation_days=1,full_thermal_frames=len(full),cold_thermal_frames=len(cold),
      complete_native_files=list(model.host.CHECKPOINT_FILES),physical_model_binding_distinct_from_E08=True,
      wrong_model_only_checkpoint_refusal=refusal,
      original_checkpoint_unchanged=True,original_historical_periods_repeated=0,whole_SWAP_energy_qualified=False,
      whole_historical_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-energy12',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.provider_energy12)
