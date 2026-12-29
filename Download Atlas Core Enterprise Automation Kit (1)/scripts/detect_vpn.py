#!/usr/bin/env python3
"""Minimal demo detector. Tune regex to real sanitized pfSense syslog before deployment."""
import os,re,json,time,sqlite3,urllib.request,sys
from pathlib import Path
# Example matching only; inspect actual OpenVPN log format before enabling live automation.
FAIL_PATTERN=re.compile(r'(?i)AUTH_FAILED.*user=(?P<user>[a-z0-9._-]+).*src=(?P<src>[0-9.]+)')
LOG=Path(os.environ.get('VPN_LOG','sample-logs/openvpn.log'))
DB=Path(os.environ.get('DETECTOR_DB','detector-state.sqlite'))
conn=sqlite3.connect(DB);conn.execute('CREATE TABLE IF NOT EXISTS events (username TEXT, source TEXT, ts REAL)');conn.execute('CREATE TABLE IF NOT EXISTS sent (key TEXT PRIMARY KEY, payload TEXT, delivered INTEGER DEFAULT 0)')
now=time.time()
if not LOG.exists(): sys.exit('Log file missing')
for line in LOG.read_text(errors='replace').splitlines():
 m=FAIL_PATTERN.search(line)
 if m: conn.execute('INSERT INTO events VALUES (?,?,?)',(m['user'],m['src'],now))
conn.execute('DELETE FROM events WHERE ts<?',(now-300,))
for user,src,count in conn.execute('SELECT username,source,COUNT(*) FROM events GROUP BY username,source HAVING COUNT(*)>=5'):
 key=f'vpn-auth:{user}:{src}:{int(now//300)}'
 payload={'incident_kind':'Repeated VPN Authentication Failures','severity':'High','affected_user':user,'source_ip':src,'event_count':count,'correlation_id':key,'source_system':'ATLAS-PFSENSE01'}
 conn.execute('INSERT OR IGNORE INTO sent (key,payload) VALUES (?,?)',(key,json.dumps(payload)))
conn.commit()
url=os.environ.get('JIRA_WEBHOOK_URL');token=os.environ.get('JIRA_WEBHOOK_TOKEN')
if not url or not token:
 print('Dry run: pending incidents:',conn.execute('SELECT COUNT(*) FROM sent WHERE delivered=0').fetchone()[0]);sys.exit(0)
if not url.startswith('https://'):sys.exit('Webhook must use HTTPS')
for key,payload in conn.execute('SELECT key,payload FROM sent WHERE delivered=0'):
 req=urllib.request.Request(url,data=payload.encode(),headers={'Content-Type':'application/json','X-Automation-Webhook-Token':token},method='POST')
 try:
  with urllib.request.urlopen(req,timeout=15) as r:
   if r.status//100!=2:raise RuntimeError('Webhook returned non-success')
  conn.execute('UPDATE sent SET delivered=1 WHERE key=?',(key,));conn.commit()
 except Exception as e:print('Delivery pending:',key,type(e).__name__,file=sys.stderr)
