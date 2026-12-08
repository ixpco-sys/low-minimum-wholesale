#!/usr/bin/env python3
"""Local QA: every internal link/asset resolves, titles+descriptions unique, JSON-LD parses, sitemap matches pages."""
import os,re,json,sys
from urllib.parse import urlparse
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"docs")
base=json.load(open(os.path.join(os.path.dirname(D),"site.json")))["base_url"]
base=os.environ.get("BASE_URL",base).rstrip("/"); pre=urlparse(base).path.rstrip("/")
bad=0; titles={}; descs={}
def local(u):
    p=urlparse(u).path
    if pre and p.startswith(pre): p=p[len(pre):]
    f=os.path.join(D,p.lstrip("/"))
    return os.path.isfile(f) or os.path.isfile(os.path.join(f,"index.html"))
pages=[]
for r,_,fs in os.walk(D):
    for f in fs:
        if f.endswith(".html"): pages.append(os.path.join(r,f))
for f in pages:
    s=re.sub(r"<!--.*?-->","",open(f).read(),flags=re.S); rel=os.path.relpath(f,D)
    t=re.search(r"<title>(.*?)</title>",s).group(1); d=re.search(r'name="description" content="(.*?)"',s).group(1)
    if rel!="404.html":
        if t in titles: print("DUP title",rel); bad+=1
        if d in descs: print("DUP desc",rel); bad+=1
        titles[t]=rel; descs[d]=rel
        if len(t)>70 or len(d)>165: print("LEN",rel,len(t),len(d))
        if "canonical" not in s: print("no canonical",rel); bad+=1
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>',s): json.loads(m.group(1))
    for u in re.findall(r'(?:href|src)="([^"#]+)',s):
        if u.startswith(("http://","https://")) and not u.startswith(base): continue
        if u.startswith(("mailto:",)): continue
        if u.startswith("/") or u.startswith(base):
            ok=local(u)
        else:
            ok=os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f),u))) or os.path.isfile(os.path.normpath(os.path.join(os.path.dirname(f),u,"index.html")))
        if not ok: print("BROKEN",rel,u); bad+=1
    for a in re.findall(r'href="#([^"]+)"',s):
        if f'id="{a}"' not in s and a!="main": print("BAD anchor",rel,a); bad+=1
sm=re.findall(r"<loc>(.*?)</loc>",open(os.path.join(D,"sitemap.xml")).read())
for u in sm:
    if not local(u): print("sitemap 404",u); bad+=1
indexable=[p for p in pages if not p.endswith("404.html")]
if len(sm)!=len(indexable): print("sitemap count",len(sm),"pages",len(indexable)); bad+=1
print("pages",len(pages),"problems",bad); sys.exit(1 if bad else 0)
