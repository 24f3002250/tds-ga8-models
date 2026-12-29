#!/usr/bin/env python3
# Usage: python3 search.py "<doubt>" [index.json]  -> prints {"question","links":[...]} JSON
import sys, json, re, os
doubt = sys.argv[1] if len(sys.argv) > 1 else ""
path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "tds_index.json")
idx = json.load(open(path, encoding="utf-8"))
# canonicalise common multi-word TDS phrases to single tokens so query<->index align
CANON = [
 (r"google cloud platform|google cloud|gcp\b|cloud run|app engine", " gcp "),
 (r"github pages", " githubpages "),
 (r"github actions", " githubactions "),
 (r"github", " github git "),
 (r"hugging ?face", " huggingface "),
 (r"vector (db|database|store|search)|embeddings?", " embeddings vectorsearch "),
 (r"large language model|llm", " llm "),
 (r"retrieval augmented generation|rag\b", " rag retrieval "),
 (r"model context protocol|mcp\b", " mcp "),
 (r"fast ?api", " fastapi api "),
 (r"web ?scrap\w*|crawl\w*|beautifulsoup|scrap\w*", " scraping "),
 (r"deploy\w*|hosting|host\b", " deploy "),
 (r"docker|container\w*", " docker "),
 (r"spreadsheet|excel", " excel "),
 (r"google sheets", " sheets "),
 (r"regular expression|regex", " regex "),
 (r"authenticat\w*|oauth|login|sign ?in", " auth "),
 (r"continuous integration|ci/cd|ci cd", " cicd "),
 (r"duckdb|sqlite|\bsql\b|database", " sql database "),
 (r"visuali[sz]ation|chart|plot|graph\b", " visualization "),
 (r"notebook|jupyter|colab", " notebook "),
 (r"\bapi\b", " api "),
 (r"tunnel|ngrok|cloudflared", " tunnel "),
 (r"agent\w*", " agent "),
 (r"prompt\w*", " prompt "),
]
def canon(s):
    s = " " + s.lower() + " "
    for pat, rep in CANON:
        s = re.sub(pat, rep, s)
    return s
STOP = set("the a an of to in on for and or is are be how do does where what when which with you your we they it this that from into about can could will shall video show shows explain explained covered covers topic lecture session part using use used doing done i me my at as if not no get got make made want need help please thanks".split())
def toks(s):
    return [w for w in re.findall(r"[a-z0-9]+", canon(s)) if len(w) > 2 and w not in STOP]
qt = toks(doubt)
qset = set(qt)
def score(e):
    tl = set(toks(e.get("title",""))); sc = set(toks(e.get("section",""))); tx = toks(e.get("text",""))
    txc = {}
    for w in tx: txc[w] = txc.get(w,0)+1
    s = 0.0
    for w in qset:
        if w in tl: s += 7
        if w in sc: s += 3
        s += min(txc.get(w,0), 3) * 1.2
    src = e.get("src","")
    if src.startswith("live-sessions/") or "live-session" in src.lower(): s *= 0.4
    if "archive" in src.lower(): s *= 0.55
    return s
ranked = sorted(idx, key=lambda e:(score(e),), reverse=True)
seen=set(); links=[]
for e in ranked:
    if score(e) <= 0: break
    if e["id"] in seen: continue
    seen.add(e["id"]); t=int(e.get("t",0) or 0)
    links.append(f"https://www.youtube.com/watch?v={e['id']}&t={t}s")
    if len(links)>=5: break
print(json.dumps({"question": doubt, "links": links}))
