#!/usr/bin/env python3
# Fetch minimal Jira metadata and create a review-only HTML case study.
import os, sys, json, re, base64, urllib.request, html
from pathlib import Path
key=os.environ.get('ISSUE_KEY','')
if not re.fullmatch(r'[A-Z][A-Z0-9]+-\d+',key): sys.exit('Invalid issue key')
base=os.environ['JIRA_BASE_URL'].rstrip('/')
if not base.startswith('https://'): sys.exit('Jira URL must use HTTPS')
auth=base64.b64encode((os.environ['JIRA_EMAIL']+':'+os.environ['JIRA_API_TOKEN']).encode()).decode()
req=urllib.request.Request(base+'/rest/api/3/issue/'+key+'?fields=summary,status,issuetype,labels',headers={'Authorization':'Basic '+auth,'Accept':'application/json'})
with urllib.request.urlopen(req,timeout=20) as response: issue=json.load(response)
f=issue['fields']; labels=f.get('labels') or []
if f['status']['name'].lower()!='done' or 'portfolio-approved' not in labels: sys.exit('Issue not Done and portfolio-approved')
title=str(f.get('summary') or '')[:160]
type_name=f.get('issuetype',{}).get('name','Work item')
body=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(key)} | Atlas</title><link rel="stylesheet" href="../style.css"></head><body><header><span class="brand">ATLAS <b>CORE ENTERPRISE</b></span><nav><a href="../index.html">Overview</a><a href="../work.html">Engineering work</a></nav></header><main><p class="eyebrow">REVIEWED ENGINEERING RECORD</p><h1>{html.escape(title)}</h1><p><b>Jira key:</b> {html.escape(key)} · <b>Type:</b> {html.escape(type_name)} · <b>Status:</b> Done</p><h2>Implementation and validation</h2><p>Insert a manually reviewed implementation summary, test evidence, and sanitized screenshots before merging this pull request.</p><h2>Evidence</h2><p>Pending manual evidence review.</p></main><footer>Atlas Core Enterprise · Sanitized portfolio evidence</footer></body></html>'''
p=Path('site/cases')/(key+'.html');p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body,encoding='utf-8')
index=Path('site/entries.json'); entries=json.loads(index.read_text()); entries=[x for x in entries if x.get('key')!=key]; entries.append({'key':key,'title':title,'type':type_name,'status':'Done','url':'cases/'+key+'.html'});entries.sort(key=lambda x:x['key']);index.write_text(json.dumps(entries,indent=2)+'\n')
print('Draft created:',p)
