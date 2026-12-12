"""Independent original artifact source, physical inventory and native reader."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
from build import BASE,ROOT,SOURCES
from run import observe
H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def read(body,science):
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        assert z.testzip() is None
        source=json.loads(z.read('SOURCE.json'));assert source['actual_head']==science and source['baseline']==BASE
        assert source['status']=='ACTUAL_DAILY_METEO_WATER_SOURCE_AND_DOC_INVERSE_ALL_OTHER_PREDECESSOR_BYTES_PASS'
        q=json.loads(z.read('qualification/RESULT.json'))
        assert q['status']=='ACTUAL_ORIGINAL_DAILY_METEO_WATER_COUPLED_ENERGY_ET_PRESERVATION_ROLLBACK_AND_FULL_NATIVE_COLD_PASS'
        assert q['actual_source']==science and not q['canonical_admitted'] and not q['whole_SWAP_energy_qualified']
        assert q['all_mass_and_energy_limits_unchanged'] and q['excluded_pair_actual_selections']==0
        bld=json.loads(z.read('qualification/steps/BUILD.json'));steps=q['steps'];meteo=q['meteorology'];native=q['application']
        assert bld['actual_source']==steps['actual_driver_source']==steps['actual_build_source']==meteo['actual_driver_source']==native['actual_source']==science
        assert bld['optimization']==steps['optimization']==meteo['optimization']==native['optimization']==q['optimization']
        assert bld['compiler_sha256'] in {'529504042a6630c71ba022c55258f6ee99af068800eb5bfb69979b247e43a5b4','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
        assert bld['modern_production_units_compiled']==14 and bld['production_legacy_units_recompiled']==0
        for path in SOURCES:
            b=blob(science,path);assert bld['source_sha256'][path] in {H(b),H(b.replace(b'\n',b'\r\n'))},path
        # Actual accepted predecessor source, not a purported old owner at HEAD.
        old=blob(BASE,'app/soil_energy08/original_temperature.f90')
        restored=z.read('qualification/steps/parent-adapter.f90').replace(b'\r\n',b'\n')
        restored=restored.replace(b'mod_energy16_parent_temperature',b'mod_energy14_original_temperature')
        restored=restored.replace(b"bind(C,name='energy16_parent_entry')",b"bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')",1)
        assert restored==old
        for mod in ('mod_pmdirect_swetr0_process','mod_reference_et_demand_process'):
            b=z.read('qualification/steps/parent_'+mod+'.f90').replace(b'\r\n',b'\n')
            assert b.replace(('module parent_'+mod).encode(),('module '+mod).encode())==blob(BASE,'src/process/'+mod+'.f90')
        raw=blob(science,'reference/swap-4.3.1/source-archives/SWAP.ZIP')
        assert H(raw)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
        original=zipfile.ZipFile(io.BytesIO(raw)).read('SWAP/MOD_meteo.f90').replace(b'\r\n',b'\n')
        probe=z.read('qualification/steps/original-meteo-query.f90').replace(b'\r\n',b'\n')
        decl=b'real(8),public,save :: original_surface_probe(3)=0d0\n'
        capture=b'      original_surface_probe=[(rns-rnl)*1d6,rho*cp*1000d0/ras,tav]\n'
        assert probe.count(decl)==probe.count(capture)==1
        assert probe.replace(b'module mod_energy16_original_meteo_query',b'module MOD_meteo').replace(decl,b'',1).replace(capture,b'',1)==original
        rows=z.read('qualification/steps/meteo.stdout').decode().splitlines();assert len(rows)==16
        for i in range(0,16,2):
            header=rows[i].split();assert header[0]=='PM';case=int(header[2]);available=header[3]=='T'
            values=list(map(float,rows[i+1].split()));assert len(values)==15 and available==(case<=2)
            if available:assert all(abs(a-b)<=128*2**-52*max(1.,abs(b)) for a,b in zip(values[:3],values[3:6]))
            else:assert values[:6]==[0.]*6
        windows=bld['compiler_sha256']=='529504042a6630c71ba022c55258f6ee99af068800eb5bfb69979b247e43a5b4'
        assert H(z.read('qualification/steps/meteo'+('.exe' if windows else '')))==meteo['binary_sha256']
        assert not z.read('qualification/steps/meteo.stderr')
        observations=[]
        for name,value in steps['positive'].items():
            observations+=observe(zipfile.Path(z,'qualification/steps/'+name+'/'),1)
        assert len(steps['positive'])==6 and len(steps['negative'])==5 and len(steps['default_parent_preservation'])==8
        for name,value in steps['negative'].items():
            prefix='qualification/steps/'+name+'/'
            before=z.read(prefix+'REFUSAL_PHYSICAL_BEFORE.bin');after=z.read(prefix+'REFUSAL_PHYSICAL_AFTER.bin')
            assert before==after and len(after)==value['restored_thermal_bytes']==120028
            assert z.read(prefix+'REFUSAL_INPUT_BEFORE.bin')==z.read(prefix+'REFUSAL_INPUT_AFTER.bin')
            assert z.read(prefix+'UNWRAPPED_ORIGINAL_MUTATED.bin')!=before
            observations+=observe(zipfile.Path(z,prefix),2)
        for key,pins in steps['default_parent_preservation'].items():
            for name,digest in pins.items():
                a=z.read('qualification/steps/default-'+key+'/'+name);b=z.read('qualification/steps/old-'+key+'/'+name)
                assert a==b and H(a)==digest
        from app.soil_energy08.protocol import frames
        full=zipfile.Path(z,'qualification/native/full/original/');cold=zipfile.Path(z,'qualification/native/cold/original/')
        a=list(frames(full/'energy08-trace.txt'));b=list(frames(cold/'energy08-trace.txt'));cut=a[0][0]+1
        assert len(a)==native['full_thermal_frames'] and len(b)==native['cold_thermal_frames'] and b
        assert [f for f in a if f[0]>=cut-1e-8]==b
        assert [s for s in (full/'energy16-surface.txt').read_text().splitlines() if float(s.split()[1])>=cut-1e-8]==(cold/'energy16-surface.txt').read_text().splitlines()
        observations+=observe(full,len(a));observations+=observe(cold,len(b))
        def payload(path):
            with zipfile.ZipFile(io.BytesIO(z.read(path))) as checkpoint:
                assert checkpoint.testzip() is None
                return {n:checkpoint.read(n) for n in ('result.end','macro.bin')}
        assert payload('qualification/native/full/accepted-column-1-day-2.zip')==payload('qualification/native/cold/accepted-column-1-day-2.zip')
        assert native['wrong_model_only_checkpoint_refusal']=='Accepted checkpoint identity, day or content does not match'
        assert native['physical_model_binding_distinct_from_E08'] and native['original_checkpoint_unchanged']
        binding=json.loads(z.read('qualification/native/full/BINDING.json'))
        assert binding['energy_model']['contract']=='original-daily-bare-surface-energy16-v1'
        assert native['unique_new_primary_days']==2 and native['cold_continuation_days']==1
        assert q['original_historical_periods_repeated']==native['original_historical_periods_repeated']==0
        return dict(status='ORIGINAL_ACTUAL_METEO_WATER_HTTP_SOURCE_ENERGY_NATIVE_AND_ET_INDEPENDENT_PASS',
          original_source=science,original_HTTP_sha256=H(body),original_HTTP_bytes=len(body),members=len(z.namelist()),
          optimization=q['optimization'],compiler_sha256=bld['compiler_sha256'],primary_days=2,
          full_native_frames=len(a),cold_native_frames=len(b),complete_native_cold_exact=True,
          actual_original_Penman_reference_exact=True,old_default_boundaries_exact=8,actual_thermal_refusals_exact=5,
          independent_energy_frames=len(observations),
          maximum_independent_cell_J_cm2=str(max(abs(D(v)) for o in observations for v in o['soil_reference']['cell_residual'])),
          maximum_independent_combined_J_cm2=str(max(abs(D(o['combined_energy_residual_J_cm2'])) for o in observations)),
          maximum_independent_skin_J_cm2=str(max(abs(D(o['surface_energy_residual_J_cm2'])) for o in observations)),
          model_executions=0,compiler_executions=0,
          whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
