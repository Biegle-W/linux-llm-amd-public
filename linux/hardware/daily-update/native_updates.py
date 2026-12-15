"""Provisional updates only for enabled, independently qualified native profiles."""
from pathlib import Path
import json,os,secrets,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'dsh'))
from qualified_native_runtime import config_fingerprint,digest
from short_cases import write

def entries(family):
 registry=json.loads((ROOT/'dsh/qualified-native-profiles.json').read_text())
 catalog=json.loads((ROOT/'dsh'/(family+'-profiles.json')).read_text())
 return {model:record for model,record in registry['profiles'].items() if record['family']==family and record['status']=='passed' and catalog.get(model,{}).get('enabled',family!='maya')}

def current(family):
 revisions={r['source_commit'] for r in entries(family).values()}
 return next(iter(revisions)) if len(revisions)==1 else 'mixed:'+','.join(sorted(revisions))

def install(family,stage,revision,source,models=None):
 registry_path=ROOT/'dsh/qualified-native-profiles.json';catalog=json.loads((ROOT/'dsh'/(family+'-profiles.json')).read_text());registry=json.loads(registry_path.read_text())
 selected=entries(family)
 if not selected:raise RuntimeError('No independently qualified enabled native profiles')
 if models is not None:
  requested=set(models)
  if not requested or requested-set(selected):raise RuntimeError('Requested native profile is not independently qualified and enabled')
  selected={model:record for model,record in selected.items() if model in requested}
 rollback=stage/'native-rollback';rollback.mkdir();snapshots={}
 for path in [registry_path,*[ROOT/'dsh'/catalog[m]['config'] for m in selected]]:
  snapshots[str(path)]=path.read_text()
 write(rollback/'files.private.json',snapshots)
 token=secrets.token_hex(24)
 for model,record in selected.items():
  path=ROOT/'dsh'/catalog[model]['config'];cfg=json.loads(path.read_text())
  binary=source/record['binary_relative']
  if not binary.is_file():raise RuntimeError('Candidate lacks qualified binary '+str(binary))
  if family=='maya' and '--glm-pack' in cfg.get('args',[]) and 'MAYA_HIPBLASLT_TUNING' in cfg.get('env',{}):
   # Match the pinned ROCm 7.2.3 SDK. Never inherit a different build's solution IDs.
   table=source/'tools/hip/gfx1100-glm-hipblaslt-100202.txt'
   rows=[line.split() for line in table.read_text().splitlines() if line.strip() and not line.lstrip().startswith('#')]
   if len(rows)<2 or rows[0]!=['MAYA_HIPBLASLT_TUNING_V1','gfx1100','100202']:
    raise RuntimeError('Missing or incompatible gfx1100 Maya GLM hipBLASLt tuning table')
   cfg['env']['MAYA_HIPBLASLT_TUNING']=str(table)
  cfg.update(cwd=str(source),exe=str(binary));cfg['local_validation']={'status':'candidate','source_commit':revision,'binary_sha256':digest(binary),'scope':'Provisional short-tool qualification; public callers are rejected until finalization.'}
  write(path,cfg)
  updated=dict(record,status='candidate',candidate_owner=token,source=str(source),source_commit=revision,binary=str(binary),binary_sha256=digest(binary),config_sha256=config_fingerprint(cfg))
  registry['profiles'][model]=updated
 write(registry_path,registry)
 return token

def finalize(stage,revision):
 registry_path=ROOT/'dsh/qualified-native-profiles.json';registry=json.loads(registry_path.read_text());snapshots=json.loads((stage/'native-rollback/files.private.json').read_text())
 for model,record in registry['profiles'].items():
  if record.get('status')!='candidate':continue
  if record['source_commit']!=revision:raise RuntimeError('Unexpected candidate revision')
  family=record['family'];catalog=json.loads((ROOT/'dsh'/(family+'-profiles.json')).read_text());path=ROOT/'dsh'/catalog[model]['config']
  if str(path) not in snapshots:raise RuntimeError('Unexpected provisional native profile')
  cfg=json.loads(path.read_text());cfg['local_validation'].update(status='passed',config_sha256=config_fingerprint(cfg),evidence=str(stage.relative_to(ROOT)),scope='One strict two-step DSH read-tool round trip and required per-card parity; no full-window or sustained-performance claim.')
  write(path,cfg);record.update(status='passed',evidence=str(stage.relative_to(ROOT)));record.pop('candidate_owner',None)
 write(registry_path,registry)
 pin_promoted()

def pin_promoted():
 # Owner, December 11 2026: a promoted build must not keep running from the scratch stage folder.
 # Copies it to runtimes/ and repoints the sealed profiles (hardware/pin_runtime.py); a failure leaves
 # the promotion in place and says so, because the build still works from the stage until it is pinned.
 try:
  import importlib.util
  spec=importlib.util.spec_from_file_location('pin_runtime',Path(__file__).resolve().parents[1]/'pin_runtime.py')
  pin_runtime=importlib.util.module_from_spec(spec);spec.loader.exec_module(pin_runtime)
  pin_runtime.pin(False,check_busy=False,root=ROOT)
 except BaseException as error:
  print('pin_runtime: promoted build still runs from hardware/generated; run python3 hardware/pin_runtime.py pin:',error,flush=True)

def rollback(stage):
 path=stage/'native-rollback/files.private.json'
 if not path.exists():return False
 for name,text in json.loads(path.read_text()).items():
  target=Path(name);temporary=target.with_name(target.name+'.restore');temporary.write_text(text);temporary.replace(target)
 return True
