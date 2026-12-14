import json,glob,statistics,urllib.parse,collections,math,os

def domain(u):
 try:
  h=urllib.parse.urlparse(u).hostname or ''
  return h.lower().removeprefix('www.')
 except: return ''
def match(u,t):
 h=domain(u); t=t.lower().removeprefix('www.')
 return h==t or h.endswith('.'+t)
def percentile(a,p):
 a=sorted(a); k=(len(a)-1)*p; f=math.floor(k); c=math.ceil(k)
 return a[f] if f==c else a[f]*(c-k)+a[c]*(k-f)
def score(rows):
 calls=[]; perq=[]
 for r in rows:
  urls=r.get('urls') or []; hits=[]
  for rank,u in enumerate(urls,1):
   if any(match(u,t) for t in r['targets']): hits.append(rank)
  first=min(hits) if hits else None
  unique_targets=len({t for t in r['targets'] if any(match(u,t) for u in urls)})
  required=r.get('min_targets',1)
  calls.append({'id':r['id'],'rep':r['rep'],'category':r['category'],'hit1':first is not None and first<=1,'hit5':first is not None and first<=5,'hit10':first is not None and first<=10,'diversity_hit10':unique_targets>=required,'rr':1/first if first else 0,'official':any(match(u,t) for u in urls for t in r['targets']) if r['category']!='diversity' else None,'unique_domains':len({domain(u) for u in urls if domain(u)})/max(1,len(urls)),'dup_urls':len(urls)-len(set(urls)),'latency':r['latency_s'],'bytes':r['bytes'],'nurls':len(urls),'targets_found':unique_targets,'required':required})
 for qid in sorted({r['id'] for r in rows}):
  cr=[c for c in calls if c['id']==qid]; perq.append({'id':qid,'hit10_values':[c['hit10'] or c['diversity_hit10'] for c in cr],'rr_values':[c['rr'] for c in cr]})
 def mean(k,subset=None):
  z=[c[k] for c in calls if (subset is None or subset(c)) and c[k] is not None]; return statistics.mean(z) if z else None
 std=[c for c in calls if c['category']!='diversity']
 div=[c for c in calls if c['category']=='diversity']
 return {'n':len(calls),'successes':sum(r['status']==200 for r in rows),'hit@1':mean('hit1',lambda c:c['category']!='diversity'),'hit@5':mean('hit5',lambda c:c['category']!='diversity'),'hit@10':mean('hit10',lambda c:c['category']!='diversity'),'diversity_hit@10':mean('diversity_hit10',lambda c:c['category']=='diversity'),'MRR':mean('rr'),'official_source_rate':mean('official'),'mean_domain_diversity':mean('unique_domains'),'mean_duplicate_urls':mean('dup_urls'),'mean_urls':mean('nurls'),'p50_latency_s':percentile([c['latency'] for c in calls],.5),'p95_latency_s':percentile([c['latency'] for c in calls],.95),'mean_latency_s':mean('latency'),'mean_bytes':mean('bytes'),'estimated_tokens_mean':mean('bytes')/4,'unstable_queries':[q['id'] for q in perq if len(set(q['hit10_values']))>1],'by_category':{cat:{'hit@1':mean('hit1',lambda c:c['category']==cat),'hit@5':mean('hit5',lambda c:c['category']==cat),'hit@10':mean('hit10',lambda c:c['category']==cat),'diversity_hit@10':mean('diversity_hit10',lambda c:c['category']==cat),'MRR':mean('rr',lambda c:c['category']==cat),'p50_latency_s':percentile([c['latency'] for c in calls if c['category']==cat],.5)} for cat in sorted({c['category'] for c in calls})}}
allout={}
for f in glob.glob('*-results.json'):
 p=os.path.basename(f).replace('-results.json','')
 rows=json.load(open(f)); allout[p]=score(rows)
open('scores.json','w').write(json.dumps(allout,indent=1))
print(json.dumps(allout,indent=1))
