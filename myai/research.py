"""Optional Brave Search integration. No provider key means feature disabled."""
import os,json,urllib.request,urllib.parse
def search(query,limit=5):
 key=os.getenv("BRAVE_SEARCH_API_KEY")
 if not key: raise RuntimeError("Web research disabled: configure BRAVE_SEARCH_API_KEY")
 query=query.strip()
 if not query or len(query)>500: raise ValueError("Query must be 1-500 characters")
 url="https://api.search.brave.com/res/v1/web/search?"+urllib.parse.urlencode({"q":query,"count":max(1,min(limit,5))})
 req=urllib.request.Request(url,headers={"X-Subscription-Token":key,"Accept":"application/json","User-Agent":"MyAI/0.1"})
 with urllib.request.urlopen(req,timeout=10) as response: data=json.loads(response.read(1000000))
 return [{"title":x.get("title",""),"url":x.get("url",""),"snippet":x.get("description","")} for x in data.get("web",{}).get("results",[])[:5]]
