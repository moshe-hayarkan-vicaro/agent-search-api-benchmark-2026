import os,json,time,urllib.request,urllib.error,sys
queries=json.load(open('/workspace/search-bench/queries.json'))
key=os.environ['EXA_API_KEY']
out=[]
for rep in range(1,4):
 for x in queries:
  payload=json.dumps({'query':x['q'],'type':'auto','numResults':10,'contents':{'highlights':True}}).encode()
  req=urllib.request.Request('https://api.exa.ai/search',data=payload,headers={'x-api-key':key,'Content-Type':'application/json'})
  t=time.perf_counter()
  try:
   with urllib.request.urlopen(req,timeout=90) as r:
    raw=r.read(); status=r.status
   latency=time.perf_counter()-t
   data=json.loads(raw)
   urls=[z.get('url') for z in data.get('results',[])]
   row={**x,'rep':rep,'provider':'exa','status':status,'latency_s':latency,'bytes':len(raw),'urls':urls,'cost':data.get('costDollars'),'request_id':data.get('requestId')}
  except urllib.error.HTTPError as e:
   raw=e.read(); row={**x,'rep':rep,'provider':'exa','status':e.code,'latency_s':time.perf_counter()-t,'bytes':len(raw),'error':raw.decode(errors='replace')[:1000]}
  except Exception as e:
   row={**x,'rep':rep,'provider':'exa','status':0,'latency_s':time.perf_counter()-t,'error':repr(e)}
  out.append(row); print('exa',rep,x['id'],row['status'],round(row['latency_s'],3),len(row.get('urls',[])),flush=True)
  open('/workspace/search-bench/exa-results.json','w').write(json.dumps(out,indent=1))
