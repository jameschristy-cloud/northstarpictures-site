#!/usr/bin/env python3
"""Run after publishing: tells Bing and other IndexNow engines which pages changed."""
import json,re,pathlib,urllib.request
urls=re.findall(r'<loc>(.*?)</loc>',(pathlib.Path(__file__).parent.parent/'sitemap.xml').read_text())
body={'host':'www.northstarpictures.jp','key':'e8e1a6170d02a37a4f503f510a8e46e5','keyLocation':'https://www.northstarpictures.jp/e8e1a6170d02a37a4f503f510a8e46e5.txt','urlList':urls}
r=urllib.request.urlopen(urllib.request.Request('https://api.indexnow.org/indexnow',json.dumps(body).encode(),{'Content-Type':'application/json; charset=utf-8'}))
print(r.status,len(urls),'urls submitted')
