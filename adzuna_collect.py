"""Adzuna API evaluation collector. No calls without credentials and explicit evaluation flag."""
import csv, datetime as dt, json, os, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

COMPANIES = [
 ('Lockheed Martin','Defense'), ('RTX','Defense'), ('Boeing','Aerospace'),
 ('GE Aerospace','Aerospace'), ('Siemens','Industrial Manufacturing'),
 ('Schneider Electric','Energy'), ('Honeywell','Industrial Manufacturing')]
OUT = Path('output')
FIELDS = ['snapshot_utc','company','industry','source','market','api_query','reported_matches','retrieved_results','verified_employer_results','status','notes']
JOBFIELDS = ['snapshot_utc','target_company','advertiser','job_id','title','location','created_utc','url','category','match_status']

def get_data(company, app_id, key):
    params = urllib.parse.urlencode({'app_id':app_id,'app_key':key,'what':company,'results_per_page':50,'content-type':'application/json'})
    url = 'https://api.adzuna.com/v1/api/jobs/us/search/1?' + params
    req = urllib.request.Request(url, headers={'Accept':'application/json','User-Agent':'TalentIntelligenceEvaluation/1.0'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)

def norm(s):
    return ''.join(c for c in str(s).lower() if c.isalnum())

def matches(target, advertiser):
    t,a=norm(target),norm(advertiser)
    aliases={'RTX':{'rtx','rtxcorporation','raytheon','collinsaerospace','prattwhitney'},
             'GE Aerospace':{'geaerospace'},'Schneider Electric':{'schneiderelectric'},
             'Lockheed Martin':{'lockheedmartin'},'Boeing':{'boeing','theboeingcompany'},
             'Siemens':{'siemens'},'Honeywell':{'honeywell'}}
    return a in aliases.get(target,{t})

def write_csv(path,fields,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def main():
    OUT.mkdir(exist_ok=True)
    now=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    app_id=os.getenv('ADZUNA_APP_ID','').strip();key=os.getenv('ADZUNA_APP_KEY','').strip()
    enabled=os.getenv('ADZUNA_EVALUATION_MODE','').lower()=='true'
    summary=[]; jobs=[]
    for company,industry in COMPANIES:
        row=dict(snapshot_utc=now,company=company,industry=industry,source='Adzuna',market='US',api_query=company,
                 reported_matches='',retrieved_results='',verified_employer_results='',status='',notes='')
        if not enabled:
            row.update(status='DISABLED',notes='Enable evaluation only after reviewing Adzuna terms; ongoing business use needs a licence.')
        elif not app_id or not key:
            row.update(status='NO_CREDENTIALS',notes='Add ADZUNA_APP_ID and ADZUNA_APP_KEY GitHub Actions secrets.')
        else:
            try:
                data=get_data(company,app_id,key)
                results=data.get('results',[])
                if not isinstance(results,list): raise ValueError('results is not a list')
                verified=0
                for job in results:
                    advertiser=(job.get('company') or {}).get('display_name','')
                    ismatch=matches(company,advertiser)
                    verified+=int(ismatch)
                    jobs.append(dict(snapshot_utc=now,target_company=company,advertiser=advertiser,job_id=job.get('id',''),
                                     title=job.get('title',''),location=(job.get('location') or {}).get('display_name',''),
                                     created_utc=job.get('created',''),url=job.get('redirect_url',''),
                                     category=(job.get('category') or {}).get('label',''),match_status='MATCH' if ismatch else 'REVIEW'))
                row.update(reported_matches=data.get('count',''),retrieved_results=len(results),
                           verified_employer_results=verified,status='EVALUATION',
                           notes='Reported matches are keyword search results, NOT verified employer totals. Verified employer results cover first page only; RTX includes selected subsidiaries.')
            except (urllib.error.URLError,ValueError,KeyError,TimeoutError) as e:
                row.update(status='ERROR',notes=f'{type(e).__name__}: {str(e)[:160]}')
            time.sleep(1)
        summary.append(row)
    write_csv(OUT/'adzuna_snapshots.csv',FIELDS,summary)
    write_csv(OUT/'adzuna_sample_jobs.csv',JOBFIELDS,jobs)
    print('Created output/adzuna_snapshots.csv and output/adzuna_sample_jobs.csv')
    print('Statuses:',{r['company']:r['status'] for r in summary})
    return 0

if __name__=='__main__':sys.exit(main())
