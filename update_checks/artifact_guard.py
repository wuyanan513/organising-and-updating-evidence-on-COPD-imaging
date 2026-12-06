"""Fail closed when an artifact no longer matches its recorded inputs or bytes."""
from pathlib import Path
import hashlib,json
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  while chunk:=f.read(1024*1024):h.update(chunk)
 return h.hexdigest()
def signature(inputs,parameters):
 payload={'inputs':{str(k):sha(v) for k,v in sorted(inputs.items())},'parameters':parameters}
 return hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),payload
def stamp(path,inputs,parameters,outputs):
 sig,payload=signature(inputs,parameters)
 doc={'signature':sig,**payload,'outputs':{str(k):sha(v) for k,v in sorted(outputs.items())}}
 Path(path).write_text(json.dumps(doc,indent=2,ensure_ascii=False),'utf-8');return doc
def verify(path,inputs,parameters,outputs):
 doc=json.loads(Path(path).read_text('utf-8'));sig,_=signature(inputs,parameters)
 if doc['signature']!=sig:raise ValueError('STALE INPUTS: rebuild index/retrieval/answer artifacts before use')
 expected={str(k):sha(v) for k,v in sorted(outputs.items())}
 if doc['outputs']!=expected:raise ValueError('OUTPUT MISMATCH: artifact bytes differ from the recorded release')
 return True
