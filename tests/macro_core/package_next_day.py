"""Selected second original water day, independent native inventory and actual drain."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
    raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
    labels=[f'{kind}-{o}-{n}' for o in ('O0','O2') for kind,n in [('original-next-day','072'),('active-drain-observe','073')]]
    data={n:json.loads((raw/n/'result.json').read_text()) for n in labels};assert all(x['complete'] for x in data.values())
    initial=json.loads((raw/'original-initialization-003/result.json').read_text());packet=raw/'original-initialization-003/initial-context.bin'
    assert sha(packet)==initial['payload_sha256'];body=packet.read_bytes();arrays={}
    for name in ('dz','matrix_area'):
        f=next(x for x in initial['schema'] if x['name']==name);arrays[name]=struct.unpack('<'+str(f['bytes']//8)+'d',body[f['offset']:f['offset']+f['bytes']])
    def native_inventory(path):
        b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
        w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
        n=w[13];start=26+2*n;nd=w[start+2];assert (n,nd,w[start+3])==(112,5,112)
        matrix=math.fsum(arrays['dz'][i]*arrays['matrix_area'][i]*real(26+n+i) for i in range(n))
        water=start+7+nd+4*nd*n;macro=math.fsum(real(i) for i in range(water,water+nd*n));canopy=real(len(w)-18+3)
        return dict(clock=real(11),revision=w[10],matrix_cm=matrix,macro_cm=macro,pond_cm=real(24),canopy_cm=canopy,total_cm=matrix+macro+real(24)+canopy,sha256=sha(path))
    statistics=[];native=[]
    for opt in ('O0','O2'):
        directory=raw/f'original-next-day-{opt}-072';d=data[directory.name]
        s=d['runs']['forcing-window-day-cold-next']['stdout'];rows=[l.split() for l in s.splitlines() if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD')]
        masses=[l.split() for l in s.splitlines() if l.strip().startswith('ANDELST_BOOTSTRAP_MASS')];assert len(rows)==len(masses)==513
        begin=native_inventory(directory/'day-boundary-checkpoint.bin');day=native_inventory(directory/'next-day-checkpoint.bin');end=native_inventory(directory/'forcing-window-day-cold-next-final.bin')
        assert begin['clock']==1 and day['clock']==2 and end['clock']==2.002 and begin['canopy_cm']>0
        last=rows[-1];assert abs(begin['total_cm']-float(last[2]))<=1e-12 and abs(end['total_cm']-float(last[3]))<=1e-12
        independent=end['total_cm']-begin['total_cm']-float(last[4])+float(last[5]);assert abs(independent)<=1e-9
        assert max(abs(float(l[6])) for l in rows)<=1e-9
        observed=data[f'active-drain-observe-{opt}-073'];drain=observed['active_ordinary_drainage'];assert drain['amount_cm']>0
        for result in (d,observed):assert max(x['seconds'] for x in result['runs'].values())<20
        statistics.append(dict(optimization=opt,outer_intervals=len(rows),start_days=1,end_days=2.002,
          maximum_prefix_residual_cm=max(abs(float(l[6])) for l in rows),independent_native_period_residual_cm=independent,
          signed_sum_interval_residual_cm=math.fsum(float(l[4]) for l in masses),maximum_interval_residual_cm=max(abs(float(l[4])) for l in masses),
          actual_ordinary_drainage=drain,source_identity_control=d['source_window_identity_control'],
          native_seconds={k:v['seconds'] for result in (d,observed) for k,v in result['runs'].items()}))
        native.append(dict(optimization=opt,begin=begin,day2=day,end=end))
    assert data['original-next-day-O0-072']['files']==data['original-next-day-O2-072']['files']
    assert data['active-drain-observe-O0-073']['files']==data['active-drain-observe-O2-073']['files']
    files=[(f'raw/{label}/{f.name}',f) for label in labels for f in sorted((raw/label).iterdir()) if f.is_file()]
    for label in labels:
        for row in data[label]['objects']:
            path=row.get('compiled_snapshot')
            if path:files.append((f'producer/{label}/{Path(path).name}',Path(path)))
    sources=['tests/macro_core/'+n for n in ('andelst.py','andelst_initial_case.f90','andelst_bootstrap_probe.inc','original_fixed_crop_forcing.f90','package_next_day.py')]
    files += [('source/'+n,ROOT/n) for n in sources]+[('authority/initial-context.bin',packet),('authority/initial-result.json',raw/'original-initialization-003/result.json')]
    archive=dest/'PRIORITY04_NEXT_DAY_EVIDENCE.zip';assert not archive.exists();members=set();manifest=[]
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,f in files:
            b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
            manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
            if member not in members:z.writestr(member,b);members.add(member)
        z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
    with zipfile.ZipFile(archive) as z:
        for row in manifest:
            b=z.read(row['member']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
    receipt=dict(outcome='SECOND_ORIGINAL_WATER_DAY_OWN_NATIVE_AND_ACTIVE_ORDINARY_DRAINAGE_PASS_O0_O2',
      scope='Actual original water inputs from owned day1to2plusoneDTMAX. Same production bootstrap/kernel, no new production physics or numerical policy. Original SWHEA1 heat/full period/crop rotation remain outside scope.',
      sources={n:sha(ROOT/n) for n in sources},statistics=statistics,native_inventories=native,
      source_identity='Rain windows derive ID from immutable original event index and calendar day; complete interval bounds reconstruct independently of substep/retry. Old first-step native differs only in the explicit window-ID word plus CRC; all physical and other memory words exact.',
      inventory='Independent Python CRC/native reader uses actual matrix theta with source dz/matrix area, complete macro water, pond and nonzero canopy. Every accepted outer prefix separately closes1e-9in the production driver; interval storage increment checked against owned physical inventory.',
      active_drainage='Two short own day2cold observations, not period replays. IO-only serialized observer retains exact public module bytes and exact native endpoint. All14accepted children have positive actual ordinary drainage; nodal/level sums agree, integrated amount equals existing authoritative signed exchange ledger. Fresh full residual is below the actual unchanged allocated criterion.',
      budgets='Original DTMAX.002, DTMIN,30iterations/4backtracks/4retries/16committed transactions; same explicit outer1e-9/16allocation. No flux reduction or tolerance relaxation. Every native route below20s.',
      maximum_native_seconds=max(v for s in statistics for v in s['native_seconds'].values()),
      archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),
      next_batch='Replace the selected first-two-day fixture boundary with one source-backed prescribed crop/calendar application adapter; assess original thermal feedback and conservative canopy capacity decreases before full historical period/day65/66and independent application. No per-day solver repairs or unrelated campaign.',
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (dest/'PRIORITY04_NEXT_DAY_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(archive=receipt['archive'],statistics=statistics)))
if __name__=='__main__':main()
