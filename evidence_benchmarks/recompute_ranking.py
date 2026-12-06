"""Frozen-pool descriptive retrieval metrics; no generated QA answers or human QA scores."""
from pathlib import Path
import json,collections,csv,platform
import numpy as np
import argparse
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--frozen',type=Path,default=HERE/'data'/'ranking_inputs');ap.add_argument('--out',type=Path,required=True);ap.add_argument('--article-map',type=Path,default=HERE/'data'/'ranking_inputs'/'article_map.json');args=ap.parse_args();F=args.frozen;O=args.out;O.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(p.read_text('utf8'))
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
qs=read(F/'questions.json')['questions'];refs=read(F/'references.json')['references'];ratings=read(F/'qrels.json')['ratings'];retr=read(F/'retrieval.json');pmids=read(args.article_map)
qids=[q['id'] for q in qs];roles={q['id']:q['analysis_role'] for q in qs};refids={r['question_id']:r['core_evidence_ids'] for r in refs};rmap=collections.defaultdict(dict)
for r in ratings:rmap[r['question_id']][r['finding_id']]=r['final_grade']
ranked=collections.defaultdict(list)
for r in retr:ranked[r['question_id'],r['method']].append(r)
rows=[]
for qid in qids:
 pool=rmap[qid];ut=sum(v=='U' for v in pool.values())
 for threshold,positive in [('related_1_or_2',{'1','2'}),('direct_2',{'2'})]:
  R=sum(v in positive for v in pool.values())
  for method in ['bm25','bm25_dense_rrf','community_guided']:
   order=sorted(ranked[qid,method],key=lambda r:r['rank'])
   for k in [5,10]:
    picked=order[:k];values=[pool[r['finding_id']] for r in picked];a=sum(v in positive for v in values);u=sum(v=='U' for v in values)
    rows.append({'question_id':qid,'role':roles[qid],'threshold':threshold,'method':method,'k':k,'known_relevant_at_k':a,'U_at_k':u,'U_in_pool':ut,'known_relevant_pool':R,'judged_coverage':(k-u)/k,'precision_if_complete':a/k if u==0 else None,'precision_lower':a/k,'precision_upper':(a+u)/k,'pool_known_recall':a/R if R else None,'pool_recall_lower':a/(R+ut-u) if R else None,'pool_recall_upper':(a+u)/(R+u) if R else None,'unique_articles_at_k':len({pmids[r['finding_id']] for r in picked})})
dump(O/'per_question_metrics.json',rows)
with (O/'per_question_metrics.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
groups={'all':qids,**{role:[q for q in qids if roles[q]==role] for role in sorted(set(roles.values()))}}
summary=[];fields=['judged_coverage','precision_if_complete','precision_lower','precision_upper','pool_known_recall','pool_recall_lower','pool_recall_upper','unique_articles_at_k']
for name,chosen in groups.items():
 for threshold in ['related_1_or_2','direct_2']:
  for method in ['bm25','bm25_dense_rrf','community_guided']:
   for k in [5,10]:
    rr=[r for r in rows if r['question_id'] in chosen and r['threshold']==threshold and r['method']==method and r['k']==k];v={'group':name,'questions':len(chosen),'threshold':threshold,'method':method,'k':k}
    for field in fields:
     values=[r[field] for r in rr if r[field] is not None];v[field]=float(np.mean(values)) if values else None;v[field+'_n']=len(values)
    summary.append(v)
dump(O/'macro_summary.json',summary)
# A fixed family of descriptive paired contrasts; intervals are not adjusted significance claims.
comparisons=[];clusterrecords={};rng=np.random.default_rng(20261110);B=10000
for name,chosen in groups.items():
 parent={q:q for q in chosen}
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 seen={}
 for q in chosen:
  for article in {pmids[f] for f in refids[q]}:
   if article in seen:parent[find(q)]=find(seen[article])
   else:seen[article]=q
 clusters=collections.defaultdict(list)
 for q in chosen:clusters[find(q)].append(q)
 cl=list(clusters.values());clusterrecords[name]={'groups':cl,'n_groups':len(cl),'source_basis':'Shared articles in the confirmed core reference; connected within this analysis subset.'}
 for threshold in ['related_1_or_2','direct_2']:
  for k in [5,10]:
   index={(r['question_id'],r['method']):r for r in rows if r['threshold']==threshold and r['k']==k}
   for left,right in [('community_guided','bm25_dense_rrf'),('community_guided','bm25'),('bm25_dense_rrf','bm25')]:
    for metric in ['precision','pool_recall']:
     eligible=[q for q in chosen if (index[q,left]['U_at_k']==0 and index[q,right]['U_at_k']==0) if metric=='precision' or (index[q,left]['U_in_pool']==0 and index[q,left]['known_relevant_pool']>0)]
     field='precision_if_complete' if metric=='precision' else 'pool_known_recall';v=np.array([index[q,left][field]-index[q,right][field] for q in eligible]);n=len(v)
     if not n:continue
     boot=v[rng.integers(0,n,size=(B,n))].mean(axis=1);ci=np.quantile(boot,[.025,.975]).tolist();cv={q:value for q,value in zip(eligible,v)};blocks=[[cv[q] for q in group if q in cv] for group in cl];blocks=[x for x in blocks if x];G=len(blocks);cci=None
     if G>1:
      sums=np.array([sum(x) for x in blocks]);sizes=np.array([len(x) for x in blocks]);sample=rng.integers(0,G,size=(B,G));clustermeans=sums[sample].sum(axis=1)/sizes[sample].sum(axis=1);cci=np.quantile(clustermeans,[.025,.975]).tolist()
     comparisons.append({'group':name,'threshold':threshold,'k':k,'metric':metric,'left_minus_right':left+' - '+right,'paired_question_n':n,'excluded_for_U_or_no_positive_reference':len(chosen)-n,'mean_difference':float(v.mean()),'question_bootstrap_95_interval':ci,'shared_source_groups':G,'source_cluster_95_interval':cci,'exploratory_descriptive':True})
dump(O/'paired_descriptive_intervals.json',comparisons);dump(O/'shared_source_groups.json',clusterrecords)
human={'151_fixed_questions':len(qids),'3256_final_grades':len(ratings),'U_count':sum(r['final_grade']=='U' for r in ratings),'threshold_definitions':{'related_1_or_2':'Direct support plus specifically useful background','direct_2':'Direct support for at least one required subquestion'},'recall':'Assessed-pool known-reference recall; not exhaustive corpus recall. U bounds explicitly account for uncertainty.','primary_source_groups':clusterrecords['primary_answerable']['n_groups'],'bootstrap_replicates':B,'metrics_do_not_use_generated_answers':True,'runtime':{'python':platform.python_version(),'numpy':np.__version__}};dump(O/'metric_scope.json',human)
print('RETRIEVAL ANALYSIS COMPLETE; primary source groups',human['primary_source_groups'])
for r in summary:
 if r['group']=='primary_answerable' and r['threshold']=='direct_2' and r['k']==5:print(r['method'],'P5 known yield bounds',r['precision_lower'],r['precision_upper'],'pool-known R5',r['pool_known_recall'])
