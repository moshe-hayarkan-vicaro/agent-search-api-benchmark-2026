import os,json,time,urllib.request,urllib.error
queries=json.load(open('/workspace/search-bench/queries.json'))
key=os.environ['TAVILY_API_KEY']
out=[]
for rep in range(1,4):
 for x in queries:
  payload=json.dumps({'query':x['q'],'search_depth':'basic','max_results':10,'include_answer':False,'include_raw_content':False}).encode()
  req=urllib.request.Request('https://api.tavily.com/search',data=payload,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
  t=time.perf_counter()
  try:
   with urllib.request.urlopen(req,timeout=90) as r:
    raw=r.read(); status=r.status
   latency=time.perf_counter()-t
   data=json.loads(raw)
   urls=[z.get('url') for z in data.get('results',[])]
   row={**x,'rep':rep,'provider':'tavily','status':status,'latency_s':latency,'bytes':len(raw),'urls':urls,'request_id':data.get('request_id')}
  except urllib.error.HTTPError as e:
   raw=e.read(); row={**x,'rep':rep,'provider':'tavily','status':e.code,'latency_s':time.perf_counter()-t,'bytes':len(raw),'error':raw.decode(errors='replace')[:1000]}
  except Exception as e:
   row={**x,'rep':rep,'provider':'tavily','status':0,'latency_s':time.perf_counter()-t,'error':repr(e)}
  out.append(row); print('tavily',rep,x['id'],row['status'],round(row['latency_s'],3),len(row.get('urls',[])),flush=True)
  open('/workspace/search-bench/tavily-results.json','w').write(json.dumps(out,indent=1))
