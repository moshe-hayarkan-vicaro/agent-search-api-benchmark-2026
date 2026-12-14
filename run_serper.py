import os,json,time,urllib.request,urllib.error
queries=json.load(open('/workspace/search-bench/queries.json'))
key=os.environ['SERPER_API_KEY']
out=[]
for rep in range(1,4):
 for x in queries:
  payload=json.dumps({'q':x['q'],'num':10}).encode()
  req=urllib.request.Request('https://google.serper.dev/search',data=payload,headers={'X-API-KEY':key,'Content-Type':'application/json'})
  t=time.perf_counter()
  try:
   with urllib.request.urlopen(req,timeout=90) as r:
    raw=r.read(); status=r.status
   latency=time.perf_counter()-t
   data=json.loads(raw)
   urls=[z.get('link') for z in data.get('organic',[])]
   row={**x,'rep':rep,'provider':'serper','status':status,'latency_s':latency,'bytes':len(raw),'urls':urls,'credits':data.get('credits')}
  except urllib.error.HTTPError as e:
   raw=e.read(); row={**x,'rep':rep,'provider':'serper','status':e.code,'latency_s':time.perf_counter()-t,'bytes':len(raw),'error':raw.decode(errors='replace')[:1000]}
  except Exception as e:
   row={**x,'rep':rep,'provider':'serper','status':0,'latency_s':time.perf_counter()-t,'error':repr(e)}
  out.append(row); print('serper',rep,x['id'],row['status'],round(row['latency_s'],3),len(row.get('urls',[])),flush=True)
  open('/workspace/search-bench/serper-results.json','w').write(json.dumps(out,indent=1))
