"""Offline staging helper, not an automatic live update/retraction implementation."""
from pathlib import Path
import shutil,json,uuid,datetime,os
def run_in_staging(source_project,release_root,callback):
 source=Path(source_project).resolve();root=Path(release_root).resolve()
 if source==root or source in root.parents or root in source.parents:
  raise ValueError('Release root and source project must be separate, non-nested directories')
 root.mkdir(parents=True,exist_ok=True);lock=root/'UPDATE.lock'
 try:fd=os.open(str(lock),os.O_CREAT|os.O_EXCL|os.O_WRONLY)
 except FileExistsError:raise RuntimeError('Another update holds the release lock')
 os.close(fd)
 release_id=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')+'_'+uuid.uuid4().hex[:8]
 dest=root/release_id/'project'
 try:
  shutil.copytree(source,dest)
  result=callback(dest)
  (dest.parent/'SUCCESS.json').write_text(json.dumps(result,default=str,indent=2),'utf-8')
  pointer={'release_id':release_id,'project':str(dest.relative_to(root)),'validation':'offline callback completed'}
  temp=root/(release_id+'.current.tmp');temp.write_text(json.dumps(pointer,indent=2),'utf-8')
  os.replace(temp,root/'CURRENT.json')
  return pointer
 except Exception as exc:
  dest.parent.mkdir(parents=True,exist_ok=True)
  (dest.parent/'FAILED.json').write_text(json.dumps({'error':type(exc).__name__+': '+str(exc),'current_pointer_unchanged':True}), 'utf-8')
  raise
 finally:lock.unlink(missing_ok=True)
