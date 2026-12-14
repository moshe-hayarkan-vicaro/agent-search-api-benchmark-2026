import os,json,time,urllib.request,urllib.error
queries=json.load(open('/workspace/search-bench/queries.json'))
key=os.environ['PARALLEL_API_KEY']
out=[]
for rep in range(1,4):
 for x in queries:
  payload=json.dumps({'objective':'Find the most relevant authoritative web results for the query','search_queries':[x['q']],'advanced_settings':{'max_results':10}}).encode()
  req=urllib.request.Request('https://api.parallel.ai/v1/search',data=payload,headers={'x-api-key':key,'Content-Type':'application/json'})
  t=time.perf_counter()
  try:
   with urllib.request.urlopen(req,timeout=90) as r:
    raw=r.read(); status=r.status
   latency=time.perf_counter()-t
   data=json.loads(raw)
   urls=[z.get('url') for z in data.get('results',[])[:10]]
   row={**x,'rep':rep,'provider':'parallel','status':status,'latency_s':latency,'bytes':len(raw),'urls':urls,'search_id':data.get('search_id'),'session_id':data.get('session_id'),'result_count':len(data.get('results',[]))}
  except urllib.error.HTTPError as e:
   raw=e.read(); row={**x,'rep':rep,'provider':'parallel','status':e.code,'latency_s':time.perf_counter()-t,'bytes':len(raw),'error':raw.decode(errors='replace')[:1000]}
  except Exception as e:
   row={**x,'rep':rep,'provider':'parallel','status':0,'latency_s':time.perf_counter()-t,'error':repr(e)}
  out.append(row); print('parallel',rep,x['id'],row['status'],round(row['latency_s'],3),len(row.get('urls',[])),flush=True)
  open('/workspace/search-bench/parallel-results.json','w').write(json.dumps(out,indent=1))
