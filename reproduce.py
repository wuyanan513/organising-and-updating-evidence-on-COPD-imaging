"""CPU-only verification from saved predictions; no downloads, training or new labels."""
from pathlib import Path
import argparse, hashlib, json, math, subprocess, sys
ROOT=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def compare(a,b,where='root'):
    if isinstance(a,dict):
        if set(a)!=set(b):raise AssertionError('Different keys at '+where)
        for k in a:
            if k!='created_utc':compare(a[k],b[k],where+'.'+k)
    elif isinstance(a,list):
        if len(a)!=len(b):raise AssertionError('Different lengths at '+where)
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,f'{where}[{i}]')
    elif isinstance(a,(int,float)) and not isinstance(a,bool):
        if not isinstance(b,(int,float)) or not math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12):
            raise AssertionError(f'Numeric mismatch at {where}: {a} vs {b}')
    elif a!=b:raise AssertionError('Value mismatch at '+where)
def integrity():
    rows=load(ROOT/'MANIFEST.json')['files']
    for r in rows:
        p=ROOT/r['path']
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:
            raise AssertionError('Missing/changed file: '+r['path'])
    print(f'File integrity passed: {len(rows)} files.')
    return len(rows)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check-only',action='store_true');args=ap.parse_args()
    n=integrity()
    if args.check_only:return
    specs=[
        ('question_answering','question_answering/analysis/recompute_QA150.py','question_answering/statistics.json','question_answering/analysis/recomputed/statistics.json'),
        ('development_extraction','development_evaluation/recompute.py','development_evaluation/expected/paired_statistics.json','development_evaluation/recomputed/paired_statistics.json'),
        ('independent_test','independent_test/recompute.py','independent_test/expected/independent_test_results.json','independent_test/recomputed/analysis/independent_test_results.json'),
        ('corpus_counts','corpus/recompute_counts.py','corpus/source_objects/expected_counts.json','corpus/recomputed/corpus_counts.json'),
    ]
    logdir=ROOT/'verification_output';logdir.mkdir(exist_ok=True);report=[]
    for name,script,expected,actual in specs:
        p=subprocess.run([sys.executable,'-X','utf8',str(ROOT/script)],cwd=ROOT,capture_output=True,text=True,encoding='utf8')
        (logdir/(name+'.log')).write_text(p.stdout+'\n'+p.stderr,encoding='utf8')
        if p.returncode:raise RuntimeError(name+' failed; see verification_output/'+name+'.log')
        compare(load(ROOT/expected),load(ROOT/actual))
        report.append({'module':name,'numeric_results_match':True})
        print(name+': saved-input recomputation matches recorded results.')
    (logdir/'verification.json').write_text(json.dumps({'manifest_files':n,'comparisons':report,'gpu_or_network_used':False,'scope':'Statistical recomputation only, not a new model run or an external-access test.'},indent=2),encoding='utf8')
if __name__=='__main__':main()
