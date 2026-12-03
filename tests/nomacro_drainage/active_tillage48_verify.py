"""Current general-calendar owner; preserve original producers and actual corrected readers separately."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage48_parent_admission import parent_admission
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/active_tillage48_verify.py'
PARENT='a49169998b7460cfd72d248b5a450129bad7178f'
EMISSION_SOURCE='7bda4cb5f64ca976957f06796bbd10487fc725ef'
SCIENTIFIC_SOURCE='a379282f9ccf167dfb88e2f43463d6d7cc7aff92'
RETAINED_DATA='f6ffbb8ded5e965c6fd2d36665a8330428d2c665'
SEALED='01f3a2b5d2b5a780634b672193c2f83860e69a67'
EXPECTED={'TILLAGE48_CAUCHY3_SELECTED_SOURCE_REFUSAL_AND_ORIGINAL_CRITICAL_ORACLE_DISCOVERY_RAW_V1': ('3f4238621c4cd22ef1b81ae6dafaa6115998f140d452a56c86b0873aa2170318', '98a9945e92a258770af8a4d5e304409c34477f93817d1f9c2da6244e3a04bfef'), 'TILLAGE48_COMPILED_NATIVE_GUARDS_GIT_SCIENCE_IDENTITIES_AND_CLOSED_COPY_CLEANUP_RAW_V1': ('33065dc09ed6869bfd42b7733ddfb85939a2ca4fada63e0ca73fda680362708a', '6748c0e163b682bdd14c41020c1bc02ec8033cdea463235363b919bf8cc46bc5'), 'TILLAGE48_CORRECTED_ORIGINAL_SCIENCE_TABLE4_SUCCESS_AND_CURRENT_PUBLIC_CONTROLS_RAW_V1': ('996efc7523acea47c999385532c8c74e98d0b93d00beb96127111ca12e82e051', 'f3a7575a4efe3d52bae0eed1439dedc008a7b4fa4e34481c328c474114704248'), 'TILLAGE48_DISCOVERY_AND_REFERENCE_COMPONENT_RAW_V1': ('8754349b1d7dc91b7793efecf51651f7e47902de60a796059a6d5594647c23ea', '81d82c86284c46b3943d43971cc59b3ea62ebe5b97bd34616872bcbe11b3a5ae'), 'TILLAGE48_FIRST_BOUNDARY_COHORT_REFUSAL_AND_PUBLIC_RAW_V1': ('41bface4e13cccc3f4486e08225d2462e2b32ad2e9ea50cf199d54cdd12de77d', 'c59e1a39dd6f2d6bd4fa320c733c8dd02349de7072a94cbee851d13a1a296374'), 'TILLAGE48_INDEPENDENT_UBUNTU_GIT_SCIENCE_AND_EXACT_RELEASE_PROOFS_RAW_V1': ('a41134e068231a07858ffff10935c8305bc4a06ddea829443dd8ff0ab6648ba9', 'cb274c3a7a9d47b62edb1a22cb351abf6aa2d7a4645d29065275e1b85cef21a1'), 'TILLAGE48_POND_V2_SUCCESS_SHALLOW_CAUCHY_PREFIX_REFUSAL_AND_DIAGNOSTICS_RAW_V3': ('c2a611c26d67445c2f40bc8f10b5662ac3c284d0eb8907f7f6d3244299822bbd', '47383bc4a18f61be59718981c275ea163e7b5d08b00148970b48d463c37d9ade'), 'TILLAGE48_REMAINING_BOUNDARY_COHORT_AND_DIAGNOSTICS_RAW_V1': ('e4d79562f44e912ddbea4a9e5283bdf40967b6665a901fac6c05aa671769221c', '017b95bec7c1ce47fa1b1b157e8c1f21c62b7232573d8c8ba08981bf7512ab81'), 'TILLAGE48_TARGETED_CACHE_SUCCESS_TIGHT_CENSORS_AND_POND_DIAGNOSTICS_RAW_V1': ('772078dc0d3bfd6113d365e31dfdca3c369f507da0f4b010e7ad3d232fcfec19', '856ba8e96aaa63f576cacb83b33d9fb941fe0f1184cd316aa8651e6884466002'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15673873361_ORIGINAL_ARTIFACT_V1': ('5251f686f9944aa319fd23934119d52de7be2e95cfb2ec249dbefa28fecd757f', '59adb7a603ff4a1be4bd9f40966faad0fb6a3a2f50962ea6989996d2a9b15edd'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15673982988_ORIGINAL_ARTIFACT_V1': ('8c092e38000d66cc91c1f63fe9405a60c8a2fea034d0957143b1cb523deaaaba', '87237006b680c72b150c4b3097ede57432b0f5ebd0663dade7f846d581f5d6f4'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15674248142_ORIGINAL_ARTIFACT_V1': ('356e3fb13bcda48ccc67a110bfd9e9141765fabe0b2b7f5ac98e1ab5dd3dd9be', '6e12dc1289a2112fdf2b47ab9f94761ac4038261230f71faba20dfffe941fc96'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675317171_ORIGINAL_ARTIFACT_V1': ('cc2167c1e9f68d78308f89de861bb3121940a119d470928a91b46e1c31d72da1', '9e71fb6a7e62b13f6208a2e48023163442798e712978158f0a7270fe0fe79a8d'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675387258_ORIGINAL_ARTIFACT_V1': ('4369c33b6364da8e13072d3d6a6e208e5d92b6cdcee8e9ce496cee6f2ada9fca', '35b4b2c9a88cb2ad8502e08a34958b41f75ae3a3e20aa52d5832f4f8a499734c'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675406826_ORIGINAL_ARTIFACT_V1': ('1980830e17e8724068602fa03b9214634dccb84bee8e79405e622dc48cc340e3', 'f1d5236b45a26ef4bef537c14ba1b080fb17f39fa4f6416af837b2a6e0e08c80'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675437380_ORIGINAL_ARTIFACT_V1': ('560352df305af4385a1926353349f5b7154ab65c0fbc1b231e460d89a6f86b6d', '6d3cefc8dfa49dac31d217abc64d94b51e940e7955d3c2486fb66e5c7a8002c7'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675612006_ORIGINAL_ARTIFACT_V1': ('a3d3dd5c5a328e2444808e49b664b87b8804f4b8689003d9f0d1930ef38d1b70', 'a6f794d5cd407ac147e9eea5f7e9516561b4081773013c6c47a3128dbf1ad8af'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675737189_ORIGINAL_ARTIFACT_V1': ('e73001d9b5b9714ff80f95119b2bf3319cafb3cc85c31a71842ef4841c847205', 'd06dff8a29ca785baddf27c445a563d2fb8190731586a55f3d8f6d665a0774ce'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675762062_ORIGINAL_ARTIFACT_V1': ('a131b11aed3ba772e29953d18e5af2167d2885b1fbff6cda55fb8c4e21d9ac14', '62f854d2fe4407957bb0654ddbdaa3e0263d84ceba959af41e7e597d5be51650'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675907234_ORIGINAL_ARTIFACT_V1': ('9b013afe95e1964fd8d028ab0eb356d22b8cc8cc82c3cfa24ea16aa2f74efa9f', '0a347621e9e5f49b2f8e7a33b25eda32d8a0ffe8706a1874e7ccd6bfd998b550'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675940990_ORIGINAL_ARTIFACT_V1': ('0c32969dbded7e2a57ad09c49fe5dc7d2b34ddd7c7ebdee4d63aa21448969b31', 'f111209c104c4cefaea8d9e810de050cb2576537e5ab4944a0bb2cf0864fda9f'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15675970627_ORIGINAL_ARTIFACT_V1': ('37d3cb2224bad6241fef0a038e2e5fb6144a739274ee1e8d6dab82c4ffabbf4c', '73831a1c8624b32384ea6b0b1b6e6c6b793996772f19f2472e43f3a3658e8147'), 'TILLAGE48_UBUNTU_CURRENT_CONTROLS_15676073985_ORIGINAL_ARTIFACT_V1': ('28266724094f9075e9b9a9951259ed58621aa50a15568697e65f3e1741fe1ec1', '0e0ef443c8950dc2f1f1c4b8534ef877b04dbe839623fc21ac58329bb47b3ebd'), 'TILLAGE48_UBUNTU_O0_MODEL1_REDIST1_ORIGINAL_ARTIFACT_V1': ('6321481cf614dbd818bc49f3fbe02a58518e2414682f5a77edcdb63682423ab0', '7dfc58dfb18c4a7b91a72bcd6163188f33c241f480043e5e6f81135e076ff75b'), 'TILLAGE48_UBUNTU_O0_MODEL1_REDIST2_ORIGINAL_ARTIFACT_V1': ('c9ae97c8ec881efbfc6bb123660e3c33e97f1d173b5112a2c8f96f5daa60e950', '07e49e25f7af8c8830d9854df59aa2993126f4370d60037978423f51fef1a4c4'), 'TILLAGE48_UBUNTU_O0_MODEL2_REDIST1_ORIGINAL_ARTIFACT_V1': ('a5c9f8d0ba5b2556ccff939f795218973496030f42ca82b1d3abcc1e692d965f', 'f5855c4fe2c11a3146e0a0decea2284b83c91b4f32720c7068c44596f32c9090'), 'TILLAGE48_UBUNTU_O0_MODEL2_REDIST2_ORIGINAL_ARTIFACT_V1': ('e80196aebe55331b33ceb85cbfb467e951693e41d8a29bed270910b5196aa691', '10cab3e1d9576abdeb2eacb85e3e098afaf2dcbaf43dbee142d8182f9163af5d'), 'TILLAGE48_UBUNTU_O0_MODEL3_REDIST1_ORIGINAL_ARTIFACT_V1': ('0bce005bbd563a8aaf6f77bc44fba9b976d558f37e78d8fb43dffcf18f646ec3', 'c07be53553b370ddf0adb0e5efe72170b5627b2401efbbb9ad4231f23ad39a82'), 'TILLAGE48_UBUNTU_O0_MODEL3_REDIST2_FUTURE_ORIGINAL_ARTIFACT_V1': ('8b5bdfa98f6dec342ecb6f5b8f1ab1e25bf147621b67ac1d86856f757e1149e4', '633ac735f7a21b297ab2c1f6c63e96f1a7e355ba7a305b927b852b775112d14d'), 'TILLAGE48_UBUNTU_O0_MODEL3_REDIST2_ORIGINAL_ARTIFACT_V1': ('97810509ef5c465e85a6488f4c112327cb3aec3117a9eba8a249b2857d41ee2a', 'd662c4add14cf88dd786cd11a6a401e9230078b3eabfd551477bd5c2a1e9c0a0'), 'TILLAGE48_UBUNTU_O2_MODEL1_REDIST1_ORIGINAL_ARTIFACT_V1': ('0080f6fe707f21bdec63914d5e0740f069d836df5505d61792e785347f512d08', '8441f070db8fceb1e888f9d11a1e811b611f6372fbdf86f37dc9e5122f0f234e'), 'TILLAGE48_UBUNTU_O2_MODEL1_REDIST2_ORIGINAL_ARTIFACT_V1': ('41637ea2d0e1936334fafe34096291de085279b2e940c932c36a51cec88da7f6', 'adb621291a3cfac773fd5a9a99f21a355afdc57563a8c80b78f7b10c720b1d4e'), 'TILLAGE48_UBUNTU_O2_MODEL2_REDIST1_ORIGINAL_ARTIFACT_V1': ('4fe1cda3ac664fe4bf804a6dbb9aa70df3f121e0c8afc2cc32a2718ccac46ea5', '984f5696e3dba1eb73dd3f30d01d6b10cf107c9ba8ea8c29ad87222607d20175'), 'TILLAGE48_UBUNTU_O2_MODEL2_REDIST2_ORIGINAL_ARTIFACT_V1': ('33d602cf1b0bedc9b63b046750457b3b160771b86367b630f8988518662f9411', '75896753ec146a1cc33d8143afdcecfde356a5f21152df402c03fe8fcc3f72f4'), 'TILLAGE48_UBUNTU_O2_MODEL3_REDIST1_ORIGINAL_ARTIFACT_V1': ('ba49254dc5eceba7d70efbdbde7c8638bb0bf0614ee31de005221307ad8c25e8', 'd551ef83caddc8cc5122ae87469af397f5ced8cfdee7c06657185f9c6c0043ce'), 'TILLAGE48_UBUNTU_O2_MODEL3_REDIST2_FUTURE_ORIGINAL_ARTIFACT_V1': ('afafb0ff4a91c33db27540c031904858d56f3e6b275327fe21985191b483269d', '049e36f96fddd7c989d5dcef528f1c1cc6fb7c4b94b85b87d75fd64840d22989'), 'TILLAGE48_UBUNTU_O2_MODEL3_REDIST2_ORIGINAL_ARTIFACT_V1': ('4314a1060c82848abecd08a8de55f2c956c2aa342ac2b13b9d4941b6d454abd6', '134ca764761535f1e5b7e5575e223d6790cfae4b1cfa838848031f3babf9ab7d'), 'TILLAGE48_UBUNTU_TERMINAL_CI_DECODED_LOGS_AND_EXACT_CUSTODY_METHODS_RAW_V1': ('e491b9b8b1ad5ee2845db2e70b872f6ed2aff29a96334fb0b92e89af39edb9ef', 'b9f6917327ee68583b68d4efb97ed0209e67c45b12600368ce69962cf0f9f439'), 'TILLAGE48_WINDOWS150_UBUNTU42_INDEPENDENT_GIT_SCIENCE_AND_ORIGINAL_HTTP_CUSTODY_RAW_V1': ('8b22849c63b2c9712af0f21034e314f55be36c045556e9795ddb46e1be5284ba', '3999e08fe29d4017f77ef76c78f2414484a533c2d9e9a2a67cfcd53621c5d58d'), 'TILLAGE48_WINDOWS_CURRENT34_COMPILED_PUBLIC_EARLY_CONTROLS_RAW_V1': ('a79fe4a278ab36da1c664c2df8b14410745371d356eaa95286b1ffc6cc83baf2', '7c6a02a7c46d981f9e4b6d9de0f934723bc776fc46670d5233db5672caf66357'), 'TILLAGE48_WINDOWS_O0_MODEL1_REDIST1_COHERENT_HOSTS_RAW_V1': ('b87f1ee192fc04d2b4bb916b9740c5af093b96ee7ba303bdaf145f308388826f', '2ce24167bcc63e33dbc37cc4183524384d5190e8f313976cd317d070b8e94c38'), 'TILLAGE48_WINDOWS_O0_MODEL1_REDIST2_COHERENT_HOSTS_RAW_V1': ('516e28c2ee4bf07ed816edaf1826b9ceb78db792b42dc438e83177b8723fdd36', '0cccd15a50618f2485db3c1429381065f78b8a3248c8b3a001f7c0de9b3cfb4a'), 'TILLAGE48_WINDOWS_O0_MODEL2_REDIST1_COHERENT_HOSTS_RAW_V1': ('0fbb6d71ef6249ebe65653c36ef4d5ece97c24d654214819a5204c2360c5ade5', '7627175306bcfc6f538f3df4e647bee636c460a5eca357dbef136c74914b324c'), 'TILLAGE48_WINDOWS_O0_MODEL2_REDIST2_COHERENT_HOSTS_RAW_V1': ('bee6e0e4eb25e2519780b7d9075678a8e7ec0dec5449b0b599481aedcedd226f', '810e2808a4648304bc0514ed1223e4f1a4d5220197fd541d7db770f8327fc576'), 'TILLAGE48_WINDOWS_O0_MODEL3_REDIST1_COHERENT_HOSTS_RAW_V1': ('6b34df08d4e74d3e154e9e2342424e200aca323b8084a296bad9b2319fe31908', 'b999bf37946a1a1962475114cea58f10d508929d764625161dc871801e5bc853'), 'TILLAGE48_WINDOWS_O0_MODEL3_REDIST2_COHERENT_HOSTS_RAW_V1': ('f9ccc52eb936191481ff055db2ca177d9a36077412fb86dd6abc4c552c333953', '0131edd84f429b5ccc5fe69a84c722f04b94b4747884982f5a7e134735992117'), 'TILLAGE48_WINDOWS_O0_MODEL3_REDIST2_FUTURE_COHERENT_HOSTS_RAW_V1': ('605aaaf9f6cbde9733055a083fd8c7d35ed4775df46b819bf99cf1362a6174be', '6c62c24f485b67e7d2fea527f4ca4dbc658dcf568a388866da41a96a0dc59490'), 'TILLAGE48_WINDOWS_O2_MODEL1_REDIST1_COHERENT_HOSTS_RAW_V1': ('487fe31b22f531a6d15f5139a9f28cc6bb3ad60f6218ee6170e2ea4de81f5ab7', '2147fc8605a6e3dba561a60f0e6e08102c94fd7b11b294e82b856285e03207c6'), 'TILLAGE48_WINDOWS_O2_MODEL1_REDIST2_COHERENT_HOSTS_RAW_V1': ('9416bcdda9845a11dd8c8a161b6776178b3cdd557f6a2d03ffaeca982362b1b7', 'beb5c319d6725382f81af360a0289b2b273a8373ab1256d133fe79011b55dd5c'), 'TILLAGE48_WINDOWS_O2_MODEL2_REDIST1_COHERENT_HOSTS_RAW_V1': ('3ac6f2a1a9c71b982c5e021277623e264362cc30724a4cab8fc675308bc187fc', '5c6aca4738374d20d8ff06f18fe094d559dfbe2d3bd7b0459678069b41271c19'), 'TILLAGE48_WINDOWS_O2_MODEL2_REDIST2_COHERENT_HOSTS_RAW_V1': ('7dbad37664a301b2fc361d01d2ea79f490688423b0849ad68e0a8ab220919397', '0dc34a507eb648df3977a66795a362e244071c1e6222b6bd0953324e0371bae4'), 'TILLAGE48_WINDOWS_O2_MODEL3_REDIST1_COHERENT_HOSTS_RAW_V1': ('a62da6d258df9842a8715781d5e9cf92811cf7c639ae1789960cefd354d7ec63', '329e3329b0977ce65fd2e36be0b095229e5377650dcb02b0481d82e0aa5e64a4'), 'TILLAGE48_WINDOWS_O2_MODEL3_REDIST2_COHERENT_HOSTS_RAW_V1': ('3774864c83a3829c50cd38109f06da94c2fa43a8a091735f54486f9c995f688f', 'cc6e12141be91fe0743ae922af6e49d0c6501be8d786361c0db0bc443b189ad3'), 'TILLAGE48_WINDOWS_O2_MODEL3_REDIST2_FUTURE_COHERENT_HOSTS_RAW_V1': ('8307cb99a12a96358e55418192cdfc00c4eb072f7418702960b3030cf233c6f0', '28e55fe0decd8fec2e47dd8847a03b451d07334db389d0fb68fd116989a1aaee'), 'TILLAGE48_WINDOWS34_INDEPENDENT_PE_NATIVE_PUBLIC_AND_CURRENT_SOURCE_BASIS_RAW_V1': ('4714d3506683bf74ca82d3e49eddf96208fc4310d29ef5cef455d30dc1dd05a3', 'bba0838b39aabc84c8f94621c0d8e89b98216e1cd4cb7ab9e76cd0202140d794'), 'TILLAGE48_CURRENT_420_HOST_3420_COLD_BASIS_84_CONTROLS_CI_AND_CLOSED_COPY_CUSTODY_RAW_V1': ('e699e6b07c036f61fc7c1719546db14a1823c4cd2c668bf316425864610ff469', '4aaffde811532e25b4b84f44011433fabc35a2165d74d10b4a36ce43a4856cdf'), 'TILLAGE48_INSTALLED_CURRENT_METHODS_ORIGINAL_REFERENCE_AND_CLOSED_BUILD_CUSTODY_RAW_V1': ('32900f810c178b58f4cd869065992d366bc0e95929e4f47dfed850c5fe179b37', '341f083142f20159cffea9684dd55f46dc17de2db767f13ed0e5cde525d11ee8')}
EXPECTED_COUNT=57
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())

def inverse():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 production={'app/hybrid_water/active_tillage43.py','app/hybrid_water/active_tillage48_cauchy_polish.py','app/hybrid_water/active_tillage48_pond_polish.py','app/hybrid_water/active_tillage48_water_polish.py','app/hybrid_water/daily_coupling.py','app/hybrid_water/daily_host.py','app/hybrid_water/experimental_project.py','app/hybrid_water/original_output.py','app/hybrid_water/original_tillage_saturated_reference48.py','tools/solute/run_water.py'}
 allowed=production|{PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in previous:
  if path not in allowed:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 assert git('diff','--name-only',EMISSION_SOURCE,'HEAD','--','app','src','tools','reference')==b'','Changed tested boundary48 production source'
 assert set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==production
 return dict(actual_qualified_production_source=EMISSION_SOURCE,subsequent_production_source_unchanged=True,original_reference38_source_and_namespaces_preserved=True,selected_reference48_physical_change='Explicit original iRedist2 zero-capacity finite-volume expelled water transfer into existing pond; separate reference hash and native namespace',derived_cache_change='Refresh original WatStor after daily instantaneous tillage before original flux reconstruction',numerical_choices='Explicit stricter1e-12 water Newton target and existing exact linear pond Jacobian; declared direct water-only Cauchy trial receipt',default_or_fixed_RC3_equations_changed=False,original_source_BUILD_or_native_rebound=False)

def validate_raw(proof):
 assert len(EXPECTED)==EXPECTED_COUNT and EXPECTED_COUNT>=56,'Complete current raw inventory has not been sealed'
 for stem,(digest,manifest_digest) in EXPECTED.items():
  with ExitStack() as stack:
   assert SHA((proof/(stem+'.json')).read_bytes())==manifest_digest,'Changed original raw manifest: '+stem
   archive=Archive(proof,stem,stack);assert archive.record['sha256']==digest,'Changed original raw archive: '+stem
   for name in archive.names:archive.get(name)
 return dict(original_archives=len(EXPECTED),whole_archive_CRC_and_member_SHA_verified=True)

def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Final actual current source not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
 physical=inverse()
 for path,item in tree(SCIENTIFIC_SOURCE).items():
  if path.startswith(('tests/nomacro_drainage/active_tillage48','tests/nomacro_drainage/original_tillage_')):
   assert current[path]==item,'Changed qualified uniform-horizon scientific method: '+path
 retained=tree(RETAINED_DATA)
 for stem in EXPECTED:
  path=PREFIX+stem+'.json';assert current[path]==retained[path],'Changed original retained calendar raw manifest: '+path
  record=json.loads(git('show','HEAD:'+path))
  for part in record.get('parts',[dict(file=stem+'.zip')]):
   path=PREFIX+part['file'];assert current[path]==retained[path],'Changed original retained calendar raw archive: '+path
 parent_admission(data_source())
 tracked=tracked_working_files();pending=[];observed=0
 present,actual_metadata=working_metadata(R,tracked)
 for path,(mode,kind,digest) in current.items():
  assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
  if path!=SELF:assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
  if not present[path]:continue
  raw=(R/path).read_bytes()
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,SHA(raw)))
  observed+=1
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
 after,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('show','HEAD:'+SELF));before,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('show',SEALED+':'+SELF))
 assert n==m==1 and after==before,'Changed current source-owner body'
 attrs,attribute_commands=source_attributes(R,[p for p,_,_ in pending]);unusual=[]
 for path,digest,original in pending:
  raw=(R/path).read_bytes();assert SHA(raw)==original
  if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
 eols,commands=actual_eol_inventory([p for p,_,_ in unusual])
 for path,digest,original in unusual:
  raw=(R/path).read_bytes();assert SHA(raw)==original;original_git_payload(raw,path,digest,eols)
 route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py';actual=git('show','HEAD:'+route);prior=git('show',PARENT+':'+route)
 new=b' import active_tillage48_verify as closed_owner\n';old=b' import active_tillage47_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from active_tillage48_host_archives import host_cohorts
 from active_tillage48_portable_control_science import portable_controls
 from active_tillage48_windows_control_science import windows_controls,previous_windows_controls
 from active_tillage48_previous_source_science import audit as previous_source
 from active_tillage48_ci_custody import audit as ci_audit
 from active_tillage48_reference_science import audit as reference_audit
 host=host_cohorts(proof);assert (host['contexts'],host['primary_days'],host['exact_cold_windows'])==(420,14700,3420)
 portable=portable_controls(proof);windows=windows_controls(proof);base=previous_windows_controls(proof)
 assert (portable['contexts'],windows['contexts'],len(base['contexts']))==(42,34,8)
 counts={key:portable['counts'][key]+windows['counts'][key]+base['counts'][key] for key in ('compiled_refusals','genuine_compiled','public_endpoints','early_refusals')}
 assert counts==dict(compiled_refusals=1044,genuine_compiled=168,public_endpoints=336,early_refusals=252)
 prior=previous_source();assert len(prior['contexts'])==21
 reference=reference_audit(proof);assert len(reference['saturation'])==len(reference['critical'])==2
 ci=ci_audit(proof);assert len(ci['jobs'])==28 and ci['original_host_contexts']==210 and ci['current_control_contexts']==42
 return dict(status='FOUR_HUNDRED_TWENTY_ORIGINAL_BOUNDARY_HOSTS_3420_COLD_84_CURRENT_READER_SEAMS_AND_GENUINE_PARENT_ADMISSION_PASS',actual_host=host,portable_current_controls=portable,Windows_current_controls=windows,previous_eight_Windows_current_controls=base,actual_control_counts=counts,unchanged_canonical47_generator_on_21_literal_archived_inputs=prior,qualification_CI=ci,actual_original_reference_components=reference,inherited_actual_canonical=parent,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True)


def guard_previous_source():
 source();proof=data_source();validate_raw(proof);parent=parent_admission(proof);science(proof,parent);return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from active_tillage47_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_TILLAGE_BOUNDARY48_CURRENT_READERS_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,actual_host_contexts=420,actual_primary_days=14700,actual_cold_windows=3420,actual_current_reader_control_contexts=84,compiled_native_refusals=1044,compiled_genuine_controls=168,public_native_endpoints=336,early_public_refusals=252,unchanged_previous_canonical_generator_input_contexts=21,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
