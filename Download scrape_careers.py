"""Conservative, robots-aware public career-page count collector.
No login, CAPTCHA evasion, undocumented endpoints, or forced scraping.
Counts are site-reported page observations, not verified unique requisitions.
"""
import csv, json, re, time, sys
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

ROOT=Path(__file__).resolve().parent
CONFIG=ROOT/'sites.json'; OUT=ROOT/'career_site_snapshots.csv'
AGENT='TalentIntelligenceResearchBot/1.0 (contact: configure-your-contact@example.com)'
FIELDS=['observed_utc','company','sector','displayed_count','count_type','scope','source_url','status','notes']
PATTERNS={
 'Lockheed Martin':[(r'([\d,]+)\s+jobs\b','Exact displayed')],
 'RTX':[(r'([\d,]+)\s+JOBS FOUND','Exact displayed')],
 'GE Aerospace':[(r'([\d,]+)\s*Jobs\b','Filtered page')],
 'Siemens':[(r'of\s+([\d,]+)\s*\+\s*results','Capped lower bound')],
 'Schneider Electric':[(r'([\d,]+)\s+results\b','Exact displayed')],
 'Honeywell':[(r'Job search results\s+([\d,]+)','Exact displayed')],
}

def text_only(html):
 html=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>',' ',html)
 return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',html)).strip()

def extract(company, html):
 text=text_only(html)
 for pat,kind in PATTERNS.get(company,[]):
  match=re.search(pat,text,re.I)
  if match:return int(match.group(1).replace(',','')),kind
 return None,'Not available'

def fetch(url):
 p=urlparse(url)
 if p.scheme!='https' or not p.hostname:raise ValueError('Only HTTPS URLs allowed')
 robots=f'{p.scheme}://{p.hostname}/robots.txt'
 req=Request(robots,headers={'User-Agent':AGENT})
 with urlopen(req,timeout=20) as resp:
  if resp.status!=200:raise RuntimeError('robots.txt unavailable: fail closed')
  rules=resp.read(1000000).decode('utf-8','replace').splitlines()
 rp=RobotFileParser();rp.parse(rules)
 if not rp.can_fetch(AGENT,url):raise PermissionError('Disallowed by robots.txt')
 delay=max(3.0,float(rp.crawl_delay(AGENT) or 0))
 time.sleep(delay)
 with urlopen(Request(url,headers={'User-Agent':AGENT,'Accept':'text/html'}),timeout=25) as resp:
  if resp.status!=200:raise RuntimeError(f'HTTP {resp.status}')
  if 'html' not in resp.headers.get('Content-Type','').lower():raise RuntimeError('Not HTML')
  return resp.read(3000000).decode('utf-8','replace')

def main():
 sites=json.loads(CONFIG.read_text(encoding='utf-8'))
 rows=[];now=datetime.now(timezone.utc).isoformat(timespec='seconds')
 for site in sites:
  company=site['company'];url=site['url'];status='Not approved';count=None;kind='Not available';note='Approval pending'
  if site.get('approved') is True:
   try:
    html=fetch(url);count,kind=extract(company,html)
    status='Observed' if count is not None else 'Parser review required'
    note='Page-reported count; compare only same URL and filters' if count is not None else 'No reliable total found; do not treat as zero'
   except Exception as exc:status='Skipped';note=f'{type(exc).__name__}: {str(exc)[:140]}'
  rows.append(dict(observed_utc=now,company=company,sector=site['sector'],displayed_count=count if count is not None else '',count_type=kind,scope=site['scope'],source_url=url,status=status,notes=note))
 exists=OUT.exists()
 with OUT.open('a',newline='',encoding='utf-8') as f:
  writer=csv.DictWriter(f,fieldnames=FIELDS)
  if not exists:writer.writeheader()
  writer.writerows(rows)
 for r in rows:print(r['company'],r['status'],r['displayed_count'],r['notes'])
 return 0

if __name__=='__main__':sys.exit(main())
